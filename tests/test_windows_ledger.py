"""Windows job accounting through the actual scratch owner."""

import os
import subprocess
import sys
import time

import pytest

pytestmark = pytest.mark.skipif(os.name != "nt", reason="Windows jobs")


@pytest.mark.parametrize(
    "fault",
    [
        "N1",
        "N2",
        "N3",
        "N4",
        "N5",
        "N5-events",
        "N6",
        "N7-timeout",
        "N7-failed",
        "N9-port",
        "N9-query",
    ],
)
def test_missing_proof(fault, tmp_path, monkeypatch, capsys):
    import typer

    from pianoize import _winjob as j
    from pianoize import prepare_cli, tsumugi

    if fault == "N5-events":
        # Isolate the foreign-handle guard. A snapshot after EXIT can otherwise
        # hide its removal by counting the same PID again in a faulty ledger.
        monkeypatch.setattr(j, "_remember", lambda w: None)
        fault = "N5"

    notify, pin, stop = j._notify, j._pin, j._stop
    opened = j._winapi.OpenProcess
    injected = []
    active = []
    sibling = None
    if fault == "N5":
        sibling = subprocess.Popen([sys._base_executable, "-I", "-c", "import time;time.sleep(20)"])

    def event(w, message, pid):
        if fault == "N3":
            injected.append(message)
            return
        if message == 6 and pid != w.info.pid and fault in ("N1", "N2"):
            injected.append(pid)
            if len(injected) == 1:
                return
            if fault == "N2":
                notify(w, message, pid)
        notify(w, message, pid)

    def attempt(w, pid, exited):
        if pid not in w.pending or (fault == "N4" and exited):
            return pin(w, pid, exited)

        def substitute(access, inherit, target):
            assert pid == target
            injected.append(pid)
            if sibling:
                return opened(access, inherit, sibling.pid)
            raise j.ct.WinError(87 if fault == "N4" else 5)

        before = len(injected)
        with monkeypatch.context() as m:
            m.setattr(j._winapi, "OpenProcess", substitute)
            pin(w, pid, exited)
        if fault == "N4" and len(injected) > before:
            if pid in j._pids(w.job):
                active.append(pid)
            assert pid in w.pending, "87 before exit is not proof"

    def finish(w):
        def reject(*args):
            injected.append(fault)
            j.ct.set_last_error(5)
            return False

        def wait(handle, timeout):
            injected.append(handle)
            return 258 if fault == "N7-timeout" else 0xFFFFFFFF

        with monkeypatch.context() as m:
            if fault.startswith("N7"):
                m.setattr(j._winapi, "WaitForSingleObject", wait)
            if fault.startswith("N9"):
                m.setattr(j, "_event" if fault == "N9-port" else "_query", reject)
            try:
                stop(w)
            finally:
                if fault == "N5":
                    # An overcount must not mask loss of the external-handle guard.
                    assert w.seen == 2

    monkeypatch.setattr(j, "_stop", finish)
    monkeypatch.setattr(j, "_notify", event)
    if fault in ("N1", "N2", "N3"):
        monkeypatch.setattr(j, "_remember", lambda w: None)
    if fault in ("N4", "N5", "N6"):
        monkeypatch.setattr(j, "_pin", attempt)
    count = 2 if fault == "N2" else 1
    code = (
        "import subprocess,sys;"
        "cmd=[sys.executable,'-I','-c','import time;time.sleep(.12)'];"
        f"ps=[subprocess.Popen(cmd) for _ in range({count})];"
        "assert all(p.wait()==0 for p in ps)"
    )
    try:
        with pytest.raises(typer.Exit) as exc, prepare_cli._scratch(tmp_path) as scratch:
            marker = scratch / "sentinel"
            marker.write_text("intact")
            tsumugi._run(
                "fake",
                "step",
                [sys._base_executable, "-I", "-c", code],
                tmp_path / "log",
                tmp_path,
                os.environ,
            )
            if fault == "N4":
                raise typer.Exit(0)
        assert injected
        message = capsys.readouterr().err
        print(fault, "exit", exc.value.exit_code, "injections", injected, message)
        if fault == "N4":
            assert active and exc.value.exit_code == 0 and not scratch.exists()
            return
        assert exc.value.exit_code == 1
        assert "cannot confirm model cleanup" in message and str(scratch) in message
        assert marker.read_text() == "intact"
        if fault in ("N1", "N2", "N3"):
            assert "missing 1, unproven 0" in message
        if fault in ("N5", "N6"):
            assert "missing 0, unproven 1" in message
        if sibling:
            assert sibling.poll() is None
    finally:
        if sibling:
            sibling.kill()
            sibling.wait(5)


