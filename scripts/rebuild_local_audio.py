#!/usr/bin/env python3
"""Build consistent offline pronunciations with the macOS Samantha voice."""

import argparse
import concurrent.futures
import json
import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CARDS = ROOT / "dist/cards.json"
AUDIO = ROOT / "dist/assets/audio"
COMMONS_REPLACEMENTS = {"gentlemen-software", "gentlemen-drawer", "dark-belly"}


def make_audio(card: dict, ffmpeg: str) -> tuple[str, str]:
    with tempfile.TemporaryDirectory(prefix="eg-say-") as directory:
        source = Path(directory) / "voice.aiff"
        result = Path(directory) / "voice.m4a"
        try:
            speech = subprocess.run(["say", "-v", "Samantha", "-r", "180", "-o", str(source), card["word"]],
                                    capture_output=True, text=True, timeout=15)
        except subprocess.TimeoutExpired:
            return card["id"], "speech timed out"
        if speech.returncode or not source.exists() or source.stat().st_size < 6000:
            return card["id"], f"speech failed: {speech.stderr[-200:]}"
        try:
            encoded = subprocess.run([ffmpeg, "-hide_banner", "-nostdin", "-loglevel", "error",
                                      "-i", str(source), "-ac", "1", "-ar", "44100", "-c:a", "aac",
                                      "-b:a", "64k", "-movflags", "+faststart", "-y", str(result)],
                                     capture_output=True, text=True, timeout=15)
        except subprocess.TimeoutExpired:
            return card["id"], "encoding timed out"
        if encoded.returncode or not result.exists() or result.stat().st_size < 2000:
            return card["id"], f"encoding failed: {encoded.stderr[-200:]}"
        os.replace(result, AUDIO / f"{card['id']}.m4a")
    return card["id"], "ok"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--only", nargs="*")
    args = parser.parse_args()
    cards = json.loads(CARDS.read_text(encoding="utf-8"))
    wanted = set(args.only or [])
    selected = []
    for card in cards:
        if card["id"] in COMMONS_REPLACEMENTS or (wanted and card["word"] not in wanted and card["id"] not in wanted):
            continue
        target = AUDIO / f"{card['id']}.m4a"
        if not wanted and target.exists():
            details = subprocess.run(["afinfo", str(target)], capture_output=True, text=True)
            if details.returncode == 0 and "44100 Hz" in details.stdout:
                continue
        selected.append(card)
    print(f"Generating {len(selected)} pronunciations", flush=True)
    failures = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(make_audio, card, args.ffmpeg): card for card in selected}
        for index, future in enumerate(concurrent.futures.as_completed(futures), 1):
            card_id, status = future.result()
            if status != "ok":
                failures.append((card_id, status))
            if index % 100 == 0 or index == len(selected):
                print(f"Generated {index}/{len(selected)}; failures {len(failures)}", flush=True)
    if failures:
        print("Failures:", failures[:30], flush=True)
        raise SystemExit(1)
    if not wanted:
        for card in cards:
            card["localAudioSource"] = ("Wikimedia Commons" if card["id"] in COMMONS_REPLACEMENTS
                                        else "Samantha (macOS)")
        CARDS.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
