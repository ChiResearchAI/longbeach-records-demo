// Reproducible retrieval evaluation. Usage: node eval/run_eval.js docs/data/corpus.json eval/gold.json
const fs = require('fs'), path = require('path');
const S = require(path.resolve(__dirname, '../docs/search.js'));
const corpus = JSON.parse(fs.readFileSync(process.argv[2]));
const gold = JSON.parse(fs.readFileSync(process.argv[3]));
const t0 = Date.now(); const ix = S.buildIndex(corpus); const buildMs = Date.now() - t0;
let h1 = 0, h3 = 0, h5 = 0, ans3 = 0, rows = [], times = [];
for (const g of gold) {
  const target = corpus.memos.findIndex(m => m.title.includes(g.memo));
  if (target < 0) throw new Error('gold memo not found: ' + g.memo);
  const t = process.hrtime.bigint();
  const memos = S.searchMemos(ix, g.q, 5);
  const passages = S.search(ix, g.q, 3);
  times.push(Number(process.hrtime.bigint() - t) / 1e6);
  const rank = memos.findIndex(h => h.memo === target) + 1;
  const ansHit = passages.some(p => corpus.chunks[p.chunk].t.includes(g.answer));
  if (rank === 1) h1++; if (rank && rank <= 3) h3++; if (rank && rank <= 5) h5++; if (ansHit) ans3++;
  rows.push({ q: g.q, expected: corpus.memos[target].title, rank: rank || null, top1: corpus.memos[memos[0].memo].title, answer_in_top3_passages: ansHit });
}
const n = gold.length, pct = x => Math.round(1000 * x / n) / 10;
const res = { corpus: { memos: corpus.memos.length, passages: corpus.chunks.length }, questions: n,
  memo_hit_at_1: pct(h1), memo_hit_at_3: pct(h3), memo_hit_at_5: pct(h5), answer_passage_in_top3: pct(ans3),
  index_build_ms: buildMs, median_query_ms: times.sort((a, b) => a - b)[Math.floor(n / 2)], rows };
fs.writeFileSync(path.resolve(__dirname, 'results.json'), JSON.stringify(res, null, 1));
console.log(JSON.stringify({ ...res, rows: undefined }, null, 1));
for (const r of rows) if (r.rank !== 1 || !r.answer_in_top3_passages) console.log('MISS', r.rank, r.answer_in_top3_passages, '|', r.q, '| got:', r.top1);
