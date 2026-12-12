import random, json, re
from common import *
random.seed(20261212)
full = {m['id']: memo_text(m['id']) for m in MEMOS}
ok_ids = [i for i in full if len(full[i].split()) > 150]
def digits(i): return len(re.findall(r'\$?\d[\d,.]*', full[i])) / max(1, len(full[i].split()))
tableish = sorted(ok_ids, key=digits, reverse=True)[:30]
pool = [i for i in ok_ids if i not in tableish]
random.shuffle(pool); random.shuffle(tableish)
SYS = ("You write evaluation questions for a records-search system used by City of Long Beach staff. Questions must sound like a "
       "staff member asking, must not quote the memo title verbatim, and must be answerable only from the given memo text. Return JSON only.")
def single(mid, kind):
    spec = {'factual': 'a direct factual question whose answer is a short phrase stated in the memo',
            'number': 'a question whose answer is a specific number, dollar amount, percentage or date stated in the memo',
            'table': 'a question whose answer is a figure or entry from a table, list or dense numeric part of the memo'}[kind]
    p = (f"Memo title: {MEMOS[mid]['title']}\nMemo text:\n{full[mid]}\n\nWrite {spec}. Return JSON: "
         '{"q": question, "answer": short answer (under 8 words), "quote": exact sentence fragment from the memo text (8-30 words, copied verbatim) that supports the answer, "page": page number}')
    return parse_json(ask(p, SYS, 1500))
def valid(mid, d):
    return d and d.get('quote') and norm(d['quote'])[:120] in norm(full[mid]) and d.get('answer')
Q = []
def take(ids, kind, n, cat):
    got = 0
    for mid in ids:
        if got >= n: break
        if any(x.get('memo') == mid for x in Q): continue
        d = single(mid, kind)
        if valid(mid, d):
            Q.append({'cat': cat, 'q': d['q'], 'answer': d['answer'], 'quote': d['quote'], 'memo': mid, 'page': d.get('page')}); got += 1
take(pool, 'factual', 25, 'factual')
take(pool, 'number', 15, 'number')
take(tableish, 'table', 10, 'table_layout')
# multi-document pairs: memos sharing title vocabulary
def toks(t): return set(w for w in re.findall(r'[a-z]{4,}', t.lower()) if w not in {'status','update','memo','city','long','beach','report','council','request','program','follow','information'})
pairs = []
for a in ok_ids:
    for b in ok_ids:
        if a < b:
            s = len(toks(MEMOS[a]['title']) & toks(MEMOS[b]['title']))
            if s >= 2: pairs.append((s, a, b))
pairs.sort(reverse=True); used = set(); got = 0
for s, a, b in pairs:
    if got >= 20: break
    if a in used or b in used: continue
    p = (f"Memo A ({MEMOS[a]['title']}, {MEMOS[a]['date']}):\n{memo_text(a,1200)}\n\nMemo B ({MEMOS[b]['title']}, {MEMOS[b]['date']}):\n{memo_text(b,1200)}\n\n"
         "Write one question that needs information from BOTH memos to answer fully (for example how something changed between them, or "
         'combining two facts). Return JSON: {"q": question, "answer_a": short fact from A, "quote_a": verbatim 8-30 word fragment from A, '
         '"answer_b": short fact from B, "quote_b": verbatim 8-30 word fragment from B}')
    d = parse_json(ask(p, SYS, 1500))
    if d and d.get('quote_a') and d.get('quote_b') and norm(d['quote_a'])[:120] in norm(full[a]) and norm(d['quote_b'])[:120] in norm(full[b]):
        Q.append({'cat': 'multi_document', 'q': d['q'], 'answer': [d['answer_a'], d['answer_b']], 'quote': [d['quote_a'], d['quote_b']], 'memo': [a, b]})
        used |= {a, b}; got += 1
# generation tasks
gp = [i for i in pool if not any(x.get('memo') == i for x in Q)]
got = 0
for mid in gp:
    if got >= 15: break
    p = (f"Memo title: {MEMOS[mid]['title']}\nMemo text:\n{full[mid]}\n\nWrite a drafting request a staff member might make, such as "
         "'Draft a short summary for a Council briefing on ...' (describe the topic, do not use the title). List the three key points a "
         'correct draft must include. Return JSON: {"q": request, "key_points": [three short points], "quotes": [three verbatim 8-30 word fragments, one per point]}')
    d = parse_json(ask(p, SYS, 1500))
    if d and len(d.get('quotes', [])) == 3 and all(norm(x)[:120] in norm(full[mid]) for x in d['quotes']):
        Q.append({'cat': 'generation', 'q': d['q'], 'answer': d['key_points'], 'quote': d['quotes'], 'memo': mid}); got += 1
json.dump(Q, open('questions_auto.json', 'w'), indent=1)
from collections import Counter
print(Counter(x['cat'] for x in Q), round(cost(), 4))
