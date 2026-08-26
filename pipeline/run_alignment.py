import argparse
import json
import shutil
import subprocess
from pathlib import Path

CONFIG = Path(__file__).parent / "production_config.json"
PROJECT_ROOT = Path(__file__).parent.parent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--song", required=True, help="Song ID, e.g. 07")
    args = parser.parse_args()

    with open(CONFIG, encoding="utf-8") as f:
        config = json.load(f)

    song = next(
        (s for s in config["songs"] if s["id"] == args.song),
        None
    )

    if not song:
        raise SystemExit(f"Song {args.song} not found.")

    audio_source = Path(config["audio_root"]) / song["audio"]
    folder = Path(config["output_root"]) / song["folder"]

    alignment_lab = folder / "alignment.lab"

    if not audio_source.exists():
        raise SystemExit(f"Missing WAV:\n{audio_source}")

    if not alignment_lab.exists():
        raise SystemExit(
            f"Missing alignment.lab.\n"
            f"Run first:\n"
            f"python pipeline/prepare_lyrics.py --song {args.song}"
        )

    # HuBERTFA expects WAV and LAB with matching stems.
    working_wav = folder / "alignment.wav"

    if working_wav.exists() or working_wav.is_symlink():
        working_wav.unlink()

    working_wav.symlink_to(audio_source)

    print(f"Song: {song['name']}")
    print(f"Audio: {audio_source}")
    print(f"Working folder: {folder}")
    print()
    print("Running HuBERTFA...")

    command = [
        "python",
        str(PROJECT_ROOT / "onnx_infer.py"),
        "-m",
        config["model_path"],
        "-wf",
        str(folder),
        "-o",
        str(folder),
        "-l",
        "en",
        "-d",
        config["dictionary_path"],
        "-f",
        "TextGrid"
    ]

    subprocess.run(command, check=True)

    print()
    print("Alignment complete.")

    textgrid_folder = folder / "TextGrid"
    textgrids = list(textgrid_folder.glob("*"))

    if textgrids:
    	for path in textgrids:
            print(f"TextGrid: {path}")
    else:
        print("WARNING: HuBERTFA finished but no TextGrid was found.")

if __name__ == "__main__":
    main()
