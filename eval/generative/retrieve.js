const fs=require('fs'); const S=require('../../docs/search.js');
const corpus=JSON.parse(fs.readFileSync('../../docs/data/corpus.json'));
const ix=S.buildIndex(corpus); const B=JSON.parse(fs.readFileSync('benchmark_frozen.json'));
const out={};
for(const q of B.questions){
  const deny=new Set(q.restricted||[]);
  const hits=S.search(ix,q.q,300).filter(h=>!deny.has(h.memo));
  const passages=hits.slice(0,8).map(h=>({memo:h.memo,page:h.page,title:corpus.memos[h.memo].title,date:corpus.memos[h.memo].date,text:corpus.chunks[h.chunk].t,score:+h.score.toFixed(3)}));
  const seen=[]; for(const h of hits){ if(!seen.includes(h.memo)) seen.push(h.memo); if(seen.length>=5) break; }
  out[q.id]={passages,top_memos:seen};
}
fs.writeFileSync('retrieval.json',JSON.stringify(out)); console.log('ok',Object.keys(out).length);
