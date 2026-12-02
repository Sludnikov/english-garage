"""Apply manually reviewed, directly matching frame assignments."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CARDS = ROOT / "dist/cards.json"
FIXES = ROOT / "data/curated-image-fixes.json"
CONTEXTS = {
    "gentlemen-chess": "Перед героями стоят огромные шахматные фигуры.",
    "potter-pregnant": "В кадре стоит беременная женщина.",
    "potter-running": "Человек бежит через лес.",
    "gentlemen-elderly": "Перед камерой пожилой седобородый мужчина.",
    "potter-wet": "Герои промокли под сильным дождём.",
    "potter-declaration": "На стене висит официальный указ.",
    "dark-electrical": "В лаборатории работают электрические установки.",
    "potter-singing": "Хор учеников поёт.",
    "gentlemen-naked": "Мужчина сидит без рубашки.",
    "gentlemen-electricity": "Электрические установки светятся в лаборатории.",
    "gentlemen-steam": "Паровоз выпускает клубы пара.",
    "potter-fog": "Лес покрыт густым туманом.",
    "potter-feast": "Гости едят за большим столом.",
    "potter-religious": "Люди собрались в церкви.",
    "potter-mechanical": "В кадре видны детали механизма.",
    "dark-lightning": "Над замком сверкает молния.",
    "dark-financial": "В кадре лежат пачки денег.",
    "potter-wrist": "На запястье виден браслет.",
    "potter-aggressive": "Человек наносит удар другому.",
    "potter-violent": "Человек наносит удар другому.",
    "dark-nuclear": "В кадре видна атомная электростанция.",
    "potter-sandy": "Вокруг дома простираются песчаные дюны.",
    "gentlemen-industrial": "В кадре видна крупная электростанция.",
    "gentlemen-teaching": "Учитель ведёт урок перед классом.",
    "gentlemen-support": "Гарри и Гермиона поддерживают раненого Рона.",
    "gentlemen-curse": "Волан-де-Морт произносит заклинание и направляет палочку.",
    "dark-diary": "На раскрытой странице дневника появляется запись.",
    "dark-golden": "Гарри держит золотой снитч.",
    "dark-playground": "За Гарри видны качели детской площадки.",
    "potter-burn": "Помещение охвачено сильным огнём.",
    "gentlemen-cash": "В кадре лежат пачки наличных денег.",
    "gentlemen-police": "У автомобиля действует полицейский в защитной экипировке.",
    "gentlemen-road": "Мотоциклисты едут по городской дороге.",
    "dark-enormous": "Огромный дракон занимает почти всё помещение.",
}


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
        target["imageContext"] = CONTEXTS[target_id]
    CARDS.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Applied {len(fixes)} visually reviewed frame assignments")


if __name__ == "__main__":
    main()
