"""A private kill-on-close job per model step. Windows 10 or later.

Popen's Windows attribute list supports handle_list but not JOB_LIST. Assigning
after Popen returns would leave a window in which the parent can die first.
"""

import _winapi
import ctypes as ct
import io
import msvcrt
import os
import signal
import subprocess
import sys
import threading
import time
from contextlib import ExitStack
from ctypes import wintypes as wt

from .tsumugi import CleanupUnconfirmed

_kernel = ct.WinDLL("kernel32", use_last_error=True)
_ptr = ct.c_void_p
_size = ct.c_size_t


class _Basic(ct.Structure):
    _fields_ = [
        ("times", ct.c_int64 * 2),
        ("flags", wt.DWORD),
        ("working_set", _size * 2),
        ("limit", wt.DWORD),
        ("affinity", _size),
        ("classes", wt.DWORD * 2),
    ]


class _Limits(ct.Structure):
    _fields_ = [("basic", _Basic), ("io", ct.c_uint64 * 6), ("memory", _size * 4)]


class _Accounting(ct.Structure):
    _fields_ = [
        ("times", ct.c_int64 * 4),
        ("faults", wt.DWORD),
        ("total", wt.DWORD),
        ("active", wt.DWORD),
        ("terminated", wt.DWORD),
    ]


class _Startup(ct.Structure):
    _fields_ = [
        ("cb", wt.DWORD),
        ("strings", _ptr * 3),
        ("dimensions", wt.DWORD * 7),
        ("flags", wt.DWORD),
        ("show", wt.WORD),
        ("reserved", wt.WORD),
        ("data", _ptr),
        ("stdin", wt.HANDLE),
        ("stdout", wt.HANDLE),
        ("stderr", wt.HANDLE),
        ("attributes", _ptr),
    ]


class _Process(ct.Structure):
    _fields_ = [("process", wt.HANDLE), ("thread", wt.HANDLE), ("pid", wt.DWORD), ("tid", wt.DWORD)]


def _api(name, result, *args):
    fn = getattr(_kernel, name)
    fn.restype, fn.argtypes = result, args
    return fn


_create = _api("CreateJobObjectW", wt.HANDLE, _ptr, wt.LPCWSTR)
_set = _api("SetInformationJobObject", wt.BOOL, wt.HANDLE, ct.c_int, _ptr, wt.DWORD)
_query = _api("QueryInformationJobObject", wt.BOOL, wt.HANDLE, ct.c_int, _ptr, wt.DWORD, _ptr)
_belongs = _api("IsProcessInJob", wt.BOOL, wt.HANDLE, wt.HANDLE, ct.POINTER(wt.BOOL))
_port = _api("CreateIoCompletionPort", wt.HANDLE, wt.HANDLE, wt.HANDLE, _size, wt.DWORD)
_event = _api(
    "GetQueuedCompletionStatusEx", wt.BOOL, wt.HANDLE, _ptr, wt.DWORD, _ptr, wt.DWORD, wt.BOOL
)
_kill = _api("TerminateJobObject", wt.BOOL, wt.HANDLE, wt.UINT)
_init = _api("InitializeProcThreadAttributeList", wt.BOOL, _ptr, wt.DWORD, wt.DWORD, _ptr)
_update = _api("UpdateProcThreadAttribute", wt.BOOL, _ptr, wt.DWORD, _size, _ptr, _size, _ptr, _ptr)
_delete = _api("DeleteProcThreadAttributeList", None, _ptr)
_start = _api(
    "CreateProcessW",
    wt.BOOL,
    wt.LPCWSTR,
    wt.LPWSTR,
    _ptr,
    _ptr,
    wt.BOOL,
    wt.DWORD,
    _ptr,
    wt.LPCWSTR,
    ct.POINTER(_Startup),
    ct.POINTER(_Process),
)
_HANDLE_LIST, _JOB_LIST = 0x20002, 0x2000D
_CLEANUP_SECONDS = 5


def _check(ok):
    if not ok:
        raise ct.WinError(ct.get_last_error())


