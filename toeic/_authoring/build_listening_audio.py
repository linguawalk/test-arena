"""Build the committed listening WAVs on Windows using local OneCore voices."""

import json
import os
from pathlib import Path
import subprocess
import tempfile
import wave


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


def prepare_tracks(parts):
    tracks = {}
    segments = []
    for part_key, part in parts.items():
        for group in part["sets"]:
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
            tracks[group["id"]] = []
            for line, silence in track:
                segment = {**line, "file": f"{len(segments):03d}.wav"}
                segments.append(segment)
                tracks[group["id"]].append((segment["file"], silence))
    return tracks, segments


def combine(track, directory, destination):
    with wave.open(str(destination), "wb") as output:
        output.setparams((1, 2, 22050, 0, "NONE", "not compressed"))
        for filename, delay in track:
            with wave.open(str(directory / filename), "rb") as clip:
                assert (clip.getnchannels(), clip.getsampwidth(), clip.getframerate()) == (1, 2, 22050)
                assert clip.getnframes() > 0, filename
                output.writeframes(clip.readframes(clip.getnframes()))
            output.writeframes(b"\0" * 2 * round(22050 * delay))


def main():
    parts = json.loads((ROOT / "_data" / "listening.json").read_text(encoding="utf-8-sig"))
    tracks, segments = prepare_tracks(parts)
    with tempfile.TemporaryDirectory(prefix="test-arena-speech-") as temporary:
        directory = Path(temporary)
        (directory / "segments.json").write_text(json.dumps(segments), encoding="utf-8")
        env = {**os.environ, "TEST_ARENA_TTS": str(directory)}
        subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", SYNTHESIZE], env=env, check=True)
        for name, track in tracks.items():
            combine(track, directory, MEDIA / f"{name}.wav")
    print(f"Generated {len(tracks)} audio tracks from {len(segments)} voiced segments.")


if __name__ == "__main__":
    main()
