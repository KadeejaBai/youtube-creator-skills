#!/usr/bin/env python3
"""Turn a storyboard JSON file into a narrated, animated vertical video."""
import argparse
import base64
import json
import os
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
FPS, RATE = 30, 48000
LINES = 6  # every template has six beats
CHORDS = {
    "cards": [[50, 57, 62, 66, 69], [47, 54, 59, 62, 69], [43, 50, 59, 62, 66], [45, 52, 57, 61, 64]],
    "split": [[48, 55, 60, 64, 67], [45, 52, 57, 60, 67], [41, 48, 57, 60, 64], [43, 50, 55, 59, 62]],
    "lists": [[53, 60, 65, 69, 72], [50, 57, 62, 65, 69], [46, 53, 62, 65, 69], [48, 55, 60, 64, 67]],
}


def check(board):
    """Return a list of mistakes in a storyboard."""
    template, data = board.get("template"), board.get("data", {})
    if template not in CHORDS:
        return [f"template must be one of: {', '.join(CHORDS)}"]
    issues = []
    lines = board.get("lines", [])
    if len(lines) != LINES or not all(isinstance(x, str) and x.strip() for x in lines):
        issues.append(f"lines must hold {LINES} sentences")
    if not board.get("brand"):
        issues.append("brand is missing")
    if template == "cards":
        if not data.get("before") or not data.get("after"):
            issues.append("data needs before and after headings")
        if len(data.get("cards", [])) != 3 or any(len(c) != 2 for c in data.get("cards", [])):
            issues.append("data.cards must hold three [label, text] pairs")
    elif template == "lists":
        if len(data.get("done", [])) != 3:
            issues.append("data.done must hold three items")
        if not 1 <= len(data.get("todo", [])) <= 6:
            issues.append("data.todo must hold one to six items")
    else:
        try:
            if data["income"] - data["bills"] - data["savings"] <= 0:
                issues.append("nothing is left after bills and savings")
            if not data["currency"]:
                issues.append("data.currency is empty")
        except (KeyError, TypeError):
            issues.append("data needs currency, income, bills and savings")
    return issues


def silent_marks(lines, wpm=150):
    """Estimated [start, end] for each line, for recording your own voice."""
    marks, at = [], 0.35
    for line in lines:
        length = max(1.2, len(line.split()) / wpm * 60)
        marks.append([round(at, 3), round(at + length, 3)])
        at += length + 0.55
    return marks, round(at + 1.3, 3)


def narrate(board, models):
    """Speak each line; return (samples at RATE, marks, duration)."""
    import numpy as np
    from kokoro_onnx import Kokoro

    engine = Kokoro(str(models / "kokoro-v1.0.int8.onnx"), str(models / "voices-v1.0.bin"))
    parts, marks, at, rate = [], [], 0.35, 24000
    parts.append(np.zeros(int(at * rate)))
    for line in board["lines"]:
        audio, _ = engine.create(line, voice=board.get("voice", "bf_emma"),
                                 speed=board.get("speed", 0.95), lang=board.get("lang", "en-gb"))
        loud = np.nonzero(np.abs(audio) > 0.01)[0]
        audio = audio[max(0, loud[0] - 600): loud[-1] + 2400]
        length = len(audio) / rate
        marks.append([round(at, 3), round(at + length, 3)])
        parts += [audio, np.zeros(int(0.55 * rate))]
        at += length + 0.55
    parts.append(np.zeros(int(1.3 * rate)))
    voice = np.concatenate(parts)
    duration = len(voice) / rate
    times = np.arange(int(duration * RATE)) / RATE
    voice = np.interp(times, np.arange(len(voice)) / rate, voice)
    return voice / np.abs(voice).max(), marks, duration


