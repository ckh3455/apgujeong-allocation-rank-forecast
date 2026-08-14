from pathlib import Path

TARGET = Path("index.html")
BASE = "https://raw.githubusercontent.com/ckh3455/APGUJEONG-VIEW/main/releases/future-layout/v1/"
REPLACEMENTS = {
    'unitsUrl: "apgujeong_2_units.geojson"': f'unitsUrl: "{BASE}apgujeong_2_units.geojson"',
    'unitsUrl: "apgujeong_4_units.geojson"': f'unitsUrl: "{BASE}apgujeong_4_units.geojson"',
    'unitsUrl: "apgujeong_5_units.geojson"': f'unitsUrl: "{BASE}apgujeong_5_units.geojson"',
}


def main() -> None:
    text = TARGET.read_text(encoding="utf-8")
    changed = False
    for old, new in REPLACEMENTS.items():
        if new in text:
            continue
        if old not in text:
            raise SystemExit(f"expected legacy path not found: {old}")
        text = text.replace(old, new, 1)
        changed = True
    if changed:
        TARGET.write_text(text, encoding="utf-8")
        print("rank-forecast unit assets cut over to future-layout/v1")
    else:
        print("rank-forecast already uses future-layout/v1")


if __name__ == "__main__":
    main()
