"""Exercise the real model runner with synthetic, silent processes. Never signal pytest."""

import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

pytestmark = pytest.mark.skipif(os.name != "nt", reason="Windows jobs")

# Use the base interpreter, not a venv redirector with a job of its own.
SUPERVISOR = r"""
import json, os, sys
sys.path[:] = json.loads(sys.argv[1])
import _winapi as w, ctypes as ct, signal, subprocess, time
from pathlib import Path
from pianoize import _winjob as j, prepare_cli, tsumugi

mode = sys.argv[2]
cwd = Path.cwd()
listener = w.OpenProcess(0x40, False, int(sys.argv[3]))
def publish(handle, name):
    copy = w.DuplicateHandle(w.GetCurrentProcess(), handle, listener, 0x100001, False, 0)
    Path(name + '.tmp').write_text(str(copy))
    os.replace(name + '.tmp', name)

# A pre-existing job, deliberately without kill-on-close. It must not mask a leak.
outer = j._create(None, None)
j._check(outer)
assign = j._api("AssignProcessToJobObject", j.wt.BOOL, j.wt.HANDLE, j.wt.HANDLE)
j._check(assign(outer, w.GetCurrentProcess()))
real = j._start

def create(*args):
    j._check(real(*args))
    info = ct.cast(args[-1], ct.POINTER(j._Process)).contents
    publish(info.process, 'worker')
    if mode == 'creating':
        signal.raise_signal(signal.SIGINT)
    if mode == 'kill-creating':
        time.sleep(40)
    return True

j._start = create

def interrupt():
    until = time.monotonic() + 20
    while not Path('cancel').exists():
        if time.monotonic() > until:
            return
        time.sleep(.01)
    import _thread
    _thread.interrupt_main()

if mode in ('cancel','venv-cancel'):
    import threading
    threading.Thread(target=interrupt, daemon=True).start()

try:
    with prepare_cli._scratch(cwd) as scratch:
        Path('scratch').write_text(str(scratch), encoding='utf-8')
        argv = [sys.argv[5], '-I', '-c', sys.argv[4], sys.argv[3], '測試 目錄']
        tsumugi._run('fake', 'step', argv,
                     cwd / 'model.log', cwd, dict(os.environ, PROBE='測試 目錄'))
except KeyboardInterrupt:
    sys.exit(130)
"""

WORKER = r"""
import _winapi as w, os, sys, subprocess, time
from pathlib import Path
assert os.environ['PROBE'] == sys.argv[2] == Path.cwd().name
assert os.environ['PYTHONUNBUFFERED'] == '1'
print('@@hidden')
print('ready', file=sys.stderr)
# The descendant inherits stdout. It must not prevent EOF when the worker exits.
p = subprocess.Popen([sys._base_executable, '-I', '-c', 'import time;time.sleep(45)'])
listener = w.OpenProcess(0x40, False, int(sys.argv[1]))
proc = w.GetCurrentProcess()
actual = w.DuplicateHandle(proc, proc, listener, 0x100001, False, 0)
Path('actual.tmp').write_text(str(actual))
os.replace('actual.tmp', 'actual')
copy = w.DuplicateHandle(proc, int(p._handle), listener, 0x100001, False, 0)
Path('grand.tmp').write_text(str(copy))
os.replace('grand.tmp', 'grand')
until = time.monotonic() + 40
while not Path('finish').exists() and time.monotonic() < until:
    time.sleep(.01)
"""


