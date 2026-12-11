# Who Said What in a Judgment? Attribution-Aware Retrieval over Italian Constitutional Court Decisions

## Working abstract

A decision can report an objection, discuss it and reject it within a few paragraphs. A retrieval engine can therefore return a topically relevant decision with a passage that supports the opposite procedural interpretation. We propose a paired-query evaluation in Italian constitutional case law that varies the attributed actor or procedural act while holding the issue fixed. The proposed study measures decision relevance and the sufficiency of the supporting passages separately. It compares a graph representation against a text model supplied with the same extracted relations. This draft describes a study design. Expert annotations and empirical results are pending.

## Motivation and scope

In judgment 30/2019, paragraph 4.2 reports an objection raised by INPS and then gives the Court's assessment. A document-level hit can be correct even when the quoted support refers to the other actor. In judgment 143/2023 this distinction spans paragraphs 4 and 5. We target attribution to a proposition within one decision, allowing multiple actors and multiple evidentiary passages per issue. Constitutional review supplies the initial corpus. Ordinary civil trial decisions would constitute an external replication.

## Research questions

1. When do lexical and dense rankers retrieve a relevant decision but supply evidence for the wrong actor or outcome?
2. Does explicit attribution improve evidence selection over a cross-encoder with the same candidate passages?
3. Does graph topology add information beyond the identical predicted relations serialized as text? Does it help especially when attribution and ruling span paragraphs?

## Proposed method

Segment decisions by section and numbered paragraph. Predict tuples (actor, procedural act, issue, polarity, supporting passage). Link adjudication to the specific objection, retaining passage provenance on each edge. Retrieve candidates before reranking. Produce a decision ID and an ordered set of evidence IDs. Benchmark full-text, relation-as-text and graph rerankers on the common pool, measuring retrieval recall before interpreting reranking performance.

## Positioning

Bellandi et al. developed entity-based analytics and concept-based exploration in the IDJ platform. The present task targets errors of attribution even when entity and topic match. JuriFindIT retrieves statutory articles using legislative structure; EUR-LexRD supports section-aware case similarity. The proposed evaluation concerns the relation between actor, proposition and supporting passage. Neither the existence of a new benchmark nor improvements over the baselines are established yet.

- [Bellandi et al., IDJ](https://doi.org/10.1007/s42979-025-03694-y)
- [Bellandi et al., graph embeddings for investigations](https://doi.org/10.1007/s11280-021-01001-2)
- [JuriFindIT](https://aclanthology.org/2026.findings-eacl.221/)
- [EUR-LexRD](https://doi.org/10.48804/TK4IER)

## Planned results and limitations

Report a comparison by model and error type, paired-query accuracy and an audit of cross-paragraph cases. Distinguish prevalence in the sampled population from performance on deliberately difficult negatives. Section headings and editorial summaries can reveal the target. A single court and a small pilot limit generalization. See the protocol for annotation independence, split units and leakage controls.
