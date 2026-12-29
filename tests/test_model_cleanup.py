"""Windows model cleanup must prove ownership before handing scratch back."""

import os
import subprocess
import sys

import pytest

pytestmark = pytest.mark.skipif(os.name != "nt", reason="Windows jobs")


@pytest.mark.parametrize("fault", ["late-writer", "wait-failed", "missed-member"])
def test_empty_accounting_does_not_prove_writer_exit(monkeypatch, fault):
    from types import SimpleNamespace

    from pianoize import _winjob as j

    worker = j._Worker(101, SimpleNamespace(process=302), None)
    worker.members[201] = 301
    worker.seen = 1
    monkeypatch.setattr(j, "_receive", lambda w, timeout: False)
    monkeypatch.setattr(j, "_remember", lambda worker: None)
    monkeypatch.setattr(j, "_kill", lambda job, code: True)
    waits = []

    def wait(handle, timeout):
        waits.append(handle)
        if handle == 301:
            return {"late-writer": 258, "wait-failed": 0xFFFFFFFF}.get(fault, 0)
        return 0

    def empty(job, kind, data, size, needed):
        assert kind == 1
        stats = j.ct.cast(data, j.ct.POINTER(j._Accounting)).contents
        stats.total = 3 if fault == "missed-member" else 2
        stats.active = 0
        return True

    monkeypatch.setattr(j._winapi, "WaitForSingleObject", wait)
    monkeypatch.setattr(j, "_query", empty)
    with pytest.raises(OSError, match="writer"):
        j._stop(worker)
    assert 301 in waits


@pytest.mark.parametrize("moment", ["creating", "running", "twice", "normal"])
def test_scratch_ownership(tmp_path, monkeypatch, capsys, moment):
    import signal
    import time

    import typer

    from pianoize import _winjob as j
    from pianoize import prepare_cli, tsumugi

    query, start = j._query, j._start
    original = signal.getsignal(signal.SIGINT)
    calls = []

    def accounting(job, kind, data, size, needed):
        ok = query(job, kind, data, size, needed)
        if kind == 1:
            calls.append(time.monotonic())
            stats = j.ct.cast(data, j.ct.POINTER(j._Accounting)).contents
            if moment == "twice":
                if len(calls) == 1:
                    signal.raise_signal(signal.SIGINT)
                if calls[-1] - calls[0] < 1:
                    stats.active = 1
            else:
                stats.active = 1
        return ok

    def create(*args):
        ok = start(*args)
        if ok and moment == "creating":
            raise KeyboardInterrupt
        return ok

    def interrupt(self, buf):
        raise KeyboardInterrupt

    monkeypatch.setattr(j, "_query", accounting)
    monkeypatch.setattr(j, "_start", create)
    if moment != "twice":
        monkeypatch.setattr(j, "_CLEANUP_SECONDS", 0.25)
    if moment in ("running", "twice"):
        monkeypatch.setattr(j._Pipe, "readinto", interrupt)
    code = "pass" if moment == "normal" else "import time;time.sleep(20)"
    expected = KeyboardInterrupt if moment == "twice" else typer.Exit
    with pytest.raises(expected) as exc, prepare_cli._scratch(tmp_path) as scratch:
        marker = scratch / "preserve"
        marker.write_text("intact")
        tsumugi._run(
            "fake",
            "step",
            [sys._base_executable, "-I", "-c", code],
            tmp_path / "log",
            tmp_path,
            os.environ,
        )
    assert signal.getsignal(signal.SIGINT) == original
    assert calls
    if moment == "twice":
        assert calls[-1] - calls[0] >= 1
        assert not scratch.exists()
    else:
        assert exc.value.exit_code == (1 if moment == "normal" else 130)
        message = capsys.readouterr().err
        assert ("interrupted" in message) == (moment != "normal")
        assert "cannot confirm model cleanup" in message
        assert str(scratch) in message and marker.read_text() == "intact"


def test_sibling_survives_private_job(tmp_path):
    from pianoize import tsumugi

    sibling = subprocess.Popen([sys._base_executable, "-I", "-c", "import time;time.sleep(30)"])
    try:
        tsumugi._run(
            "fake",
            "step",
            [sys._base_executable, "-I", "-c", "pass"],
            tmp_path / "log",
            tmp_path,
            os.environ,
        )
        assert sibling.poll() is None
    finally:
        sibling.kill()
        sibling.wait(5)


@pytest.mark.parametrize("policy", ["ui", "deny"])
def test_restricted_outer_job(tmp_path, policy):
    import json

    # Impose a real UI limit on this isolated host only. A failed association must
    # never turn into a retry outside the job.
    host = """
import ctypes as ct, os, sys, json
from pathlib import Path
sys.path[:] = json.loads(sys.argv[1])
from pianoize import _winjob as j, tsumugi
outer = j._create(None, None)
j._check(outer)
assign = j._api("AssignProcessToJobObject", j.wt.BOOL, j.wt.HANDLE, j.wt.HANDLE)
j._check(assign(outer, j._winapi.GetCurrentProcess()))
if sys.argv[2] == "ui":
    limit = j.wt.DWORD(1)
    j._check(j._set(outer, 4, ct.byref(limit), ct.sizeof(limit)))
else:
    limits = j._Limits()
    limits.basic.flags = 8
    limits.basic.limit = 1
    j._check(j._set(outer, 9, ct.byref(limits), ct.sizeof(limits)))
seen = []
connect = j._Worker.connect
def check(self, pipe):
    for job in (outer, self.job):
        member = j.wt.BOOL()
        j._check(j._belongs(self.info.process, job, ct.byref(member)))
        assert member.value
        seen.append(job)
    connect(self, pipe)
j._Worker.connect = check
try:
    tsumugi._run('test', 'step', [sys.executable, '-I', '-c', "open('ran','w').close()"],
                 Path('log'), Path.cwd(), os.environ)
except tsumugi.TsumugiError as exc:
    print(exc)
    assert "cannot run" in str(exc)
else:
    assert sys.argv[2] == "ui" and len(set(seen)) == 2
    print("contained")
"""
    result = subprocess.run(
        [sys._base_executable, "-I", "-c", host, json.dumps(sys.path), policy],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        errors="replace",
        timeout=15,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    print(policy, result.stdout)
    if "contained" in result.stdout:
        assert policy == "ui" and (tmp_path / "ran").exists()
    else:
        assert "cannot run" in result.stdout
        assert not (tmp_path / "ran").exists()


def test_job_notification_forces_an_early_snapshot(monkeypatch):
    from pianoize import _winjob as j

    seen = []
    worker = j._Worker(101, None, None)
    worker.port = 102
    worker.returncode = 0
    worker.next_sample = float("inf")
    monkeypatch.setattr(j, "_receive", lambda w, timeout: w.port == 102 and timeout == 20)
    monkeypatch.setattr(j, "_remember", seen.append)
    worker.idle()
    worker.poll()
    assert seen == [worker]
