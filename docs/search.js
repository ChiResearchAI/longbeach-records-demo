/* Long Beach records demo: BM25 passage retrieval with cited, extractive briefs.
   Same file runs in the browser and in Node (eval/run_eval.js), so the published
   accuracy numbers come from exactly this code. No LLM, no external calls. */
(function (root) {
  const STOP = new Set(('a an and are as at be been but by can did do does for from had has have how i if in into is it its ' +
    'of on or our shall should so than that the their them then there these they this those to was were what when where ' +
    'which who why will with would you your about after also any been being both each more most other over same such ' +
    'under up very via per city long beach memo memorandum').split(' '));

  function stem(w) {
    if (w.length > 4 && w.endsWith('ies')) return w.slice(0, -3) + 'y';
    if (w.length > 3 && w.endsWith('s') && !w.endsWith('ss') && !w.endsWith('us')) return w.slice(0, -1);
    return w;
  }
  function tokenize(text) {
    const out = [];
    const re = /[a-z0-9]+(?:\.[0-9]+)?/g;
    const s = text.toLowerCase();
    let m;
    while ((m = re.exec(s)) !== null) {
      const w = m[0];
      if (STOP.has(w) || (w.length < 2 && !/[0-9]/.test(w))) continue;
      out.push(stem(w));
    }
    return out;
  }

  function buildIndex(corpus, opts) {
    opts = opts || {};
    const k1 = opts.k1 || 1.2, b = opts.b || 0.75, titleWeight = opts.titleWeight || 2;
    const N = corpus.chunks.length;
    const tf = new Array(N), len = new Float64Array(N), df = new Map();
    const titleTok = corpus.memos.map(m => tokenize(m.title));
    let total = 0;
    for (let i = 0; i < N; i++) {
      const c = corpus.chunks[i];
      const toks = tokenize(c.t);
      for (let r = 0; r < titleWeight; r++) toks.push(...titleTok[c.m]);
      const map = new Map();
      for (const t of toks) map.set(t, (map.get(t) || 0) + 1);
      tf[i] = map; len[i] = toks.length; total += toks.length;
      for (const t of map.keys()) df.set(t, (df.get(t) || 0) + 1);
    }
    const post = new Map();
    for (let i = 0; i < N; i++) for (const [t, f] of tf[i]) {
      if (!post.has(t)) post.set(t, []);
      post.get(t).push(i, f);
    }
    return { corpus, post, df, len, avg: total / N, N, k1, b };
  }

  function search(ix, query, k) {
    k = k || 10;
    const q = [...new Set(tokenize(query))];
    const score = new Map();
    for (const t of q) {
      const p = ix.post.get(t); if (!p) continue;
      const n = ix.df.get(t);
      const idf = Math.log(1 + (ix.N - n + 0.5) / (n + 0.5));
      for (let j = 0; j < p.length; j += 2) {
        const i = p[j], f = p[j + 1];
        const s = idf * (f * (ix.k1 + 1)) / (f + ix.k1 * (1 - ix.b + ix.b * ix.len[i] / ix.avg));
        score.set(i, (score.get(i) || 0) + s);
      }
    }
    return [...score.entries()].sort((a, b) => b[1] - a[1]).slice(0, k)
      .map(([i, s]) => ({ chunk: i, score: s, memo: ix.corpus.chunks[i].m, page: ix.corpus.chunks[i].p }));
  }

  // Memo-level ranking: best passage per memo, in passage-rank order.
  function searchMemos(ix, query, k) {
    const hits = search(ix, query, 200), seen = new Set(), out = [];
    for (const h of hits) { if (seen.has(h.memo)) continue; seen.add(h.memo); out.push(h); if (out.length >= (k || 5)) break; }
    return out;
  }

  // Extractive brief: top sentences from the best passages of up to 3 memos, each cited.
  function brief(ix, query, nSent) {
    nSent = nSent || 4;
    const q = new Set(tokenize(query));
    const memos = searchMemos(ix, query, 3);
    const cands = [];
    memos.forEach((h, rank) => {
      const passages = search(ix, query, 60).filter(x => x.memo === h.memo).slice(0, 2);
      for (const p of passages) {
        const text = ix.corpus.chunks[p.chunk].t;
        for (const s of text.split(/(?<=[.!?])\s+(?=[A-Z0-9"“(])/)) {
          if (s.split(' ').length < 6 || s.length > 600) continue;
          const toks = tokenize(s); if (!toks.length) continue;
          const hit = toks.filter(t => q.has(t)).length;
          if (!hit) continue;
          cands.push({ s: s.trim(), memo: h.memo, page: p.page, score: hit / Math.sqrt(toks.length) + (2 - rank) * 0.15 });
        }
      }
    });
    const seen = new Set();
    return cands.sort((a, b) => b.score - a.score).filter(c => !seen.has(c.s) && seen.add(c.s)).slice(0, nSent);
  }

  const api = { tokenize, buildIndex, search, searchMemos, brief };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.LBSearch = api;
})(this);
