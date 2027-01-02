"""All with made-up signals: a sine of 440 Hz, a sawtooth of 220 Hz from -4 to 4 V and a slow wave
from 1 to 3 V."""

import _thread
import ast
import csv
import inspect
import itertools
import os
import struct
import sys
import threading
import time
from pathlib import Path

import numpy as np
import pytest

import labor_scope
from labor_scope import Scope, find

RATE = 48_000_000 / 333 / 3


@pytest.fixture
def scope():
    with Scope(demo=True) as scope:
        yield scope


def press_ctrl_c(seconds):
    timer = threading.Timer(seconds, _thread.interrupt_main)
    timer.start()
    return timer


def read_wav(path):
    data = path.read_bytes()
    assert data[:4] == b"RIFF" and struct.unpack("<I", data[4:8])[0] == len(data) - 8
    assert struct.unpack("<I", data[40:44])[0] == len(data) - 44
    return np.frombuffer(data, "<f4", offset=44).reshape(-1, 3).T * 10


def test_settings(scope):
    assert scope.settings["time"] == "1ms" and len(scope.settings) == 52
    settings = scope.set(time=5, range2="500mV", offset=-1.2, show="1+2", width=np.int64(256))
    assert settings == scope.settings
    assert [settings[f"range{ch}"] for ch in (1, 2, 3)] == ["5V", "500mV", "5V"]
    assert {settings[f"offset{ch}"] for ch in (1, 2, 3)} == {"-1.2V"}
    assert (settings["time"], settings["show"], settings["width"]) == ("5ms", "1+2", "256")
    # What is shown can be given back.
    assert scope.set(**settings) == settings
    with pytest.raises(ValueError, match="nothing: unknown"):
        scope.set(nothing=1)
    with pytest.raises(ValueError, match="range: choose from 5V"):
        scope.set(time=7, range="7V")
    assert scope.settings == settings, "a wrong value changes nothing"


def test_states(scope):
    assert scope.set(lissajous_time=500, screen="tuner")["lissajous-time"] == "500ms"
    with pytest.raises(OSError, match="State 2 of the Scope is empty"):
        scope.load_state(2)
    scope.save_state(2)
    scope.set(lissajous_time=10)
    with pytest.raises(OSError, match="filled already"):
        scope.save_state(2)
    assert scope.load_state(2)["lissajous-time"] == "500ms"
    with pytest.raises(ValueError, match="states 1 to 8"):
        scope.save_state(9, overwrite=True)


def test_picture(scope):
    picture = scope.read()
    assert picture.low.shape == picture.high.shape == (3, 512)
    assert picture.low.dtype == np.float32
    assert picture.time.shape == (512,) and picture.time[1] == pytest.approx(1 / RATE)
    assert not picture.torn
    sine, saw, _ = picture.measure()
    assert sine.frequency == pytest.approx(440, abs=3)
    assert (saw.min, saw.max) == pytest.approx((-4, 4), abs=0.1)
    assert saw.max == pytest.approx(picture.high[1].max())
    assert saw.peak_to_peak == pytest.approx(saw.max - saw.min) and not saw.clipped
    assert repr(saw).startswith("Measurement(min=-") and "clipped=False" in repr(saw)

    scope.set(width=128, time=32, range1="100mV")
    picture = scope.read(time=1)  # version 2 knows better
    assert picture.low.shape == (3, 128)
    assert picture.time[1] == pytest.approx(32 / RATE)
    assert picture.measure()[0].clipped and (picture.high[1] - picture.low[1]).min() > 1
    assert picture.measure()[1].frequency is None


@pytest.mark.parametrize(
    "good",
    [
        {"range": "5V"},
        {"range": "5V,500mV,0.2"},
        {"range": ["5V", 0.5, 1]},
        {"offset": np.array([0, -1.5, 20])},
        {"range": 2, "offset": -1, "time": 2000, "width": 128},
    ],
)
def test_settings_for_the_original_firmware(scope, good):
    scope.read(**good)


@pytest.mark.parametrize(
    "wrong",
    [
        {"range": 7},
        {"range": ["5V", "1V"]},
        {"offset": 21},
        {"offset": float("nan")},
        {"time": 0},
        {"time": 70_000},
        {"width": 100},
    ],
)
def test_wrong_settings_for_the_original_firmware(scope, wrong):
    with pytest.raises(ValueError, match=next(iter(wrong))):
        scope.read(**wrong)


