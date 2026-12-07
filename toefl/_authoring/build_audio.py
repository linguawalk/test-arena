"""Build the published TOEFL listening and speaking prompt tracks."""
from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "toeic" / "_authoring"))
from build_listening_audio import SYNTHESIZE, combine


def main():
    bank = json.loads((ROOT / "toefl" / "bank.json").read_text(encoding="utf8"))
    segments, tracks = [], {}
    for section in bank.values():
        for topic in section["types"].values():
            for task in topic["sets"]:
                lines = task.get("lines")
                if not lines:
                    continue
                track = tracks.setdefault(task["id"], [])
                for line in lines:
                    filename = f"{len(segments):03}.wav"
                    segments.append({**line, "file": filename})
                    track.append((filename, 0.35))
    media = ROOT / "toefl" / "media"
    media.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="toefl-audio-") as directory:
        temp = Path(directory)
        (temp / "segments.json").write_text(json.dumps(segments), encoding="utf8")
        env = {**os.environ, "TEST_ARENA_TTS": directory}
        subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", SYNTHESIZE],
                       env=env, check=True)
        for track_id, track in tracks.items():
            combine(track, temp, media / f"{track_id}.mp3")
    print(f"Generated {len(tracks)} TOEFL tracks.")


if __name__ == "__main__":
    main()