def _pids(job):
    # JOBOBJECT_BASIC_PROCESS_ID_LIST has two DWORDs then pointer-sized IDs.
    capacity = 16
    while capacity <= 65536:
        buf = ct.create_string_buffer(8 + capacity * ct.sizeof(_size))
        if _query(job, 3, buf, ct.sizeof(buf), None):
            assigned, count = (wt.DWORD * 2).from_buffer(buf)
            if assigned == count <= capacity:
                return list((_size * count).from_buffer(buf, 8))
        elif ct.get_last_error() != 234:  # ERROR_MORE_DATA
            raise ct.WinError(ct.get_last_error())
        capacity *= 2
    raise OSError("incomplete job membership snapshot")


class _Entry(ct.Structure):
    # OVERLAPPED_ENTRY: the job supplies the PID and message number.
    _fields_ = [("key", _size), ("pid", _size), ("internal", _size), ("message", wt.DWORD)]


def _pin(w, pid, exited):
    if pid not in w.pending:
        return
    if pid in w.members:
        w.pending.discard(pid)
        return
    try:
        handle = _winapi.OpenProcess(0x101000, False, pid)
    except OSError as exc:
        # A new process may not yet be openable. Only trust 87 after exit.
        if exited and exc.winerror == 87:
            w.pending.discard(pid)
        return
    with ExitStack() as acquired:
        acquired.callback(_winapi.CloseHandle, handle)
        member = wt.BOOL()
        if not _belongs(handle, w.job, ct.byref(member)) or not member.value:
            return  # Never mistake an unrelated recycled PID for our writer.
        w.handles.enter_context(acquired.pop_all())
        w.members[pid] = handle
        w.pending.discard(pid)


def _new(w, pid):
    if w.info.process and pid == w.info.pid:
        return  # Counted directly from PROCESS_INFORMATION.
    if pid not in w.live:
        # An interrupt must never add to the count before requiring proof.
        w.pending.add(pid)
        w.live.add(pid)
        w.seen += 1
    _pin(w, pid, False)


def _remember(worker):
    for pid in _pids(worker.job):
        # A listed PID needs proof, but only its NEW notification counts it. The
        # list may still show a member after EXIT, even one already proven gone,
        # so counting here could hide a notification that was never delivered.
        if pid != worker.info.pid and pid not in worker.members:
            worker.pending.add(pid)
            _pin(worker, pid, False)


def _notify(w, message, pid):
    if message == 6:  # NEW_PROCESS
        _new(w, pid)
    elif message in (7, 8):  # EXIT_PROCESS or ABNORMAL_EXIT_PROCESS
        w.live.discard(pid)
        _pin(w, pid, True)


def _receive(w, timeout):
    if w.cursor < w.count.value:
        return True
    # Publish only a successful batch. A timeout can report a nonzero
    # count without writing entries, even if interrupted on return.
    w.count.value = 0
    w.cursor = 0
    count = wt.DWORD()
    ct.set_last_error(0)
    try:
        if _event(w.port, w.batch, len(w.batch), ct.byref(count), timeout, False):
            w.count.value = count.value
            return bool(w.count.value)
    except KeyboardInterrupt:
        # The return value is lost, but a failed call always sets an error.
        error = ct.get_last_error()
        if not error:
            w.count.value = count.value
        elif error != _winapi.WAIT_TIMEOUT:
            # The call may have dequeued notifications we cannot validate.
            w.io_failed = True
        raise
    if ct.get_last_error() != _winapi.WAIT_TIMEOUT:
        w.io_failed = True
        raise ct.WinError(ct.get_last_error())
    return False


def _consume(w, deadline):
    while w.cursor < w.count.value:
        if deadline is not None and time.monotonic() >= deadline:
            raise TimeoutError("model job notification deadline")
        entry = w.batch[w.cursor]
        _notify(w, entry.message, entry.pid)
        w.cursor += 1


def _drain(w, deadline=None):
    while _receive(w, 0):
        _consume(w, deadline)
        if deadline is None:
            return  # At most one batch per poll while output is streaming.