def test_record(scope, tmp_path):
    take = scope.record(0.5)
    assert take.volts.shape == (3, round(0.5 * RATE)) and take.volts.dtype == np.float32
    assert take.rate == pytest.approx(RATE) and take.gaps == []
    assert take.time[0] == 0 and take.time[-1] == pytest.approx(0.5, abs=1e-4)
    sine, saw, slow = take.measure()
    assert sine.frequency == pytest.approx(440, abs=0.5)
    assert (saw.min, saw.max) == pytest.approx((-4, 4), abs=0.05)
    assert 1.9 < slow.mean < 3
    assert np.abs(np.diff(take.volts[0])).max() < 0.4, "no jumps"

    take.save(tmp_path / "take.wav")
    np.testing.assert_allclose(read_wav(tmp_path / "take.wav"), take.volts, atol=1e-5)
    take.save(str(tmp_path / "take.csv"))
    with open(tmp_path / "take.csv") as file:
        rows = list(csv.reader(file))
    assert rows[0] == ["time_s", "ch1_v", "ch2_v", "ch3_v"]
    saved = np.array(rows[1:], float).T
    np.testing.assert_allclose(saved, [take.time, *take.volts], atol=1e-6)

    with pytest.raises(FileExistsError, match="already exists"):
        take.save(tmp_path / "take.wav")
    take.save(tmp_path / "take.wav", overwrite=True)
    with pytest.raises(FileNotFoundError, match="Cannot write"):
        take.save(tmp_path / "nowhere" / "take.wav")
    for seconds in (0, -1, float("nan"), float("inf")):
        with pytest.raises(ValueError, match="seconds"):
            scope.record(seconds)


def test_record_to_a_file(scope, tmp_path):
    path = tmp_path / "long.WAV"
    done = scope.record_to(path, seconds=0.3)
    assert (done.lost, done.gaps) == (0, 0) and done.seconds == pytest.approx(0.3, abs=1e-4)
    assert repr(done) == "Recorded(seconds=0.3, lost=0, gaps=0)"
    assert read_wav(path).shape == (3, round(0.3 * RATE))
    before = path.read_bytes()
    with pytest.raises(FileExistsError, match="already exists"):
        scope.record_to(path, 0.1)
    assert path.read_bytes() == before
    with pytest.raises(ValueError, match="2 hours"):
        scope.record_to(tmp_path / "new.wav", seconds=8000)
    assert not (tmp_path / "new.wav").exists()
    scope.record_to(path, 0.1, overwrite=True)
    assert read_wav(path).shape == (3, round(0.1 * RATE))


def test_ctrl_c_leaves_a_proper_file(scope, tmp_path):
    timer = press_ctrl_c(0.4)
    done = scope.record_to(tmp_path / "until.wav")
    timer.join()
    assert 0.2 < done.seconds < 2
    assert read_wav(tmp_path / "until.wav").shape[1] == round(done.seconds * RATE)

    timer = press_ctrl_c(0.4)
    with pytest.raises(KeyboardInterrupt):
        scope.record_to(tmp_path / "part.wav", seconds=60)
    timer.join()
    assert 0.2 * RATE < read_wav(tmp_path / "part.wav").shape[1] < 2 * RATE

    timer = press_ctrl_c(0.2)
    with pytest.raises(KeyboardInterrupt):
        scope.record(60)
    timer.join()
    scope.record(0.05)


def test_stream(scope):
    blocks = []
    for block in scope.stream():
        blocks.append(block)
        if block.time[-1] > 0.3:
            break
    volts = np.concatenate([block.volts for block in blocks], axis=1)
    times = np.concatenate([block.time for block in blocks])
    np.testing.assert_allclose(times, np.arange(len(times)) / RATE, atol=1e-9)
    assert np.abs(np.diff(volts[0])).max() < 0.4, "no jumps"
    assert len(blocks) > 5 and all(block.gaps == [] for block in blocks)
    # The loop has ended, so the Scope is free again.
    scope.record(0.05)

    with pytest.raises(RuntimeError, match="from the loop"):
        for _ in scope.stream():
            raise RuntimeError("from the loop")
    stream = scope.stream()
    with pytest.raises(OSError, match="recording already"):
        scope.record(0.05)
    next(stream)
    assert scope.set(time=3)["time"] == "3ms", "other work goes on"
    stream.close()
    assert list(stream) == []
    scope.record(0.05)