def music(template, duration):
    """A quiet generated pad with a few plucked notes, in stereo."""
    import numpy as np

    count = int(duration * RATE)
    t = np.arange(count) / RATE
    mix, bar = np.zeros((count, 2)), duration / 5
    pitch = lambda note: 440 * 2 ** ((note - 69) / 12)
    for index in range(5):
        chord = CHORDS[template][index % 4]
        s = t - index * bar
        swell = np.clip((s + 0.6) / 1.4, 0, 1) * np.clip((bar + 0.9 - s) / 1.5, 0, 1)
        for voice, note in enumerate(chord):
            for side in (0, 1):
                tone = pitch(note) * (1 + (side - 0.5) * 0.0016)
                mix[:, side] += swell**2 * 0.16 * np.sin(2 * np.pi * tone * t + voice)
        for beat, pick in enumerate((2, 4, 3, 4)):
            q = np.clip(t - index * bar - beat * bar / 4, 0, None)
            pluck = np.sin(2 * np.pi * pitch(chord[pick] + 12) * t) * np.exp(-2.2 * q) * (1 - np.exp(-90 * q))
            mix += pluck[:, None] * 0.12
    mix *= (np.clip(t / 0.8, 0, 1) * np.clip((duration - t) / 1.4, 0, 1))[:, None]
    return mix / np.abs(mix).max()


def draw(board, target, stills):
    """Write test frames to a folder, or every frame to a silent video."""
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("CHROME_PATH"))
        page = browser.new_page(viewport={"width": 1080, "height": 1920})
        page.goto((HERE / "scenes.html").as_uri())
        page.evaluate("b => setup(b.template, b)", board)

        def frame(at):
            shot = "t => { draw(t); return c.toDataURL('image/jpeg', .92).split(',')[1] }"
            return base64.b64decode(page.evaluate(shot, at))

        if stills:
            target.mkdir(parents=True, exist_ok=True)
            for number, (_, end) in enumerate(board["marks"], start=1):
                (target / f"beat-{number}.jpg").write_bytes(frame(end))
        else:
            encoder = subprocess.Popen(
                ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS),
                 "-c:v", "mjpeg", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                 "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-colorspace", "bt709",
                 "-color_primaries", "bt709", "-color_trc", "bt709", str(target)], stdin=subprocess.PIPE)
            for number in range(round(board["duration"] * FPS)):
                encoder.stdin.write(frame(number / FPS))
            encoder.stdin.close()
            if encoder.wait():
                raise SystemExit("ffmpeg could not encode the video")
        browser.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("storyboard")
    parser.add_argument("output", help="an .mp4 file, or a folder with --stills")
    parser.add_argument("--stills", action="store_true", help="draw one test frame per beat")
    parser.add_argument("--no-voice", action="store_true", help="music only, with estimated timing")
    parser.add_argument("--models", default=os.environ.get("KOKORO_MODELS", "models"),
                        help="folder holding the Kokoro model files")
    args = parser.parse_args()
    board = json.loads(Path(args.storyboard).read_text(encoding="utf-8"))
    issues = check(board)
    if issues:
        raise SystemExit("\n".join(f"Problem: {issue}" for issue in issues))
    voice = None
    if args.stills or args.no_voice:
        board["marks"], board["duration"] = silent_marks(board["lines"])
    else:
        voice, board["marks"], board["duration"] = narrate(board, Path(args.models))
    output = Path(args.output)
    if args.stills:
        draw(board, output, True)
        print(f"Test frames are in {output}")
        return
    import soundfile

    sound = music(board["template"], board["duration"]) * 0.1
    if voice is not None:
        sound += voice[: len(sound), None] * 0.75
    with tempfile.TemporaryDirectory() as folder:
        silent, track = Path(folder) / "silent.mp4", Path(folder) / "sound.wav"
        draw(board, silent, False)
        soundfile.write(track, sound, RATE)
        loudness = "loudnorm=I=-14:TP=-1.5:LRA=11" if voice is not None else "volume=1"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent), "-i", str(track),
                        "-c:v", "copy", "-af", f"{loudness},aresample={RATE}", "-c:a", "aac", "-b:a", "192k",
                        "-shortest", "-movflags", "+faststart", str(output)], check=True)
    print(f"{output}: {board['duration']:.1f} s")


if __name__ == "__main__":
    main()
