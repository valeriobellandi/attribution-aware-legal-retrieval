"""Draw the 2015–2024 pilot from the Court's two official uncompressed XML exports.

Usage: python3 scripts/sample_pilot.py pronunce.xml massime.xml > pilot.json
Download the 2001–present files for both archives. Retain the source files and
their retrieval dates with the output. The JSON includes hashes of both inputs,
the eligible frame, the draw and unresolved metadata. Review unresolved records
against the Court before freezing the frame or drawing conclusions.
"""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET


YEARS = range(2015, 2025)
SEEDS = {"ECLI:IT:COST:2019:30", "ECLI:IT:COST:2023:143"}
INCIDENTAL = "giudizio di legittimità costituzionale in via incidentale"


def digest(path):
    checksum = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            checksum.update(chunk)
    return checksum.hexdigest()


def field(node, name):
    return " ".join((node.findtext(name) or "").split()).casefold()


def records(path):
    for _, node in ET.iterparse(path, events=("end",)):
        if node.tag != "pronuncia":
            continue
        header = node.find("pronuncia_testata")
        if header is None:
            raise ValueError(f"Missing pronuncia_testata in {path}")
        year = int(field(header, "anno_pronuncia"))
        number = int(field(header, "numero_pronuncia"))
        if year in YEARS:
            yield year, f"ECLI:IT:COST:{year}:{number}", header, node
        node.clear()


def draw(judgments, headnotes):
    proceedings = defaultdict(set)
    for _, ecli, header, node in records(headnotes):
        if node.find("massime") is None:
            raise ValueError("Expected the massime archive as second argument")
        proceedings[ecli].add(field(header, "tipologia_giudizio"))

    frame = defaultdict(list)
    unresolved = {}
    seen = set()
    for year, ecli, header, node in records(judgments):
        if node.find("pronuncia_testo") is None:
            raise ValueError("Expected the pronunce archive as first argument")
        if ecli in seen:
            raise ValueError(f"Duplicate judgment identifier: {ecli}")
        seen.add(ecli)
        decision_type = field(header, "tipologia_pronuncia")
        if not decision_type:
            unresolved[ecli] = "missing decision type"
            continue
        if decision_type != "sentenza" or ecli in SEEDS:
            continue
        labels = proceedings.get(ecli, set())
        if len(labels) != 1 or "" in labels:
            unresolved[ecli] = sorted(labels)
            continue
        label = next(iter(labels))
        if label == INCIDENTAL:
            frame[year].append(ecli)
        elif "incident" in label:
            unresolved[ecli] = label

    result = {}
    for year in YEARS:
        if len(frame[year]) < 5:
            raise ValueError(f"Only {len(frame[year])} eligible judgments for {year}")
        ordered = sorted(frame[year], key=lambda ecli: hashlib.sha256(
            ("pilot-v1:" + ecli).encode("ascii")).hexdigest())
        result[year] = {"eligible": len(ordered), "frame": ordered, "draw": ordered[:5]}
    return {"seed": "pilot-v1:", "excluded_development_cases": sorted(SEEDS),
            "inputs": {name: {"name": path.name, "sha256": digest(path)}
                       for name, path in (("pronunce", judgments), ("massime", headnotes))},
            "years": result, "requires_review": unresolved}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pronunce", type=Path)
    parser.add_argument("massime", type=Path)
    args = parser.parse_args()
    print(json.dumps(draw(args.pronunce, args.massime), ensure_ascii=False, indent=2))
