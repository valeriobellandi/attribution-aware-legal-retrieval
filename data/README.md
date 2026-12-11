# Corpus and provenance

Primary source: Italian Constitutional Court, [Archivio delle pronunce](https://dati.cortecostituzionale.it/Scarica_i_dati/Scarica_i_dati). The publisher describes approximately 18,000 full decisions dating from 1956, with JSON, XML and CSV downloads. The portal identifies the data licence as CC BY-SA 3.0. Attribute the Court, identify modifications and preserve the applicable source terms when redistributing extracts.

Use the full decisions, excluding headnotes, case summaries and website navigation from model inputs. The seed contains original analyst paraphrases of genuine passages and direct official links. The paraphrases and the two purposively selected cases illustrate the task and must be excluded from a held-out test. They are not court text or expert gold labels.

## Building the pilot snapshot

1. Download the 2001–present JSON under Archivio delle Pronunce from the official page. Save the original export locally. Record the resolved download URL, UTC retrieval date, byte size and SHA-256 of the file (e.g. `sha256sum export.json`).
2. Restrict to judgments from 2015–2024. Save the eligible ECLIs, number of records, exclusions and duplicate IDs. Record issue and source paragraph identifiers alongside hashes of normalized texts. Preserve section boundaries and the original character offsets.
3. Follow the sampling protocol before labeling. Commit the selected ECLI manifest and hashes. The source updates over time. Archive the exact licensed snapshot or deposit it with a persistent identifier before publishing results.
4. Ordinary civil courts are a separate target population. Findings on constitutional review require replication before extrapolation to trial courts.
