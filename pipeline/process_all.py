import argparse
import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).parent.parent
CONFIG = ROOT / "pipeline" / "production_config.json"


def main():
    parser = argparse.ArgumentParser(
        description="Process all configured songs through the lyric pipeline."
    )

    parser.add_argument(
        "--force-align",
        action="store_true",
        help="Re-run HuBERTFA even when an alignment already exists."
    )

    args = parser.parse_args()

    with open(CONFIG, encoding="utf-8") as f:
        config = json.load(f)

    songs = config["songs"]

    print("=" * 70)
    print("SPIN DOCTORS — FULL ALBUM LYRIC PIPELINE")
    print("=" * 70)
    print(f"Songs configured: {len(songs)}")

    # ------------------------------------------------------------
    # CHECK ALL LYRICS EXIST FIRST
    # ------------------------------------------------------------

    missing = []

    for song in songs:
        folder = Path(config["output_root"]) / song["folder"]
        lyrics = folder / "lyrics.txt"

        if not lyrics.exists():
            missing.append((song["id"], song["name"], lyrics))

    if missing:
        print("\nERROR: Missing lyrics.txt files:\n")

        for song_id, name, path in missing:
            print(f"{song_id} — {name}")
            print(f"    {path}")

        raise SystemExit(
            "\nBatch cancelled. Add the missing lyrics files and run again."
        )

    print("\nAll lyrics.txt files found.")

    # ------------------------------------------------------------
    # PROCESS SONGS
    # ------------------------------------------------------------

    completed = []
    failed = []

    for index, song in enumerate(songs, start=1):

        song_id = song["id"]
        song_name = song["name"]

        print("\n")
        print("#" * 70)
        print(f"[{index}/{len(songs)}] {song_id} — {song_name}")
        print("#" * 70)

        command = [
            sys.executable,
            "pipeline/process_song.py",
            "--song",
            song_id
        ]

        if args.force_align:
            command.append("--force-align")

        try:
            subprocess.run(
                command,
                cwd=ROOT,
                check=True
            )

            completed.append(song)

        except subprocess.CalledProcessError as exc:

            failed.append({
                "song": song,
                "error": exc.returncode
            })

            print()
            print("!" * 70)
            print(f"FAILED: {song_id} — {song_name}")
            print("!" * 70)

            # Stop immediately rather than producing a half-trusted batch.
            break

    # ------------------------------------------------------------
    # SUMMARY
    # ------------------------------------------------------------

    print("\n")
    print("=" * 70)
    print("BATCH SUMMARY")
    print("=" * 70)

    print(f"\nCompleted: {len(completed)} / {len(songs)}")

    for song in completed:
        print(f"✓ {song['id']} — {song['name']}")

    if failed:

        print("\nFailed:")

        for item in failed:
            song = item["song"]
            print(f"✗ {song['id']} — {song['name']}")

        raise SystemExit(
            "\nBatch stopped because one song failed."
        )

    print("\nALL SONGS COMPLETE")

    print("\nAE-ready files:")

    for song in songs:
        path = (
            Path(config["output_root"])
            / song["folder"]
            / "ae_lines.json"
        )

        print(f"{song['id']} → {path}")


if __name__ == "__main__":
    main()
