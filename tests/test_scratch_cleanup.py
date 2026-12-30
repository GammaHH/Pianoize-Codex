"""Exercise scratch ownership when another exception replaces the cleanup failure."""

import shutil
from contextlib import ExitStack

import pytest
import typer

from pianoize import prepare_cli, tsumugi


@pytest.mark.parametrize("later", ["interrupt", "close", "flush", "none", "success", "ordinary"])
def test_scratch_cleanup_chain(tmp_path, monkeypatch, capsys, later):
    attempts = []
    remove = shutil.rmtree

    def record(path, *args, **kwargs):
        attempts.append(path)
        return remove(path, *args, **kwargs)

    monkeypatch.setattr(shutil, "rmtree", record)
    if later in ("success", "ordinary"):
        with ExitStack() as stack:
            if later == "ordinary":
                stack.enter_context(pytest.raises(OSError, match="ordinary"))
            scratch = stack.enter_context(prepare_cli._scratch(tmp_path))
            if later == "ordinary":
                raise OSError("ordinary")
        assert len(attempts) == 1 and not scratch.exists()
        return

    reason = OSError("missing exit proof")
    failures = []

    def stop():
        failure = tsumugi.CleanupUnconfirmed(reason, later == "interrupt")
        failures.append(failure)
        raise failure from reason

    def finish():
        if later == "interrupt":
            raise KeyboardInterrupt
        if later != "none":
            raise OSError(f"log {later} failed")

    with pytest.raises(BaseException) as caught, prepare_cli._scratch(tmp_path) as scratch:
        marker = scratch / "writer"
        marker.write_text("active")
        with ExitStack() as owner:
            owner.callback(finish)
            owner.callback(stop)

    print("rmtree calls", attempts)
    assert not attempts
    assert marker.read_text() == "active"
    assert isinstance(caught.value, typer.Exit)
    assert caught.value.exit_code == (130 if later == "interrupt" else 1)
    message = capsys.readouterr().err
    assert "missing exit proof" in message and str(scratch) in message
    last = caught.value.__cause__
    if later != "none":
        assert last.__context__ is failures[0]
        assert ("KeyboardInterrupt" if later == "interrupt" else f"log {later} failed") in message
    else:
        assert last is failures[0]
    assert failures[0].__cause__ is reason


def test_existing_cleanup_failure_and_next_scratch_are_independent(tmp_path):
    failure = tsumugi.CleanupUnconfirmed(OSError("unconfirmed"), False)
    with pytest.raises(typer.Exit) as caught, prepare_cli._scratch(tmp_path) as retained:
        raise failure
    assert caught.value.__cause__ is failure
    assert retained.exists()
    with prepare_cli._scratch(tmp_path) as normal:
        assert normal.exists()
    assert retained.exists() and not normal.exists()
