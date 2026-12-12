const fs=require('fs'); const S=require('../../docs/search.js');
const corpus=JSON.parse(fs.readFileSync('../../docs/data/corpus.json'));
const ix=S.buildIndex(corpus); const q=process.argv[2];
const hits=S.search(ix,q,300); const memos=[]; for(const h of hits){ if(!memos.find(m=>m.memo===h.memo)) memos.push(h); if(memos.length>=6) break;}
const ps=S.search(ix,q,8).map(h=>({memo:h.memo,page:h.page,title:corpus.memos[h.memo].title,date:corpus.memos[h.memo].date,url:corpus.memos[h.memo].url,text:corpus.chunks[h.chunk].t}));
console.log(JSON.stringify({query:q,tokens:S.tokenize(q),candidates:memos.map(m=>({memo:m.memo,title:corpus.memos[m.memo].title,date:corpus.memos[m.memo].date,url:corpus.memos[m.memo].url,best_page:m.page,score:+m.score.toFixed(2)})),passages:ps}));
