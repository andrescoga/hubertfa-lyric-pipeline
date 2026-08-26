import json
import re

WORDS_JSON = "test_output/sample_words.json"
OUTPUT_JSON = "test_output/sample_lines.json"

LYRICS = [
    "Yeah",
    "One, two princes kneel before you",
    "That's what I said now",
    "Princes, princes who adore you",
    "Just go ahead now",
    "One has diamonds in his pockets",
    "And that's some bread now",
    "This one said he wants to buy you rockets",
    "Ain't in his head now",
    "Yeah",
]
def normalize(text):
    text = text.lower()
    text = re.sub(r"[^\w\s']", "", text)
    return text.split()

with open(WORDS_JSON, "r") as f:
    words = json.load(f)

results = []
word_index = 0

for line in LYRICS:
    line_words = normalize(line)

    matched = []
    for _ in line_words:
        if word_index >= len(words):
            break

        matched.append(words[word_index])
        word_index += 1

    if matched:
        results.append({
            "text": line,
            "start": matched[0]["start"],
            "end": matched[-1]["end"]
        })

with open(OUTPUT_JSON, "w") as f:
    json.dump(results, f, indent=2)

print(f"Saved {len(results)} lines to {OUTPUT_JSON}")
