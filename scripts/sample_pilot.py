"""Draw the 2015–2024 pilot from the Court's official XML exports or nested annual ZIP bundles.

Usage: python3 scripts/sample_pilot.py Archivio.zip ArchivioMassime.zip > pilot.json
Download the 2001–present files for both archives. Retain the source files and
their retrieval dates with the output. The JSON includes hashes of both inputs,
the eligible frame, the draw and unresolved metadata. Review unresolved records
against the Court before freezing the frame or drawing conclusions.
"""
import argparse
from collections import defaultdict
import hashlib
import io
import zipfile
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


def sources(path):
    if not zipfile.is_zipfile(path):
        with path.open("rb") as stream:
            yield stream
        return
    with zipfile.ZipFile(path) as outer:
        for year in YEARS:
            matches = [n for n in outer.namelist()
                       if "/" not in n and n.lower().endswith(f"_{year}.zip")]
            if len(matches) != 1:
                raise ValueError(f"Expected one annual ZIP for {year} in {path}")
            with zipfile.ZipFile(io.BytesIO(outer.read(matches[0]))) as inner:
                names = [n for n in inner.namelist() if n.lower().endswith(".xml")]
                if len(names) != 1:
                    raise ValueError(f"Ambiguous annual XML for {year}")
                with inner.open(names[0]) as stream:
                    yield stream


def records(path):
    for stream in sources(path):
        yield from read_records(stream, path)


def read_records(stream, path):
    for _, node in ET.iterparse(stream, events=("end",)):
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

    audit_path = Path(__file__).resolve().parents[1] / "data/pilot/metadata_review.json"
    reviews = {row["ecli"]: row for row in json.loads(audit_path.read_text())}
    applied = []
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
        if decision_type not in {"sentenza", "s"} or ecli in SEEDS:
            continue
        labels = proceedings.get(ecli, set())
        if ecli in reviews and sorted(labels) == reviews[ecli]["archive_labels"]:
            applied.append(ecli)
            if reviews[ecli]["include"]:
                frame[year].append(ecli)
            continue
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
            "years": result, "reviewed_eclis": sorted(applied), "requires_review": unresolved}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pronunce", type=Path)
    parser.add_argument("massime", type=Path)
    args = parser.parse_args()
    print(json.dumps(draw(args.pronunce, args.massime), ensure_ascii=False, indent=2))
