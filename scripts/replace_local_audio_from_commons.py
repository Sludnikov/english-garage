#!/usr/bin/env python3
"""Replace synthesized pronunciations with verified Commons recordings."""

import argparse
import concurrent.futures
import json
import os
import subprocess
import tempfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CARDS = ROOT / "dist/cards.json"
AUDIO = ROOT / "dist/assets/audio"


def convert(card: dict, ffmpeg: str) -> tuple[str, str]:
    target = AUDIO / f"{card['id']}.m4a"
    with tempfile.TemporaryDirectory(prefix="eg-commons-audio-") as directory:
        source = Path(directory) / "source.ogg"
        result = Path(directory) / "result.m4a"
        error = None
        for attempt in range(3):
            try:
                request = urllib.request.Request(card["audio"], headers={
                    "User-Agent": "EnglishGarage/1.0 (offline pronunciation cache)"})
                with urllib.request.urlopen(request, timeout=40) as response:
                    source.write_bytes(response.read())
                if source.stat().st_size < 1000:
                    raise ValueError("Audio download was too small")
                break
            except Exception as exc:
                error = exc
                time.sleep(2 * (attempt + 1))
        else:
            return card["id"], f"download failed: {error}"
        command = [ffmpeg, "-hide_banner", "-nostdin", "-loglevel", "error",
                   "-i", str(source), "-ac", "1", "-ar", "44100", "-c:a", "aac",
                   "-b:a", "64k", "-movflags", "+faststart", "-y", str(result)]
        completed = subprocess.run(command, capture_output=True, text=True)
        if completed.returncode or not result.exists() or result.stat().st_size < 2000:
            return card["id"], f"conversion failed: {completed.stderr[-300:]}"
        os.replace(result, target)
    return card["id"], "ok"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--only", nargs="*")
    args = parser.parse_args()
    cards = json.loads(CARDS.read_text(encoding="utf-8"))
    wanted = set(args.only or [])
    selected = [card for card in cards if card.get("audioVerified") and card.get("audio")
                and (not wanted or card["word"] in wanted or card["id"] in wanted)]
    print(f"Converting {len(selected)} verified recordings", flush=True)
    failures = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(convert, card, args.ffmpeg): card for card in selected}
        for index, future in enumerate(concurrent.futures.as_completed(futures), 1):
            card_id, status = future.result()
            if status != "ok":
                failures.append((card_id, status))
            if index % 50 == 0 or index == len(selected):
                print(f"Processed {index}/{len(selected)}; failures {len(failures)}", flush=True)
    if failures:
        print("Failures:", failures[:30], flush=True)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
