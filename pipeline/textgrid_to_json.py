import json
import textgrid

INPUT = "test_output/TextGrid/sample.TextGrid"
OUTPUT = "test_output/sample_words.json"

tg = textgrid.TextGrid.fromFile(INPUT)
words = tg.getFirst("words")

data = []

for interval in words:
    text = interval.mark.strip()

    if not text or text in {"SP", "AP", "EP"}:
        continue

    data.append({
        "text": text,
        "start": round(interval.minTime, 3),
        "end": round(interval.maxTime, 3)
    })

with open(OUTPUT, "w") as f:
    json.dump(data, f, indent=2)

print(f"Saved {len(data)} words to {OUTPUT}")
