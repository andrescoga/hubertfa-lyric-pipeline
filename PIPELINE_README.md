# HuBERTFA Lyric Pipeline

A local lyric-alignment pipeline built on HuBERTFA for generating word- and line-level timing data and importing synchronized lyric layers into After Effects.

## Pipeline

`Audio + Official Lyrics → HuBERTFA → TextGrid → Word JSON → Line JSON → After Effects`

## 1. Create the Environment

```bash
conda create -n HFA python=3.10 -y
conda activate HFA
```

On macOS, if Conda has certificate issues:

```bash
conda config --set ssl_verify truststore
```

## 2. Install Dependencies

```bash
python -m pip install -r requirements_mac.txt
```

The macOS requirements use regular `onnxruntime` instead of the NVIDIA-specific `onnxruntime-gpu`.

## 3. Download the HuBERTFA ONNX Model

Download the official HuBERTFA v0.0.7 ONNX release and place its contents here:

```text
models/
└── official-onnx/
    ├── model.onnx
    ├── config.json
    ├── vocab.json
    ├── ds_cmudict-07b.txt
    ├── japanese_dict_full.txt
    └── ds-zh-pinyin-lite.txt
```

The model files are intentionally excluded from Git.

## 4. Prepare Input

Each song requires:

```text
test_input/
├── sample.wav
└── sample.lab
```

The `.lab` file should contain the exact lyrics sung in the audio as one normalized line.

Example:

```text
yeah one two princes kneel before you that's what i said now
```

Keep contractions such as `that's` and `ain't` intact because they correspond to dictionary entries.

## 5. Run HuBERTFA

```bash
python onnx_infer.py \
  -m models/official-onnx/model.onnx \
  -wf test_input \
  -o test_output \
  -l en \
  -d models/official-onnx/ds_cmudict-07b.txt \
  -f TextGrid
```

This generates word- and phoneme-level alignment as a Praat TextGrid.

## 6. Convert TextGrid to Word JSON

```bash
python pipeline/textgrid_to_json.py
```

Output:

```text
test_output/sample_words.json
```

Non-lexical markers such as `SP`, `AP`, and `EP` are removed.

## 7. Convert Words to Lyric Lines

Define the original lyric line structure inside:

```text
pipeline/words_to_lines.py
```

Then run:

```bash
python pipeline/words_to_lines.py
```

Output:

```text
test_output/sample_lines.json
```

Example:

```json
{
  "text": "One, two princes kneel before you",
  "start": 1.049,
  "end": 4.118
}
```

## 8. Import into After Effects

Open the destination composition and run:

```text
pipeline/lyric_importer.jsx
```

from:

`File → Scripts → Run Script File…`

Select `sample_lines.json`.

The script creates one centered text layer per lyric line and sets each layer's in/out points according to the alignment.

## Current MVP

**v0.1-mvp**

Working functionality:

* English singing alignment
* Word-level timestamps
* Line-level timestamps
* JSON export
* After Effects synchronized text-layer creation

Large models, source audio, test inputs, and generated outputs are intentionally excluded from Git.

