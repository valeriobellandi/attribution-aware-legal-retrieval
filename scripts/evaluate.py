"""Score top-1 passage hits and jointly correct query pairs for the seed task."""
import json
import sys
from collections import defaultdict
from pathlib import Path


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def evaluate(queries, run):
    ids = {query["id"] for query in queries}
    if len(ids) != len(queries) or set(run) != ids or not ids:
        raise ValueError("Provide one ranking per unique query")
    pairs = defaultdict(list)
    for query in queries:
        ranking = run[query["id"]]
        if not isinstance(ranking, list) or not all(isinstance(item, str) for item in ranking):
            raise ValueError("Rankings must be lists of passage IDs")
        hit = bool(ranking) and ranking[0] in query["evidence"]
        pairs[query["pair"]].append(hit)
    if any(len(hits) != 2 for hits in pairs.values()):
        raise ValueError("Each contrast requires two queries")
    return {
        "queries": len(ids),
        "correct_top1": sum(sum(hits) for hits in pairs.values()),
        "pairs": len(pairs),
        "both_correct": sum(all(hits) for hits in pairs.values()),
    }


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python3 scripts/evaluate.py QUERIES.json RUN.json")
    print(json.dumps(evaluate(read(sys.argv[1]), read(sys.argv[2])), indent=2))