@pytest.mark.parametrize("mode", ["stream", "delayed"])
def test_short_commands(mode, tmp_path, monkeypatch):
    from pianoize import _winjob as j
    from pianoize import prepare_cli, tsumugi

    receive, finish = j._receive, j._stop
    gone = []

    def delayed(w, timeout):
        time.sleep(0.05)
        return receive(w, timeout)

    def check(w):
        finish(w)
        gone.append(w.seen - len(w.members) - 1)

    if mode == "delayed":
        monkeypatch.setattr(j, "_remember", lambda w: None)
        monkeypatch.setattr(j, "_receive", delayed)
    monkeypatch.setattr(j, "_stop", check)
    code = """
import os, subprocess, sys, threading
done = threading.Event()
def output():
    while not done.is_set():
        os.write(1,b'x\\n')
thread = threading.Thread(target=output)
if sys.argv[1] == 'stream':
    thread.start()
try:
    for i in range(20):
        subprocess.run([sys.argv[2],'/d','/c','exit','0'],check=True,
                       stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL)
finally:
    done.set()
    if thread.is_alive():
        thread.join()
"""
    cmd = os.path.join(os.environ["SYSTEMROOT"], "System32", "cmd.exe")
    with prepare_cli._scratch(tmp_path) as scratch:
        tsumugi._run(
            "fake",
            "step",
            [sys._base_executable, "-I", "-c", code, mode, cmd],
            tmp_path / "log",
            tmp_path,
            os.environ,
        )
    assert not scratch.exists()
    if mode == "delayed":
        assert gone[0] > 0


def test_interrupted_batch_replays_unfinished_entry(monkeypatch):
    from pianoize import _winjob as j

    w = j._Worker(1, j._Process(), None)
    w.count.value = 2
    for index in range(2):
        w.batch[index].message = 6
        w.batch[index].pid = 21 + index
    calls = []

    def pin(worker, pid, exited):
        calls.append(pid)
        if len(calls) == 1:
            raise KeyboardInterrupt

    monkeypatch.setattr(j, "_pin", pin)
    with pytest.raises(KeyboardInterrupt):
        j._drain(w)
    assert w.cursor == 0 and w.pending == {21}
    j._drain(w)
    assert calls == [21, 21, 22]
    assert w.seen == 2 and w.pending == {21, 22} and w.cursor == 2


@pytest.mark.parametrize("interrupt", [False, True])
def test_timeout_does_not_replay_a_previous_batch(monkeypatch, interrupt):
    from pianoize import _winjob as j

    w = j._Worker(1, j._Process(), None)
    w.port = 1
    w.batch[0].message, w.batch[0].pid = 6, 21
    w.count.value = w.cursor = 1

    def timeout(port, batch, size, count, delay, alertable):
        count._obj.value = 1  # A failed call need not leave a usable count.
        j.ct.set_last_error(j._winapi.WAIT_TIMEOUT)
        if interrupt:
            raise KeyboardInterrupt
        return False

    monkeypatch.setattr(j, "_event", timeout)
    monkeypatch.setattr(j, "_notify", lambda *args: pytest.fail("replayed stale notification"))
    for _ in range(2):
        if interrupt:
            with pytest.raises(KeyboardInterrupt):
                j._drain(w)
        else:
            j._drain(w)
    # A timeout removes nothing, so an interrupted one leaves the ledger complete.
    assert not w.io_failed and w.count.value == 0


