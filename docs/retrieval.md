# Retrieval and evaluation

## Search modes

| Mode | Current behavior |
| --- | --- |
| Lexical | Case-insensitive AND matching across content, tags, context, and interpretations |
| Semantic | Local BGE embeddings ranked by similarity |
| Hybrid | 0.8 × semantic score + 0.2 × lexical term coverage |

ACL, tag, context, lifecycle, archive, and conflict filters constrain candidates. Semantic/hybrid results use a 0.35 cutoff. Embedding cache keys follow content fingerprints and are bounded to 5,000 entries; the English model is `BAAI/bge-small-en-v1.5`. First use downloads and loads the model. Model failures are explicit.

The implementation currently holds a storage transaction while scoring candidates. Large workloads can therefore block unrelated work; database and search execution improvements belong in [MEM-105](generated/backlog.md#mem-105) and [MEM-115](generated/backlog.md#mem-115).

## Evaluate with independent labels

```sh
uv run memora evaluate
uv run memora evaluate --fixture src/memora/fixtures/semantic.json --mode hybrid
```

The baseline fixture has eight events and eight queries; the semantic fixture has four paraphrase queries. Both previously measured 100% recall/precision, 0% contamination, and a 25% conflict rate locally. These small fixtures do not establish general production quality.

| Metric | Meaning |
| --- | --- |
| Recall | Relevant retrieved pairs / labeled relevant pairs |
| Precision | Relevant retrieved pairs / all returned pairs |
| Privacy leakage | Returns outside independently labeled user allowlists / all returns |
| Freshness | Mean age since event occurrence for returned observations |
| Conflict rate | Events with multiple perspectives / fixture events, including resolved conflicts |
| Latency | Mean and p95 query duration, including model initialization when cold |

A separate negative control injects one private result among two returns and must detect 50% contamination. It is not included in the normal leakage result.

Dashboard runs use isolated fixture storage, then persist reports in the live audit history. Only the caller sees their reports. Live `/memory/stats` is an internal audit consistency check; recall is null without labels. Benchmark runs in one server instance are serialized by a process-local lock.