def _stop(worker):
    deadline = time.monotonic() + _CLEANUP_SECONDS
    try:
        worker.count_root()  # Also covers interruption before connect().
        # Finish the interrupted batch before observing a later PID snapshot.
        _consume(worker, deadline)
        _remember(worker)
    finally:
        _check(_kill(worker.job, 1))
    stats = _Accounting()
    while True:
        _check(_query(worker.job, 1, ct.byref(stats), ct.sizeof(stats), None))
        if not stats.active:
            break
        if time.monotonic() >= deadline:
            raise TimeoutError("model job still active")
        time.sleep(0.01)

    _drain(worker, deadline)
    if worker.io_failed:
        raise OSError("model job monitoring failed")
    for pid in list(worker.pending):
        if time.monotonic() >= deadline:
            raise TimeoutError("model writer proof deadline")
        _pin(worker, pid, True)
    handles = list(worker.members.values())
    if worker.info.process:
        handles.append(worker.info.process)
    for handle in handles:
        remaining = max(0, int((deadline - time.monotonic()) * 1000))
        if _winapi.WaitForSingleObject(handle, remaining) != _winapi.WAIT_OBJECT_0:
            raise TimeoutError("model writer did not signal")
    seen = worker.seen
    if worker.pending or (seen != stats.total and len(handles) != stats.total):
        raise OSError(
            f"incomplete model writer coverage: missing {max(0, stats.total - seen)}, "
            f"unproven {len(worker.pending)} (seen {seen}, total {stats.total})"
        )
    if time.monotonic() > deadline:
        raise TimeoutError("model writer cleanup deadline")


class _Pipe(io.FileIO):
    """Keep SIGINT deliverable even when the model is silent."""

    def readinto(self, buf):
        handle = msvcrt.get_osfhandle(self.fileno())
        while True:
            if self.worker.poll() is not None and not self.worker.stopped:
                # A descendant may still hold the write end open after the worker exits.
                self.worker.terminate()
            if self.worker.stopped and time.monotonic() >= self.worker.deadline:
                raise TimeoutError("model output pipe still open after job termination")
            try:
                available, _ = _winapi.PeekNamedPipe(handle, 0)
            except BrokenPipeError:
                return 0
            if available:
                return super().readinto(memoryview(buf)[:available])
            self.worker.idle()


class _Worker:
    returncode = None
    stopped = False

    def __init__(self, job, info, handles):
        self.job, self.info, self.handles = job, info, handles
        self.members = {}
        self.live = set()
        self.pending = set()
        self.seen = 0
        self.root_counted = False
        self.batch = (_Entry * 64)()
        self.count = wt.DWORD()
        self.cursor = 0
        self.io_failed = False
        self.next_sample = 0.0
        self.deadline = float("inf")

    def count_root(self):
        if self.info.process and not self.root_counted:
            self.root_counted = True
            self.seen += 1

    def connect(self, pipe):
        self.count_root()
        pipe.worker = self
        self.stdout = io.TextIOWrapper(io.BufferedReader(pipe), encoding="utf-8", errors="replace")

    def idle(self):
        if self.stopped:
            time.sleep(0.02)
            return
        if _receive(self, 20):
            self.next_sample = 0.0

    def poll(self):
        if not self.stopped:
            _drain(self)
            if time.monotonic() >= self.next_sample:
                self.next_sample = time.monotonic() + 0.02
                try:
                    _remember(self)
                except OSError:
                    self.io_failed = True
                    raise
        if self.returncode is None:
            status = _winapi.WaitForSingleObject(self.info.process, 0)
            if status == _winapi.WAIT_OBJECT_0:
                self.returncode = _winapi.GetExitCodeProcess(self.info.process)
            elif status != _winapi.WAIT_TIMEOUT:
                raise OSError(f"unexpected model wait status {status}")
        return self.returncode

    def wait(self):
        while self.poll() is None:
            self.idle()
        self.terminate()  # stdout may have closed before the process exited.
        return self.returncode

    def terminate(self):
        if self.stopped:
            return
        interrupted = isinstance(sys.exception(), KeyboardInterrupt)
        pending = False

        def defer(signum, frame):
            nonlocal pending
            pending = True

        previous = None
        try:
            if threading.current_thread() is threading.main_thread():
                previous = signal.signal(signal.SIGINT, defer)
            self.stopped = True
            _stop(self)
            if self.info.process:
                self.returncode = _winapi.GetExitCodeProcess(self.info.process)
            self.deadline = time.monotonic() + _CLEANUP_SECONDS
        except BaseException as exc:
            self.stopped = True
            cancelled = interrupted or pending or isinstance(exc, KeyboardInterrupt)
            raise CleanupUnconfirmed(exc, cancelled) from exc
        finally:
            if previous is not None:
                signal.signal(signal.SIGINT, previous)
        if pending and not interrupted:
            raise KeyboardInterrupt


