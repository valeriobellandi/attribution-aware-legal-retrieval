# Frozen sampling frame and first lexical run

The inputs are the Court's annual XML exports inside two ZIP bundles. The frame includes only incidental-review judgments. Five mixed proceedings were excluded. Four missing classifications were checked on official decision pages; only 4/2020 was eligible. The two development cases (30/2019 and 143/2023) were excluded before ranking. There were 1,111 eligible judgments after exclusions and 50 draws, five per year. The broader annual archives contained 2,645 records, 1,892 of them judgments.

- [Manifest](manifest.json) records archive hashes, the ordered frame and selected ECLIs for each year.
- [Sample](sample.csv) lists 50 official links and the ten type checks, one per year.
- [Metadata review](metadata_review.json) records all nine resolutions and official sources.
- [Questions](queries.json) contains 15 pairs formulated after inspecting a purposive set of issues within the sample. Treat this as a case-informed diagnostic query set. The query-construction process enriches for contrasts, which limits prevalence estimates.
- [Annotation instructions](../../protocol/annotazione.md) define the evidence coordinates. Keep retrieval output away from annotators.
- [BM25 output](bm25_top5.csv) records the first five distinct decisions per query and each best scoring window. The same judgment ranked first on both sides of 13 pairs, with the same window in four. Relevance and attribution accuracy await adjudication.

## Reproduce from the repository root

Use Python 3.9 or later and the exact ZIP bundles listed in the manifest.

```sh
python3 scripts/sample_pilot.py Archivio.zip ArchivioMassime.zip > reproduced.json
diff data/pilot/manifest.json reproduced.json
python3 scripts/prepare_annotation.py Archivio.zip annotation-pack
python3 scripts/run_bm25.py annotation-pack/sections bm25.csv
```

The annotation generator creates 150 canonical text files, a checksum index, and two differently shuffled blank sheets covering all 1,500 query–decision combinations for each annotator. Character offsets refer to decoded Unicode in a single canonical section. Include the annotation instructions and source attribution when sharing the pack. The full XML text and the headnotes are not model inputs. BM25 uses only facts, reasoning and operative text. Ranking settings are fixed at k1=1.2 and b=0.75. The decision score is the maximum across its windows. A year-balanced draw needs annual frame weights for frame-level estimates.
