#!/usr/bin/env python3
"""Reapply manually reviewed vocabulary and image fixes to the static release."""

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CARDS = ROOT / "dist/cards.json"
FIXES = ROOT / "data/reviewed-card-fixes.json"


def main():
    cards = json.loads(CARDS.read_text(encoding="utf-8"))
    fixes = json.loads(FIXES.read_text(encoding="utf-8"))
    by_id = {card["id"]: card for card in cards}
    missing = set(fixes) - set(by_id)
    if missing:
        raise SystemExit(f"Unknown card IDs: {sorted(missing)}")
    for card_id, fix in fixes.items():
        if "image" in fix and not (ROOT / "dist" / fix["image"]).is_file():
            raise SystemExit(f"Missing reviewed image: {fix['image']}")
        by_id[card_id].update(fix)
    CARDS.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Applied {len(fixes)} reviewed card fixes")


if __name__ == "__main__":
    main()