def _close_process(info):
    # Register before CreateProcessW: a pending SIGINT can surface on its return.
    for handle in (info.thread, info.process):
        if handle:
            _winapi.CloseHandle(handle)


def launch(owner: ExitStack, argv, cwd, env):
    job = _create(None, None)
    _check(job)
    owner.callback(_winapi.CloseHandle, job)
    limits = _Limits()
    limits.basic.flags = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
    _check(_set(job, 9, ct.byref(limits), ct.sizeof(limits)))
    info = _Process()
    owner.callback(_close_process, info)
    worker = _Worker(job, info, owner.enter_context(ExitStack()))
    worker.port = _port(-1, None, 0, 1)
    _check(worker.port)
    owner.callback(_winapi.CloseHandle, worker.port)
    association = (_ptr * 2)(1, worker.port)  # JobObjectAssociateCompletionPortInformation
    _check(_set(job, 7, ct.byref(association), ct.sizeof(association)))
    owner.callback(worker.terminate)
    with ExitStack() as setup:
        read, write = os.pipe()
        setup.callback(os.close, write)
        pipe = owner.enter_context(_Pipe(read, "rb"))
        stdin = setup.enter_context(open(os.devnull, "rb"))
        current = _winapi.GetCurrentProcess()
        handles = (wt.HANDLE * 2)()
        for i, fd in enumerate((stdin.fileno(), write)):
            handles[i] = _winapi.DuplicateHandle(
                current, msvcrt.get_osfhandle(fd), current, 0, True, _winapi.DUPLICATE_SAME_ACCESS
            )
            setup.callback(_winapi.CloseHandle, handles[i])
        size = _size()
        if _init(None, 2, 0, ct.byref(size)) or ct.get_last_error() != 122:
            raise ct.WinError(ct.get_last_error())
        attrs = ct.create_string_buffer(size.value)
        _check(_init(attrs, 2, 0, ct.byref(size)))
        setup.callback(_delete, attrs)
        jobs = (wt.HANDLE * 1)(job)
        for key, data in ((_HANDLE_LIST, handles), (_JOB_LIST, jobs)):
            _check(_update(attrs, 0, key, data, ct.sizeof(data), None, None))
        startup = _Startup(
            cb=ct.sizeof(_Startup),
            flags=subprocess.STARTF_USESTDHANDLES,
            stdin=handles[0],
            stdout=handles[1],
            stderr=handles[1],
            attributes=ct.addressof(attrs),
        )
        command = subprocess.list2cmdline(argv)
        if "\0" in command or "\0" in os.fspath(cwd):
            raise ValueError("embedded null character")
        entries = []
        for key in sorted(env, key=str.upper):
            if not key or "=" in key[1:] or "\0" in key or "\0" in env[key]:
                raise ValueError("invalid environment")
            entries.append(f"{key}={env[key]}\0")
        block = ct.create_unicode_buffer("".join(entries))
        # EXTENDED_STARTUPINFO_PRESENT | CREATE_UNICODE_ENVIRONMENT. No uncontained retry.
        _check(
            _start(
                os.fspath(argv[0]),
                ct.create_unicode_buffer(command),
                None,
                None,
                True,
                0x80400,
                block,
                os.fspath(cwd),
                ct.byref(startup),
                ct.byref(info),
            )
        )
    worker.connect(pipe)
    return worker
