import argparse
import json
import re
from pathlib import Path

CONFIG = Path(__file__).parent / "production_config.json"


def normalize(text):
    text = text.replace("’", "'").replace("‘", "'")
    text = text.lower()

    # Convert common dropped-g lyric spellings into
    # dictionary-friendly forms for forced alignment.
    #
    # drivin'  -> driving
    # goin'    -> going
    # nothin'  -> nothing
    text = re.sub(r"\b([a-z]+)in'(?=\s|$)", r"\1ing", text)

    text = re.sub(r"[^\w\s']", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--song", required=True, help="Song ID, e.g. 07")
    args = parser.parse_args()

    with open(CONFIG) as f:
        config = json.load(f)

    song = next(
        (s for s in config["songs"] if s["id"] == args.song),
        None
    )

    if not song:
        raise SystemExit(f"Song {args.song} not found.")

    folder = Path(config["output_root"]) / song["folder"]
    lyrics_path = folder / "lyrics.txt"

    if not lyrics_path.exists():
        raise SystemExit(f"Missing: {lyrics_path}")

    raw_lines = lyrics_path.read_text().splitlines()

    lines = []

    for line in raw_lines:
        line = line.strip()

        if not line:
            continue

        # Ignore labels such as [Verse 1], [Chorus], etc.
        if line.startswith("[") and line.endswith("]"):
            continue

        normalized = normalize(line)

        if normalized:
            lines.append({
                "text": line,
                "normalized": normalized
            })

    # Continuous text for HuBERTFA
    lab_text = " ".join(line["normalized"] for line in lines)

    (folder / "alignment.lab").write_text(lab_text)
    (folder / "lyrics_lines.json").write_text(
        json.dumps(lines, indent=2)
    )

    print(f"Prepared {len(lines)} lyric lines")
    print(f"LAB:  {folder / 'alignment.lab'}")
    print(f"JSON: {folder / 'lyrics_lines.json'}")


if __name__ == "__main__":
    main()
