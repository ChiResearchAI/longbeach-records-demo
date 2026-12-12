import json, re, os, anthropic
CORPUS = json.load(open('../../docs/data/corpus.json'))
MEMOS = CORPUS['memos']; CHUNKS = CORPUS['chunks']
MODEL = 'claude-haiku-5-5'
client = anthropic.Anthropic()
USAGE = {'in': 0, 'out': 0}
def memo_text(mid, max_words=2200):
    pages = {}
    for c in CHUNKS:
        if c['m'] == mid:
            pages.setdefault(c['p'], []).append(c['t'])
    out = []; n = 0
    for p in sorted(pages):
        words = pages[p][0].split()
        for t in pages[p][1:]:
            words += t.split()[40:]
        txt = ' '.join(words); out.append(f'[page {p}] {txt}'); n += len(words)
        if n > max_words: break
    return '\n'.join(out)
def ask(prompt, system=None, max_tokens=4000, effort='low'):
    kw = dict(model=MODEL, max_tokens=max_tokens, messages=[{'role': 'user', 'content': prompt}],
              output_config={'effort': effort})
    if system: kw['system'] = system
    r = client.messages.create(**kw)
    USAGE['in'] += r.usage.input_tokens; USAGE['out'] += r.usage.output_tokens
    if r.stop_reason == 'refusal': return ''
    return ''.join(b.text for b in r.content if b.type == 'text')
def cost():
    return USAGE['in'] / 1e6 * 0.10 + USAGE['out'] / 1e6 * 0.50
def parse_json(s):
    m = re.search(r'(\[.*\]|\{.*\})', s, re.S)
    return json.loads(m.group(1)) if m else None
def norm(s): return re.sub(r'[^a-z0-9$%.]+', ' ', s.lower()).strip()