def test_close_from_another_thread(scope):
    """The loop ends, and does not wait for samples that no longer come."""
    stream = scope.stream()
    loop = threading.Thread(target=lambda: [None for _ in stream], daemon=True)
    loop.start()
    next(stream)
    stream.close()
    loop.join(5)
    assert not loop.is_alive()


def test_threads(scope):
    """One records while others read and change, and Python itself goes on."""
    takes, errors = [], []
    recording = threading.Thread(target=lambda: takes.append(scope.record(1.5)))

    def work(number):
        try:
            while recording.is_alive():
                scope.set(**{f"offset{number}": number})
                scope.read()
        except Exception as error:
            errors.append(error)

    recording.start()
    others = [threading.Thread(target=work, args=(number,)) for number in (1, 2, 3)]
    for thread in others:
        thread.start()
    longest, last = 0, time.perf_counter()
    while recording.is_alive():
        time.sleep(0.001)
        now = time.perf_counter()
        longest, last = max(longest, now - last), now
    for thread in [recording, *others]:
        thread.join()
    assert errors == [] and takes[0].volts.shape == (3, round(1.5 * RATE))
    assert takes[0].gaps == [] and longest < 0.3
    assert scope.settings["offset3"] == "3V"


def test_settings_do_not_wait_for_a_recording(scope):
    recording = threading.Thread(target=scope.record, args=(1,))
    recording.start()
    start = time.perf_counter()
    for _ in range(5):
        scope.set(time=2)
    assert recording.is_alive() and time.perf_counter() - start < 0.5
    recording.join()


def test_closed():
    scope = Scope(demo=True)
    stream = scope.stream()
    scope.close()
    scope.close()
    for use in (scope.read, scope.set, lambda: scope.settings, scope.stream, lambda: next(stream)):
        with pytest.raises(ValueError, match="closed"):
            use()


def stand_in(answer):
    """A serial port with a Scope behind it that answers each command with `answer(command)`."""
    if sys.platform != "linux":
        pytest.skip("needs a pseudo terminal as serial port")
    import tty

    device, port = os.openpty()
    tty.setraw(port)

    def work():
        while len(request := os.read(device, 8)) == 8:
            os.write(device, answer(int.from_bytes(request[6:], "little")))

    threading.Thread(target=work, daemon=True).start()
    return os.ttyname(port)


def test_original_firmware(tmp_path):
    # Per channel the lowest and then the highest values, in millivolts after range and offset.
    picture = np.zeros((3, 2, 512), "<i2")
    picture[:, :, :128] = np.array([[-2000, 1000], [1000, 2000], [0, 32767]])[:, :, None]
    parts = [picture.tobytes()[start : start + 768] for start in range(0, 6144, 768)]
    following = []
    silent = False

    def answer(command):
        if command == 1:
            following[:] = parts
        return following.pop(0) if command in (1, 2) and not silent else b""

    with Scope(stand_in(answer)) as scope:
        assert scope.settings is None
        picture = scope.read(range=("5V", "1V", "500mV"), offset=(0, 1, 0), time=10)
        assert picture.low.shape == (3, 128) and not picture.torn
        assert picture.time[1] == pytest.approx(10 / RATE)
        np.testing.assert_allclose(picture.low[:, 5], [-2, 0, 0], atol=1e-6)
        np.testing.assert_allclose(picture.high[:, 5], [1, 0.2, 3.2767], atol=1e-6)
        assert [channel.clipped for channel in picture.measure()] == [False, False, True]
        assert scope.read().high[1, 5] == 2, "the start settings of the Scope"
        for use in (
            lambda: scope.set(time=5),
            lambda: scope.record(1),
            lambda: scope.record_to(tmp_path / "take.wav"),
            scope.stream,
        ):
            with pytest.raises(OSError, match="original firmware") as error:
                use()
            assert not isinstance(error.value, ConnectionError)
        assert not (tmp_path / "take.wav").exists()
        assert scope.read().high[1, 5] == 2, "still works"
        silent = True
        with pytest.raises(ConnectionError, match="does not answer"):
            scope.read()


