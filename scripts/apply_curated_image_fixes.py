"""Apply manually reviewed, directly matching frame assignments."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CARDS = ROOT / "dist/cards.json"
FIXES = ROOT / "data/curated-image-fixes.json"


def main():
    cards = json.loads(CARDS.read_text(encoding="utf-8"))
    by_id = {card["id"]: card for card in cards}
    fixes = json.loads(FIXES.read_text(encoding="utf-8"))
    for target_id, source_id in fixes.items():
        target, source = by_id[target_id], by_id[source_id]
        for key in ("image", "imageType", "imageSource", "imageCaption"):
            if key in source:
                target[key] = source[key]
            else:
                target.pop(key, None)
        target["imageDeck"] = source.get("imageDeck", source["deck"])
        target["imageVerifiedForWord"] = True
        target["imageContext"] = f"Кадр показывает: {target['ru'].split(';')[0]}."
    CARDS.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Applied {len(fixes)} visually reviewed frame assignments")


if __name__ == "__main__":
    main()
