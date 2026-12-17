import os
import signal
import sys

import mido
from test_grid import source_midi
from typer.testing import CliRunner

from pianoize import cli, tsumugi
from pianoize.video_cli import _quote_path

SCORE = """format 1
== theme | pedal=chord
bar 1 | 0:C
  M 0:C5:4 4:E5:4 8:G5:4 12:E5:4
  L 0:C3:16
bar 2 | 0:F
  M 0:F5:4 4:A5:4 8:C6:4 12:A5:4
  L 0:F3:16
"""


def test_optional_hangup(monkeypatch):
    monkeypatch.delattr(signal, "SIGHUP", raising=False)
    calls = []
    monkeypatch.setattr(signal, "signal", lambda sig, handler: calls.append((sig, handler)))
    cli._stop_on_signals()
    assert calls == [(signal.SIGTERM, signal.default_int_handler)]


def test_platform_worker_paths(tmp_path):
    install = tsumugi.Install(tmp_path)
    for path in (install.cover_python, install.tsumugi_python):
        expected = ("Scripts", "python.exe") if os.name == "nt" else ("bin", "python")
        assert path.parts[-2:] == expected
    assert tsumugi._call([sys.executable, "-c", "print('鋼琴')"]).strip() == "鋼琴"
    if os.name == "nt":
        assert _quote_path(tmp_path / "a'b") == f"'{tmp_path}\\a''b'"


def test_synthetic_arrangement(tmp_path, tick_midi):
    root = tmp_path / "第三階段 MIDI"
    root.mkdir()
    cover = root / "cover.mid"
    notes = [(i * 480, (i + 1) * 480, n, 80)
             for i, n in enumerate([72, 76, 79, 76, 77, 81, 84, 81])]
    tick_midi(notes + [(0, 1920, 48, 70), (1920, 3840, 53, 70)],
              meta=[(0, mido.MetaMessage("time_signature"))]).save(cover)
    source = root / "source.mid"
    source_midi(tempos=[(0, 120)], piano=[n[:3] for n in notes]).save(source)
    score = root / "score.txt"
    runner = CliRunner()

    def invoke(*args):
        result = runner.invoke(cli.app, list(map(str, args)))
        assert result.exit_code == 0, (result.output, result.exception)
        return result.stdout

    grid = root / "grid.mid"
    invoke("build-grid", source, "-o", grid)
    for version, text in enumerate([SCORE, SCORE.replace("F3:16", "F3:8 8:C4:8")]):
        score.write_text(text, encoding="utf-8")
        for timing in (cover, grid):
            assert invoke("check-arrangement", score, "--cover", timing).strip() == "clean"
            assert invoke("check-arrangement", score, "--cover", timing, "--full").strip() == "clean"
            outputs = [root / f"{timing.stem}-{version}-{i}.mid" for i in range(2)]
            for out in outputs:
                invoke("build-arrangement", score, "--cover", timing, "-o", out)
            assert outputs[0].read_bytes() == outputs[1].read_bytes()
            right, left = mido.MidiFile(outputs[0]).tracks
            assert [right.name, left.name] == ["Right Hand", "Left Hand"]
            for channel, hand in enumerate((right, left)):
                assert {m.channel for m in hand if hasattr(m, "channel")} == {channel}
            assert [m.note for m in left if m.type == "note_on" and m.velocity] == (
                [48, 53, 60] if version else [48, 53]
            )