@pytest.mark.parametrize("error", [0, 5])
def test_interrupt_keeps_a_batch_only_from_a_successful_call(monkeypatch, error):
    from pianoize import _winjob as j

    w = j._Worker(1, j._Process(), None)
    w.port = 1
    j.ct.set_last_error(6)  # Left over from an earlier call.
    seen = []

    def interrupted(port, batch, size, count, delay, alertable):
        if error:
            j.ct.set_last_error(error)
        else:
            w.batch[0].message, w.batch[0].pid = 7, 21
        count._obj.value = 1
        raise KeyboardInterrupt

    monkeypatch.setattr(j, "_event", interrupted)
    monkeypatch.setattr(j, "_notify", lambda w, msg, pid: seen.append((msg, pid)))
    with pytest.raises(KeyboardInterrupt):
        j._drain(w)
    j._consume(w, None)
    assert seen == ([] if error else [(7, 21)])
    assert w.io_failed == bool(error)


def test_snapshot_never_counts(monkeypatch):
    from pianoize import _winjob as j

    info = j._Process()
    info.process, info.pid = 302, 20
    w = j._Worker(1, info, None)
    w.count_root()

    def pin(w, pid, exited):
        if exited:
            w.pending.discard(pid)  # OpenProcess said 87 after EXIT.

    monkeypatch.setattr(j, "_pin", pin)
    monkeypatch.setattr(j, "_pids", lambda job: [20, 21])
    j._remember(w)  # Listed before its NEW is read.
    assert w.seen == 1 and w.pending == {21}
    j._notify(w, 6, 21)
    j._notify(w, 7, 21)
    assert w.seen == 2 and not w.pending
    j._remember(w)  # Still listed after its exit was proven.
    assert w.seen == 2 and w.pending == {21}


def test_stale_listing_cannot_hide_a_lost_notification(monkeypatch):
    from pianoize import _winjob as j

    info = j._Process()
    info.process, info.pid = 302, 20
    w = j._Worker(1, info, None)
    w.count_root()

    def missing(access, inherit, pid):
        raise j.ct.WinError(87)

    def empty(job, kind, data, size, needed):
        stats = j.ct.cast(data, j.ct.POINTER(j._Accounting)).contents
        stats.total, stats.active = 3, 0  # The root, 21, and one whose NEW was lost.
        return True

    monkeypatch.setattr(j._winapi, "OpenProcess", missing)
    monkeypatch.setattr(j._winapi, "WaitForSingleObject", lambda handle, timeout: 0)
    monkeypatch.setattr(j, "_pids", lambda job: [20, 21])
    monkeypatch.setattr(j, "_kill", lambda job, code: True)
    monkeypatch.setattr(j, "_query", empty)
    monkeypatch.setattr(j, "_receive", lambda w, timeout: False)
    j._notify(w, 6, 21)
    j._notify(w, 7, 21)
    assert not w.pending
    with pytest.raises(OSError, match="missing 1, unproven 0"):
        j._stop(w)


def test_exit_still_in_snapshot_retries_proof_without_counting_twice(monkeypatch):
    from pianoize import _winjob as j

    w = j._Worker(1, j._Process(), None)
    calls = []
    monkeypatch.setattr(j, "_pin", lambda w, pid, exited: calls.append((pid, exited)))
    monkeypatch.setattr(j, "_pids", lambda job: [21])
    j._notify(w, 6, 21)
    j._notify(w, 7, 21)
    j._remember(w)
    assert w.seen == 1 and w.pending == {21} and not w.live
    assert calls == [(21, False), (21, True), (21, False)]
    j._notify(w, 6, 21)  # A genuine NEW after EXIT is a distinct use.
    assert w.seen == 2


def test_stop_finishes_interrupted_batch_before_snapshot(monkeypatch):
    from pianoize import _winjob as j

    w = j._Worker(1, j._Process(), None)
    w.count.value = 2
    w.cursor = 1
    w.batch[1].message, w.batch[1].pid = 7, 21
    events = []
    monkeypatch.setattr(j, "_notify", lambda w, msg, pid: events.append((msg, pid)))
    monkeypatch.setattr(j, "_remember", lambda w: events.append("snapshot"))

    def kill(job, code):
        raise OSError("stop after snapshot")

    monkeypatch.setattr(j, "_kill", kill)
    with pytest.raises(OSError, match="stop after snapshot"):
        j._stop(w)
    assert events == [(7, 21), "snapshot"] and w.cursor == 2
