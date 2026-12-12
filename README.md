# Long Beach memo search: a working example

**A working example, not deployed production software.** Built by ChiResearch Technologies, LLC as the evidence exhibit for City of Long Beach RFP TI-26-784 (Document Retrieval and Generation). Not affiliated with or endorsed by the City of Long Beach.

**Live page:** see the GitHub Pages link in this repository's About panel.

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
- 22 vendor-written questions is a small test. City staff questions, scored by staff, are the real test.

## Reproduce
```
python3 build/fetch_memos.py work          # downloads the 2026 memos, extracts per-page text
python3 build/build_corpus.py work docs/data/corpus.json
node eval/run_eval.js docs/data/corpus.json eval/gold.json
```
Requires Python 3, poppler-utils (`pdftotext`, `pdfinfo`), curl and Node 18+. Each memo's SHA-1 prefix is stored in `docs/data/corpus.json` so the snapshot (memo index as of December 12, 2026) can be checked.

## Source
City of Long Beach, Memos to the Mayor and Council: https://longbeach.gov/citymanager/memos-to-the-mayor-and-council/ (public records).
