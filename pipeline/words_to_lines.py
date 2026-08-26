import argparse
import json
import re
from pathlib import Path


CONFIG = Path(__file__).parent / "production_config.json"

MAX_LOOKAHEAD = 8


def normalize_words(text):
    text = text.lower()
    text = text.replace("’", "'").replace("‘", "'")
    text = re.sub(r"[^\w\s']", "", text)
    return text.split()


def find_expected_ahead(expected, index, target):
    end = min(len(expected), index + MAX_LOOKAHEAD + 1)

    for i in range(index + 1, end):
        if expected[i]["word"] == target:
            return i - index

    return None


def find_actual_ahead(actual, index, target):
    end = min(len(actual), index + MAX_LOOKAHEAD + 1)

    for i in range(index + 1, end):
        if actual[i]["norm"] == target:
            return i - index

    return None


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

    words_path = folder / "words.json"
    lyrics_path = folder / "lyrics_lines.json"
    output_path = folder / "lines.json"

    if not words_path.exists():
        raise SystemExit(f"Missing:\n{words_path}")

    if not lyrics_path.exists():
        raise SystemExit(f"Missing:\n{lyrics_path}")

    with open(words_path, encoding="utf-8") as f:
        words = json.load(f)

    with open(lyrics_path, encoding="utf-8") as f:
        lyric_lines = json.load(f)

    # ------------------------------------------------------------
    # PREPARE ACTUAL HUBERTFA WORDS
    # ------------------------------------------------------------

    actual = []

    for item in words:

        normalized = normalize_words(item["text"])

        if not normalized:
            continue

        actual.append({
            "norm": normalized[0],
            "data": item
        })

    # ------------------------------------------------------------
    # FLATTEN EXPECTED LYRIC WORDS
    # ------------------------------------------------------------

    expected = []

    for line_index, line in enumerate(lyric_lines):

        line_words = normalize_words(line["normalized"])

        for word in line_words:

            expected.append({
                "word": word,
                "line": line_index
            })

    # One list of matched HuBERTFA words per lyric line.
    matches_by_line = [
        [] for _ in lyric_lines
    ]

    expected_index = 0
    actual_index = 0

    missing_expected = []
    extra_actual = []
    substitutions = []

    # ------------------------------------------------------------
    # RESILIENT SEQUENCE MATCHING
    # ------------------------------------------------------------

    while (
        expected_index < len(expected)
        and actual_index < len(actual)
    ):

        expected_word = expected[expected_index]["word"]
        actual_word = actual[actual_index]["norm"]

        # Perfect match.
        if expected_word == actual_word:

            line_index = expected[expected_index]["line"]

            matches_by_line[line_index].append(
                actual[actual_index]["data"]
            )

            expected_index += 1
            actual_index += 1

            continue

        # --------------------------------------------------------
        # LOOK AHEAD
        #
        # This lets us recover from words HuBERTFA omitted.
        #
        # expected:
        # spin's on me
        #
        # actual:
        #        on me
        # --------------------------------------------------------

        expected_skip = find_expected_ahead(
            expected,
            expected_index,
            actual_word
        )

        actual_skip = find_actual_ahead(
            actual,
            actual_index,
            expected_word
        )

        # HuBERTFA probably omitted one or more lyric words.
        if (
            expected_skip is not None
            and (
                actual_skip is None
                or expected_skip <= actual_skip
            )
        ):

            for _ in range(expected_skip):

                missing_expected.append(
                    expected[expected_index]
                )

                expected_index += 1

            continue

        # HuBERTFA contains something not represented in lyrics.
        if actual_skip is not None:

            for _ in range(actual_skip):

                extra_actual.append(
                    actual[actual_index]["data"]
                )

                actual_index += 1

            continue

        # --------------------------------------------------------
        # DIFFERENT SPELLING / SUBSTITUTION
        #
        # If neither sequence can quickly resynchronize,
        # associate these two words rather than shifting the
        # entire song.
        # --------------------------------------------------------

        line_index = expected[expected_index]["line"]

        matches_by_line[line_index].append(
            actual[actual_index]["data"]
        )

        substitutions.append({
            "expected": expected_word,
            "actual": actual_word,
            "line": line_index + 1
        })

        expected_index += 1
        actual_index += 1

    # Remaining expected words.
    while expected_index < len(expected):

        missing_expected.append(
            expected[expected_index]
        )

        expected_index += 1

    # Remaining HuBERTFA words.
    while actual_index < len(actual):

        extra_actual.append(
            actual[actual_index]["data"]
        )

        actual_index += 1

    # ------------------------------------------------------------
    # BUILD LINE TIMESTAMPS
    # ------------------------------------------------------------

    results = []

    for line_index, line_data in enumerate(lyric_lines):

        matched = matches_by_line[line_index]

        if not matched:
            raise RuntimeError(
                "Could not find any aligned words for lyric line "
                f"{line_index + 1}: {line_data['text']}"
            )

        results.append({
            "text": line_data["text"],
            "start": matched[0]["start"],
            "end": matched[-1]["end"]
        })

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(
            results,
            f,
            indent=2,
            ensure_ascii=False
        )

    # ------------------------------------------------------------
    # REPORT
    # ------------------------------------------------------------

    print()
    print(f"Song: {song['name']}")
    print(f"Lyric lines: {len(results)}")
    print(f"HuBERTFA words: {len(actual)}")
    print(f"Missing lyric words tolerated: {len(missing_expected)}")
    print(f"Extra aligned words tolerated: {len(extra_actual)}")
    print(f"Substitutions tolerated: {len(substitutions)}")
    print(f"Output: {output_path}")

    if missing_expected:

        print("\nWords HuBERTFA omitted:")

        for item in missing_expected[:20]:
            print(
                f"  line {item['line'] + 1}: "
                f"{item['word']}"
            )

    if substitutions:

        print("\nDifferent word/spelling matches:")

        for item in substitutions[:20]:
            print(
                f"  line {item['line']}: "
                f"{item['expected']} → {item['actual']}"
            )

    print("\nFirst 10 lines:")

    for item in results[:10]:
        print(
            f"{item['start']:7.3f} → "
            f"{item['end']:7.3f}   "
            f"{item['text']}"
        )


if __name__ == "__main__":
    main()