def test_missing_samples(tmp_path):
    def part(first, gaps, *frames):
        head = struct.pack("<2sHIHH", b"S\x01", len(frames), first, gaps, 0)
        return (head + np.array(frames, "<i2").tobytes()).ljust(768, b"\0")

    # The Scope had no room for 300 samples, and after that it was busy for a while.
    recording = [
        part(0, 0),
        part(0, 0, *[(1, 2, 3)] * 10),
        part(310, 0),
        part(310, 0, *[(9, 9, 9)] * 5),
        part(315, 1, *[(8, 8, 8)] * 5),
    ]
    following = []

    def answer(command):
        if command == 4:
            following[:] = recording
        if command in (4, 5):
            return following.pop(0) if following else b""
        return b"" if command == 6 else b"LS5\x01".ljust(764, b"\0") + b"5SL\x01"

    with Scope(stand_in(answer)) as scope:
        take = scope.record(320 / RATE)
        expected = np.repeat([[1, 2, 3], [9, 9, 9], [8, 8, 8]], [310, 5, 5], axis=0).T / 1000
        np.testing.assert_allclose(take.volts, expected, atol=1e-6)
        assert take.gaps == [(310, 300), (315, None)]

        done = scope.record_to(tmp_path / "direct.csv", 320 / RATE)
        assert (done.lost, done.gaps) == (300, 1)
        take.save(tmp_path / "take.csv")
        saved = (tmp_path / "take.csv").read_text()
        assert saved == (tmp_path / "direct.csv").read_text()
        rows = saved.splitlines()
        assert len(rows) == 21
        assert float(rows[11].split(",")[0]) == pytest.approx(310 / RATE, abs=1e-7)
        take.save(tmp_path / "take.wav")
        np.testing.assert_allclose(read_wav(tmp_path / "take.wav"), expected, atol=1e-6)

        blocks = list(itertools.islice(scope.stream(), 3))
        volts = np.concatenate([block.volts for block in blocks], axis=1)
        np.testing.assert_allclose(volts, expected, atol=1e-6)
        assert [block.gaps for block in blocks] == [[], [(300, 300)], [(0, None)]]
        assert blocks[2].time[0] == pytest.approx(315 / RATE)
        blocks[1].save(tmp_path / "block.wav")
        np.testing.assert_allclose(read_wav(tmp_path / "block.wav"), blocks[1].volts, atol=1e-6)

        # Now it goes silent in the middle. What came in before that is kept.
        with pytest.raises(ConnectionError, match=r"has ended\..* The first 0\.0 seconds are"):
            scope.record_to(tmp_path / "silent.csv", 60)
        assert (tmp_path / "silent.csv").read_text() == saved


def test_connection():
    assert isinstance(find(), list)
    with pytest.raises(ValueError, match="not both"):
        Scope("COM7", demo=True)
    with pytest.raises(ConnectionError, match="Cannot open no-such-port"):
        Scope(port="no-such-port")


def test_stubs():
    """The type stubs say the same as the library."""
    package = Path(labor_scope.__file__).parent
    assert (package / "py.typed").exists()
    stubs = ast.parse((package / "__init__.pyi").read_text(encoding="utf-8"))

    def compare(real, nodes):
        names = {node.name for node in nodes if not node.name.startswith("__")}
        assert names == {name for name in vars(real) if name[0] != "_" and name != "labor_scope"}
        for node in nodes:
            member = getattr(real, node.name)
            if node.name[0] != "_" or isinstance(node, ast.ClassDef):
                doc = inspect.getdoc(member) or ""
                assert (ast.get_docstring(node) or "").split() == doc.split(), node.name
            if isinstance(node, ast.ClassDef):
                compare(member, [n for n in node.body if isinstance(n, ast.FunctionDef)])
            elif callable(member) and node.name[0] != "_":
                wanted = node.args.posonlyargs + node.args.args + node.args.kwonlyargs
                wanted += [node.args.kwarg] if node.args.kwarg else []
                assert list(inspect.signature(member).parameters) == [a.arg for a in wanted]

    compare(labor_scope, [n for n in stubs.body if isinstance(n, ast.FunctionDef | ast.ClassDef)])