@pytest.mark.parametrize(
    "mode",
    [
        "creating",
        "kill-creating",
        "forced",
        "cancel",
        "finish",
        "venv-finish",
        "venv-cancel",
        "venv-forced",
    ],
)
def test_model_tree(tmp_path, mode):
    import _winapi as w
    import json

    tmp_path = tmp_path / "測試 目錄"
    tmp_path.mkdir()
    interpreter = sys.executable if mode.startswith("venv-") else sys._base_executable
    handles = []
    proc = subprocess.Popen(
        [
            sys._base_executable,
            "-I",
            "-c",
            SUPERVISOR,
            json.dumps(sys.path),
            mode,
            str(os.getpid()),
            "import time;time.sleep(40)" if mode.endswith("creating") else WORKER,
            interpreter,
        ],
        cwd=tmp_path,
        stdin=subprocess.DEVNULL,
    )
    try:
        for name in ["worker"] if mode.endswith("creating") else ["worker", "actual", "grand"]:
            path = tmp_path / name
            deadline = time.monotonic() + 15
            while not path.exists():
                if proc.poll() is not None:
                    assert path.exists(), name
                    break
                assert time.monotonic() < deadline, name
                time.sleep(0.01)
            handle = int(path.read_text())
            assert handle
            handles.append(handle)
            if mode != "creating":
                assert w.WaitForSingleObject(handle, 0) == 258

        mode = mode.removeprefix("venv-")
        if mode in ("forced", "kill-creating"):
            proc.kill()
            assert proc.wait(5) == 1
        else:
            if mode != "creating":
                (tmp_path / mode).touch()
            assert proc.wait(10) == (0 if mode == "finish" else 130)
        for handle in handles:
            assert w.WaitForSingleObject(handle, 5000) == 0
        scratch = Path((tmp_path / "scratch").read_text(encoding="utf-8"))
        assert scratch.exists() == (mode in ("forced", "kill-creating"))
        if mode == "finish":
            assert (tmp_path / "model.log").read_text() == "ready\n"
    finally:
        if proc.poll() is None:
            proc.kill()
        proc.wait(5)
        for handle in handles:
            try:
                if w.WaitForSingleObject(handle, 0) == 258:
                    w.TerminateProcess(handle, 1)
                assert w.WaitForSingleObject(handle, 5000) == 0
            finally:
                w.CloseHandle(handle)


def test_job_attribute_failure_never_retries_uncontained(tmp_path, monkeypatch):
    from pianoize import _winjob, tsumugi

    update = _winjob._update

    def reject(*args):
        if args[2] == _winjob._JOB_LIST:
            raise PermissionError("job rejected")
        return update(*args)

    monkeypatch.setattr(_winjob, "_update", reject)
    with pytest.raises(tsumugi.TsumugiError, match="job rejected"):
        tsumugi._run(
            "fake",
            "step",
            [sys.executable, "-c", "open('ran', 'w').close()"],
            tmp_path / "log",
            tmp_path,
            os.environ,
        )
    assert not (tmp_path / "ran").exists()


def test_job_timeout_is_bounded_and_reported_once(tmp_path, monkeypatch):
    from pianoize import _winjob as j
    from pianoize import tsumugi

    queries = []

    query = j._query

    def always_active(job, kind, data, size, needed):
        if kind != 1:
            return query(job, kind, data, size, needed)
        queries.append(kind)
        j.ct.cast(data, j.ct.POINTER(j._Accounting)).contents.active = 1
        return True

    monkeypatch.setattr(j, "_query", always_active)
    monkeypatch.setattr(j, "_CLEANUP_SECONDS", 0)
    with pytest.raises(tsumugi.TsumugiError, match="model job still active"):
        tsumugi._run(
            "fake", "step", [sys.executable, "-c", "pass"], tmp_path / "log", tmp_path, os.environ
        )
    assert queries == [1]


def test_pipe_drain_has_a_deadline(tmp_path, monkeypatch):
    from pianoize import _winjob as j
    from pianoize import tsumugi

    # Keep an extra writer outside the job, as if another process inherited it.
    pipe = j.os.pipe
    copies = []

    def shared_pipe():
        read, write = pipe()
        copies.append(os.dup(write))
        return read, write

    monkeypatch.setattr(j.os, "pipe", shared_pipe)
    monkeypatch.setattr(j, "_CLEANUP_SECONDS", 1)
    try:
        with pytest.raises(tsumugi.TsumugiError, match="output pipe still open"):
            tsumugi._run(
                "fake",
                "step",
                [sys.executable, "-c", "pass"],
                tmp_path / "log",
                tmp_path,
                os.environ,
            )
    finally:
        for fd in copies:
            os.close(fd)
