import argparse
import json
from pathlib import Path


CONFIG = Path(__file__).parent / "production_config.json"


def split_balanced(text, max_chars):
    """
    Split one lyric line into the minimum number of visual lines,
    each <= max_chars, while trying to balance their lengths.
    """

    words = text.split()

    if not words:
        return [""]

    for word in words:
        if len(word) > max_chars:
            raise ValueError(
                f"Word exceeds {max_chars} characters: '{word}'"
            )

    # All possible valid partitions.
    solutions = []

    def search(index, current):
        if index == len(words):
            solutions.append(current[:])
            return

        line = ""

        for i in range(index, len(words)):
            candidate = words[i] if not line else line + " " + words[i]

            if len(candidate) > max_chars:
                break

            line = candidate
            search(i + 1, current + [line])

    search(0, [])

    if not solutions:
        raise ValueError(f"Could not split line: {text}")

    # First priority: use as few visual lines as possible.
    min_lines = min(len(solution) for solution in solutions)

    solutions = [
        solution
        for solution in solutions
        if len(solution) == min_lines
    ]

    # Second priority: make line lengths as similar as possible.
    def balance_score(solution):
        lengths = [len(line) for line in solution]

        spread = max(lengths) - min(lengths)

        average = sum(lengths) / len(lengths)

        variance = sum(
            (length - average) ** 2
            for length in lengths
        )

        return spread, variance

    return min(solutions, key=balance_score)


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
        raise SystemExit(
            f"Song {args.song} not found in production_config.json"
        )

    folder = Path(config["output_root"]) / song["folder"]

    input_path = folder / "lines.json"
    output_path = folder / "ae_lines.json"

    if not input_path.exists():
        raise SystemExit(
            f"Missing:\n{input_path}\n\n"
            f"Run first:\n"
            f"python pipeline/words_to_lines.py --song {args.song}"
        )

    with open(input_path, encoding="utf-8") as f:
        lines = json.load(f)

    max_chars = config["max_characters_per_line"]
    uppercase = config.get("uppercase", True)

    results = []

    for item in lines:

        display_source = item["text"]

        if uppercase:
            display_source = display_source.upper()

        visual_lines = split_balanced(
            display_source,
            max_chars
        )

        results.append({
            "text": item["text"],
            "display_text": "\n".join(visual_lines),
            "start": item["start"],
            "end": item["end"]
        })

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(
            results,
            f,
            indent=2,
            ensure_ascii=False
        )

    print(f"Song: {song['name']}")
    print(f"Formatted lines: {len(results)}")
    print(f"Maximum characters per visual line: {max_chars}")
    print(f"Output: {output_path}")

    print("\nFirst 10 formatted lyrics:\n")

    for item in results[:10]:
        print(
            f"{item['start']:7.3f} → {item['end']:7.3f}"
        )
        print(item["display_text"])
        print("---")


if __name__ == "__main__":
    main()
