"""Build missing listening MP3s on Windows using OneCore and lameenc."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import wave
import lameenc


ROOT = Path(__file__).resolve().parents[2]
MEDIA = ROOT / "toeic" / "listening" / "media"
SYNTHESIZE = r"""
$ErrorActionPreference = 'Stop'
$directory = $env:TEST_ARENA_TTS
$segments = Get-Content -LiteralPath (Join-Path $directory 'segments.json') -Encoding UTF8 -Raw | ConvertFrom-Json
$voices = @{}
foreach ($name in @('Zira', 'David', 'Mark')) {
  $token = New-Object -ComObject SAPI.SpObjectToken
  $token.SetId("HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Speech_OneCore\Voices\Tokens\MSTTS_V110_enUS_${name}M")
  $voices[$name] = $token
}
$speaker = New-Object -ComObject SAPI.SpVoice
$speaker.Rate = 0
foreach ($segment in $segments) {
  $speaker.Voice = $voices[$segment.speaker]
  $output = New-Object -ComObject SAPI.SpFileStream
  $output.Format.Type = 22
  $output.Open((Join-Path $directory $segment.file), 3, $false)
  try {
    $speaker.AudioOutputStream = $output
    [void]$speaker.Speak([string]$segment.text, 16)
  } finally {
    $output.Close()
    [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($output)
  }
}
"""


def prepare_tracks(parts, refresh=()):
    tracks = {}
    segments = []
    cached = {}
    for part_key, part in parts.items():
        for group in part["sets"]:
            destination = MEDIA / f"{group['id']}.{group.get('extension', 'wav')}"
            if destination.exists() and group["id"] not in refresh:
                continue
            track = []
            for i, line in enumerate(group["lines"]):
                if part_key == "part1":
                    gap = 0.8
                elif part_key == "part2":
                    gap = 1.25 if i == 0 else 0.75
                else:
                    gap = 0.38
                track.append((line, gap))
            if part_key in {"part3", "part4"}:
                track[-1] = (track[-1][0], 1.5)
                for question in group["questions"]:
                    spoken_question = question["prompt"].replace("Look at the graphic.", "Look at the graphic. ")
                    track.append(({"speaker": "Zira", "text": f"Question {question['number']}. {spoken_question}"}, 3.0))
            tracks[destination] = []
            for line, silence in track:
                identifier = (line["speaker"], line["text"])
                if identifier not in cached:
                    segment = {**line, "file": f"{len(segments):04d}.wav"}
                    segments.append(segment)
                    cached[identifier] = segment["file"]
                tracks[destination].append((cached[identifier], silence))
    return tracks, segments


def combine(track, directory, destination):
    if destination.suffix == ".mp3":
        encoder = lameenc.Encoder()
        encoder.set_bit_rate(48)
        encoder.set_in_sample_rate(22050)
        encoder.set_channels(1)
        encoder.set_quality(3)
    frames = bytearray()
    for filename, delay in track:
        with wave.open(str(directory / filename), "rb") as clip:
            assert (clip.getnchannels(), clip.getsampwidth(), clip.getframerate()) == (1, 2, 22050)
            assert clip.getnframes() > 0, filename
            frames.extend(clip.readframes(clip.getnframes()))
        frames.extend(b"\0" * 2 * round(22050 * delay))
    if destination.suffix == ".mp3":
        destination.write_bytes(encoder.encode(bytes(frames)) + encoder.flush())
    else:
        with wave.open(str(destination), "wb") as output:
            output.setparams((1, 2, 22050, 0, "NONE", "not compressed"))
            output.writeframes(frames)


def main():
    parts = json.loads((ROOT / "_data" / "listening.json").read_text(encoding="utf-8-sig"))
    refresh = set(sys.argv[1:])
    ids = {group["id"] for part in parts.values() for group in part["sets"]}
    if refresh - ids:
        raise ValueError(f"Unknown track IDs: {sorted(refresh - ids)}")
    tracks, segments = prepare_tracks(parts, refresh)
    if not tracks:
        print("All listening tracks already exist.")
        return
    with tempfile.TemporaryDirectory(prefix="test-arena-speech-") as temporary:
        directory = Path(temporary)
        (directory / "segments.json").write_text(json.dumps(segments), encoding="utf-8")
        env = {**os.environ, "TEST_ARENA_TTS": str(directory)}
        subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", SYNTHESIZE], env=env, check=True)
        for destination, track in tracks.items():
            combine(track, directory, destination)
    print(f"Generated {len(tracks)} audio tracks from {len(segments)} voiced segments.")


if __name__ == "__main__":
    main()
