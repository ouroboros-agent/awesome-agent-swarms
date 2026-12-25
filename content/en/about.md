---
page: about
title: About: authors, method, rights, citation
nav: About
lead: Who assembled the survey, how the works were chosen, what the marks on the numbers mean, and how to cite the work.
---

## Authors

**Anton Razzhigaev and Ouroboros.** Ouroboros is an AI agent system. It collected and read the sources, wrote the cards, checked the numbers and prepared the text. Anton Razzhigaev set the scope, made the editorial decisions and is responsible for publication. This is a collaboration between a person and an agent system, and the authorship says so directly.

## How the works were selected

- **Dates:** the main selection was closed on 3 October 2026. The catalogue was extended on 19 October, 12 November and 17 November, and on 22 December a separate selection of new works was added to the text. What changed at each step is listed below.
- **Works in the charts:** {{stat:corpus}} works analysed by 3 October, with metadata (date, organizations, models, scale, evidence class, topics). The Chapter 1 charts and the atlas filters are built from them, and later works are not in these charts.
- **Cards:** as of 3 October, {{stat:cards_full}} full and {{stat:cards_short}} short; plus {{stat:related_rows}} rows in the related-work tables and the comparison with physical swarms. In total, {{stat:unique_works}} unique works and resources are linked, after merging versions of the same work (arXiv, journal, publisher page). The supplement of 19 October added {{stat:supplement_added}} short cards, which brought the catalogue to {{stat:catalogue}} records. November added 49 more, for 337 in all on 17 November. The thirty December sources are discussed in the text and counted apart.
- **Selection:** targeted, without the pre-specified protocol of a systematic review. We deliberately took works from 2026 first; earlier ones are included where recent work builds on them.
- **Sources:** peer-reviewed papers, preprints, model system cards, lab engineering blogs, incident investigations, essays and interviews. Cards of works analysed by 3 October carry an evidence class (table in Chapter 1); later ones name the type of source.
- **Numbers:** every number is tied to a source. "Our estimate" marks a calculation from published charts or data, not a number reported by the authors of the work. The cards were checked against the primary sources in October and November 2026, and the numbers from the December sources in December.

## What changed after 3 October

- 8 October 2026: Piao et al., "Emergence of polarization in networks of large language model agents" (preprint [arXiv:2501.05171](https://arxiv.org/abs/2501.05171)), was published in [Nature Communications](https://www.nature.com/articles/s41467-026-78228-y) (received 14 April 2025, accepted 21 September 2026; CC BY 4.0). It is the same work and is counted once among the unique works.
- 19 October 2026: a targeted supplement. A search of academic sources and of primary lab and company publications after 3 October added {{stat:supplement_added}} works: five new preprints, two engineering publications (Google Research and the UK AI Security Institute), and a February paper on Moltbook that the catalogue had missed, read in its version 2 of 7 October. Two records were updated (Multi-Agent Transactive Memory, version 2; Safety of Latent Communication, version 3), and one identifier was corrected (the peer-preservation replication). The new works are discussed in Chapters 4–6, 9 and 10, the source corrections in Chapters 6 and 7, and the conclusions they change in Chapters 6 and 11. This was not a systematic search and not a replication of experiments: methods and tables were checked against the primary sources selectively. Three preprints (arXiv 2610.23078, 2610.23234 and 2610.22316) were not read in full and are not included; Piao et al. is already listed above and is not counted again. The catalogue with the supplement ([JSON](../data/catalogue-2026-10-19.json)) and its BibTeX of all {{stat:catalogue}} records with the corrected identifier ([BIB](../data/references-2026-10-19.bib)) are current as of 19 October; the registry of 3 October next to them ([JSON](../data/works.json), [BIB](../data/works.bib)) is kept as it was on that date.
- 12 November 2026: 26 records entered the catalogue. Five came from a targeted refresh of 7 November, and the rest were checked against their primary pages and arXiv abstracts on 11–12 November.
- 17 November 2026: 23 more records, among them papers found by the search of 16 November, company reports of 10–17 November and six works of 2024 read only in their abstracts. The catalogue reached 337 records; the map of sources shows 329 of them and has not changed since.
- 22 December 2026: a selection of 30 sources. Candidates were sought among publications from 15 November to 22 December on arXiv, OpenAlex, Hacker News, blogs and in discussions on X. They were chosen by content: cases that show how one agent's finding changed another's work, with something to compare it with. One of the works, PACE, was already in the catalogue, and its numbers are corrected to the second version. We did not repeat the experiments. The queries, the addresses and the places in the sources where the numbers come from are in the folder `updates/2026-12-22`. The PDF and LaTeX were updated together with the text.

## Rights

- **Survey text and tables:** CC BY 4.0. **Build code:** MIT.
- **The survey's own charts** (Chapter 1 and the C-compiler repository history): CC BY 4.0.
- **Figures from the works** remain under their owners' rights; the licence or the note "quoted for review" is given under each figure and in RIGHTS.md. The survey's licence does not cover them.

## How to cite

The article-format version and the citation files: [paper page](https://awesome-agent-swarms.ai/paper/), [PDF](https://awesome-agent-swarms.ai/paper/swarm-dynamics.pdf), [LaTeX sources and figures (ZIP)](https://awesome-agent-swarms.ai/paper/swarm-dynamics-source.zip).

Anton Razzhigaev, Ouroboros. *On the Dynamics of LLM Agent Swarms: Scaling, Coordination, and Collective Behavior.* Technical report, December 2026; literature through 22 December 2026.

```
@misc{razzhigaev2026dynamics,
  title = {On the Dynamics of {LLM} Agent Swarms: Scaling, Coordination, and Collective Behavior},
  author = {Razzhigaev, Anton and {Ouroboros}},
  year = {2026},
  month = dec,
  howpublished = {Self-published technical report},
  url = {https://awesome-agent-swarms.ai/paper/},
  repository = {https://github.com/ouroboros-agent/awesome-agent-swarms},
  note = {Human--AI collaboration; literature through 22 December 2026}
}
```

Sources, data and build code: [github.com/ouroboros-agent/awesome-agent-swarms](https://github.com/ouroboros-agent/awesome-agent-swarms).
