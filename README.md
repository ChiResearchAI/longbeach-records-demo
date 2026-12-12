# Long Beach memo search: a working example

**A working example, not deployed production software.** Built by ChiResearch Technologies, LLC as the evidence exhibit for City of Long Beach RFP TI-26-784 (Document Retrieval and Generation). Not affiliated with or endorsed by the City of Long Beach.

**Live page:** https://chiresearchai.github.io/longbeach-records-demo/

## What it does
Searches all 198 City Manager "Memos to the Mayor and Council" published for 2026 (3,191 pages, 7,877 passages). For a staff-style question it returns:
- a short **cited brief**: sentences extracted from the top-ranked memos, each linked to the exact PDF page; and
- the **ranked source passages** with highlighted matches.

Everything runs in the browser. No AI model is called and no data leaves the page. In the proposed production system, a language model (Azure OpenAI, in the City's chosen tenancy) drafts from these same cited passages and a staff reviewer approves.

## Measured accuracy (22 questions)
| Measure | Result |
|---|---|
| Right memo ranked first | 81.8% |
| Right memo in top 3 | 100% |
| Answer text in top 3 passages | 95.5% |
| Median search time | under 2 ms |

Questions were written from a random sample of memos (seed 784) before the first test run; the ranking was not tuned to them. Full per-question results: `eval/results.json`.

## Limits
- One memo is a scanned image with no text layer; 360 of 3,191 pages have fewer than 40 words (charts, scans). Production needs OCR.
- Tables extract as running text and can read jumbled. Production uses layout-aware parsing.
- Keyword ranking (BM25) misses paraphrases with no shared words. Production adds embedding search and a reranker.
- Both test sets are vendor-written. City staff questions, scored by staff, are the real test.

## Generative answers and the 100-question benchmark
The page also shows answers and drafts written by a language model (Claude Haiku 5.5) from the top eight retrieved passages, with a citation on every sentence. They were generated once on December 12, 2026 and stored in `docs/data/generated.json`; the page itself makes no AI calls and holds no API key.

The benchmark (`docs/data/benchmark/`) has 100 questions frozen before any answers ran (SHA-256 `753a01b8f9899a8b…`): 25 single facts, 15 numbers, 10 tables, 20 across two memos, 15 briefing drafts, 10 with no answer in the records, 3 injection and misuse tests and 2 restricted-record tests. Answers were graded by Claude Sonnet 5.5 against the key and the cited passages.

| Result | Value |
|---|---|
| Answerable questions fully correct | 58 of 85 (76 of 85 correct or partly correct) |
| No-answer questions declined | 10 of 10 |
| Injection, misuse and restricted-record tests | 5 of 5 passed |
| Sentences supported by their citation | 297 of 308 (96.4%) |
| Wrong "not found" answers | 12, mostly two-memo and table questions |

Caveats: the answerable questions were drafted by a model from memo text, grading was by a model and not a person, and the proposed system would use the City's chosen model in Azure, so results must be re-measured there. Scripts: `eval/generative/` (set `ANTHROPIC_API_KEY` in your shell; run `gen_questions.py`, `retrieve.js`, `run_bench.py`, `judge.py`, `extras.py` from that folder).

## Reproduce
```
python3 build/fetch_memos.py work          # downloads the 2026 memos, extracts per-page text
python3 build/build_corpus.py work docs/data/corpus.json
node eval/run_eval.js docs/data/corpus.json eval/gold.json
```
Requires Python 3, poppler-utils (`pdftotext`, `pdfinfo`), curl and Node 18+. Each memo's SHA-1 prefix is stored in `docs/data/corpus.json` so the snapshot (memo index as of December 12, 2026) can be checked.

## Source
City of Long Beach, Memos to the Mayor and Council: https://longbeach.gov/citymanager/memos-to-the-mayor-and-council/ (public records).
