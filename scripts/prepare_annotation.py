"""Write an offline annotation pack from the frozen draw. Python 3.9+."""
import argparse
import csv
import hashlib
import html
import json
import random
from pathlib import Path

from sample_pilot import digest, records

PILOT = Path(__file__).resolve().parents[1] / "data/pilot"


def canonical(text):
    return html.unescape(text or "").replace("\r\n", "\n").replace("\r", "\n").strip()


def documents(source, selected):
    for _, ecli, header, node in records(source):
        if ecli not in selected:
            continue
        if header.findtext("ecli") != ecli:
            raise ValueError(f"Unexpected identifier for {ecli}")
        body = node.find("pronuncia_testo")
        sections = {}
        # In this XML the section labels are children and the prose is their tail.
        for key in ["fatto", "diritto"]:
            label = body.find(f"testo/{key}")
            sections[key] = canonical(label.tail) if label is not None else ""
        sections["dispositivo"] = canonical("".join(body.find("dispositivo").itertext()))
        if not all(sections.values()):
            raise ValueError(f"Missing section in {ecli}")
        yield ecli, sections


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pronunce", type=Path)
    parser.add_argument("output", type=Path, help="a new directory")
    args = parser.parse_args()
    manifest = json.loads((PILOT / "manifest.json").read_text())
    if digest(args.pronunce) != manifest["inputs"]["pronunce"]["sha256"]:
        raise ValueError("The archive differs from the frozen source")
    selected = {e for year in manifest["years"].values() for e in year["draw"]}
    corpus = dict(documents(args.pronunce, selected))
    if set(corpus) != selected:
        raise ValueError("Incomplete corpus")
    queries = json.loads((PILOT / "queries.json").read_text())
    args.output.mkdir(parents=True, exist_ok=False)
    directory = args.output / "sections"
    directory.mkdir()
    with (args.output / "text_checksums.csv").open("w", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(["ecli", "section", "file", "sha256", "characters"])
        for ecli, sections in sorted(corpus.items()):
            for name, text in sections.items():
                filename = f"{ecli.replace(':','-')}_{name}.txt"
                raw = text.encode("utf-8")
                (directory / filename).write_bytes(raw)
                writer.writerow([ecli, name, filename, hashlib.sha256(raw).hexdigest(), len(text)])
    for annotator in ("A", "B"):
        tasks = [(q["query_id"], q["text_it"], e) for q in queries for e in sorted(corpus)]
        random.Random(f"pilot-v1:{annotator}").shuffle(tasks)
        with (args.output / f"annotator_{annotator}.csv").open("w", encoding="utf-8", newline="") as out:
            writer = csv.writer(out)
            writer.writerow(["query_id","query_it","ecli","relevance","issue","actor","act",
                             "polarity","evidence_sets_json","note"])
            for row in tasks:
                writer.writerow([*row, *([""] * 7)])


if __name__ == "__main__":
    main()
