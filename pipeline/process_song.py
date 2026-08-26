import argparse
import subprocess
from pathlib import Path


ROOT = Path(__file__).parent.parent


def run(command):
    print("\n" + "=" * 70)
    print("RUNNING:")
    print(" ".join(command))
    print("=" * 70)

    subprocess.run(
        command,
        cwd=ROOT,
        check=True
    )


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--song",
        required=True,
        help="Song ID, e.g. 01, 07, 10"
    )

    parser.add_argument(
        "--force-align",
        action="store_true",
        help="Force HuBERTFA alignment even if a TextGrid already exists"
    )

    args = parser.parse_args()

    song = args.song.zfill(2)

    # ------------------------------------------------------------
    # 1. PREPARE LYRICS
    # ------------------------------------------------------------

    run([
        "python",
        "pipeline/prepare_lyrics.py",
        "--song",
        song
    ])

    # ------------------------------------------------------------
    # 2. DETERMINE OUTPUT FOLDER
    # ------------------------------------------------------------

    import json

    config_path = ROOT / "pipeline" / "production_config.json"

    with open(config_path, encoding="utf-8") as f:
        config = json.load(f)

    song_config = next(
        (s for s in config["songs"] if s["id"] == song),
        None
    )

    if not song_config:
        raise SystemExit(f"Song {song} not found.")

    folder = (
        Path(config["output_root"])
        / song_config["folder"]
    )

    textgrid_path = (
        folder
        / "TextGrid"
        / "alignment.TextGrid"
    )

    # ------------------------------------------------------------
    # 3. ALIGN AUDIO
    # ------------------------------------------------------------

    if textgrid_path.exists() and not args.force_align:

        print("\nAlignment already exists:")
        print(textgrid_path)
        print("Skipping HuBERTFA.")

    else:

        run([
            "python",
            "pipeline/run_alignment.py",
            "--song",
            song
        ])

    # ------------------------------------------------------------
    # 4. TEXTGRID → WORDS
    # ------------------------------------------------------------

    run([
        "python",
        "pipeline/textgrid_to_json.py",
        "--song",
        song
    ])

    # ------------------------------------------------------------
    # 5. WORDS → LYRIC LINES
    # ------------------------------------------------------------

    run([
        "python",
        "pipeline/words_to_lines.py",
        "--song",
        song
    ])

    # ------------------------------------------------------------
    # 6. FORMAT FOR AFTER EFFECTS
    # ------------------------------------------------------------

    run([
        "python",
        "pipeline/format_lyrics.py",
        "--song",
        song
    ])

    # ------------------------------------------------------------
    # DONE
    # ------------------------------------------------------------

    print("\n" + "=" * 70)
    print(f"SONG {song} COMPLETE")
    print("=" * 70)

    print("\nAE-ready file:")
    print(folder / "ae_lines.json")


if __name__ == "__main__":
    main()
