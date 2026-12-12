"""Rank pilot decisions by their best BM25 passage. No expert labels required."""
import argparse
from collections import Counter
import csv
import json
import math
import re
from pathlib import Path

from prepare_annotation import PILOT


def tokens(text):
    return re.findall(r"[^\W_]+", text.casefold(), flags=re.UNICODE)


def passages(directory):
    for path in sorted(directory.glob("*.txt")):
        decision, section = path.stem.rsplit("_", 1)
        text = path.read_text(encoding="utf-8")
        words = list(re.finditer(r"\S+", text))
        for index in range(0, len(words), 75):
            start = words[index].start()
            stop = words[min(index + 100, len(words)) - 1].end()
            terms = Counter(tokens(text[start:stop]))
            if terms:
                yield (decision.replace("-", ":"), section, start, stop), terms
            if index + 100 >= len(words):
                break


def rank(query, index, weights, average):
    terms = sorted(set(tokens(query)))
    scores = []
    for location, frequencies, size in index:
        length_factor = 1.2 * (0.25 + 0.75 * size / average)
        score = sum(weights[t] * (frequencies[t] * 2.2) / (frequencies[t] + length_factor)
                    for t in terms if t in frequencies)
        scores.append((score, location))
    scores.sort(key=lambda hit: (-hit[0], hit[1]))
    seen = set()
    for score, location in scores:
        if location[0] not in seen and score > 0:
            seen.add(location[0])
            yield (*location, round(score, 6))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sections", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    index = [(loc, terms, sum(terms.values())) for loc, terms in passages(args.sections)]
    if not index:
        parser.error("No text passages in input directory")
    df = Counter(term for _, freq, _ in index for term in freq)
    weights = {t: math.log1p((len(index) - n + 0.5) / (n + 0.5)) for t, n in df.items()}
    average = sum(size for _, _, size in index) / len(index)
    queries = json.loads((PILOT / "queries.json").read_text())
    with args.output.open("w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out)
        writer.writerow(["query_id","rank","ecli","section","start","end","bm25"])
        for q in queries:
            for i, hit in enumerate(rank(q["text_it"], index, weights, average), 1):
                writer.writerow([q["query_id"], i, *hit])
                if i == 5:
                    break
    print(f"{len(index)} passages, {len(queries)} queries")


if __name__ == "__main__":
    main()
