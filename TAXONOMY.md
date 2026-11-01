# Taxonomy and scope

## Inclusion test

A **core** paper must update trainable parameters / fast weights from test-time input, either as a recurrent sequence-processing memory or as prediction-time model adaptation. Accepted evidence: algorithm description and a paper link explaining the actual update mechanism. A title containing TTT alone is not sufficient.

A **foundation** paper establishes original test-time self-supervised adaptation principles or methods, even when not designed as an LLM sequence model.

A **related** paper has mechanistically nearby learned memory that helps explain TTT research but may not satisfy the same memory/update protocol. Never mix this track with core claims.

## Exclusion test

- Chain-of-thought reasoning / inference scaling without test-time parameter updates
- Pure retrieval-augmented generation or standard KV cache
- Ordinary model fine-tuning only during offline training
- Non-learning recurrent states such as ordinary vanilla RNN hidden vectors
- Generic test-time adaptation surveys and off-topic domain adaptation papers (unless foundational)

## Nonexclusive design axes

The `category` field is an editorial **primary** research question; tags capture overlapping mechanisms. Main axes researchers should compare: **state** (linear vs nonlinear; layer-local vs cross-layer/shared); **write objective** (KV reconstruction, next-token prediction, surprise/other); **timing** (tokenwise, mini-chunk, large chunk, examplewise); **gradient semantics** (serial vs fixed-base vs iterative-refinement); **training setup** (from scratch, meta-trained, continued training, in-place pretrained); and **task** (LM, video, vision, world models, agent/personalization).

## Terminology note

The acronym **TTT** overlaps with *test-time training*, *test-time adaptation* and sometimes *test-time compute/scaling*. This repository does **not** treat these as synonyms. The `track` and category fields document the distinction.
