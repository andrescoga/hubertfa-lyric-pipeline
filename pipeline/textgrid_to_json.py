import argparse
import json
from pathlib import Path

import textgrid


CONFIG = Path(__file__).parent / "production_config.json"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--song",
        required=True,
        help="Song ID, e.g. 01, 07, 10"
    )
    args = parser.parse_args()

    with open(CONFIG, encoding="utf-8") as f:
        config = json.load(f)

    song = next(
        (s for s in config["songs"] if s["id"] == args.song),
        None
    )

    if not song:
        raise SystemExit(f"Song {args.song} not found in production_config.json")

    folder = Path(config["output_root"]) / song["folder"]

    input_path = folder / "TextGrid" / "alignment.TextGrid"
    output_path = folder / "words.json"

    if not input_path.exists():
        raise SystemExit(
            f"Missing TextGrid:\n{input_path}\n\n"
            f"Run alignment first:\n"
            f"python pipeline/run_alignment.py --song {args.song}"
        )

    tg = textgrid.TextGrid.fromFile(str(input_path))

    words = tg.getFirst("words")

    data = []

    for interval in words:
        text = interval.mark.strip()

        if not text:
            continue

        if text.upper() in {"SP", "AP", "EP"}:
            continue

        data.append({
            "text": text,
            "start": round(interval.minTime, 3),
            "end": round(interval.maxTime, 3)
        })

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"Song: {song['name']}")
    print(f"Saved {len(data)} words")
    print(f"Output: {output_path}")

    print("\nFirst 10 words:")

    for item in data[:10]:
        print(
            f"{item['start']:7.3f} → "
            f"{item['end']:7.3f}   "
            f"{item['text']}"
        )


if __name__ == "__main__":
    main()
