# Sources

`ship-it` is a new skill. It is not a copy of an upstream repository. Three MIT projects supplied the ideas.

How the agent works comes from the four guidelines in [multica-ai/andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills) (skill `karpathy-guidelines`, MIT). Those guidelines restate observations by Andrej Karpathy. The failures are hidden assumptions, oversized designs, unrelated edits, and tasks with no check.

How the agent writes comes from [AminBlg/SimpleEnglish](https://github.com/AminBlg/SimpleEnglish), skill `simple-english`, MIT, Copyright (c) 2026 AminBlg. That skill applies the spirit of ASD-STE100 Simplified Technical English to documents and to chat replies. The official ASD dictionary is not included. It is a free download at asd-ste100.org.

The interview and the domain files come from [mattpocock/skills](https://github.com/mattpocock/skills), MIT, Copyright (c) 2026 Matt Pocock. The source skills are `grill-me`, `grilling`, `grill-with-docs`, and `domain-modeling`, plus `GLOSSARY-FORMAT.md` and `ADR-FORMAT.md`. This folder does not include the other skills from that repository.

This skill has one interview command. The command is `/grill-me`.

The `.spec/` layout was written for this skill. `scripts/spec.py` is the only writer for `GRAPH.toon` and `ledger.jsonl`. `GRAPH.toon` uses the tabular form of TOON specification 4.4, MIT, at https://github.com/toon-format/spec. This folder does not copy that specification.

The upstream licenses require their copyright and permission notices to travel with substantial copies. This folder paraphrases the rules instead of vendoring those repositories. If you copy a substantial upstream part into this folder, keep that project's license with the copy.
