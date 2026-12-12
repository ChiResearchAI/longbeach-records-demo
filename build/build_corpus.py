"""Build the demo corpus from City of Long Beach 'Memos to the Mayor and Council' (2026).
Input: memo_index_2026.json + per-page text (pdftotext). Output: site/data/corpus.json"""
import json, re, sys, hashlib
src = sys.argv[1]; out = sys.argv[2]
idx = json.load(open(f'{src}/memo_index_2026.json'))
MONTHS = 'january february march april may june july august september october november december'.split()
def parse_date(t):
    m = re.match(r'(?:Status Update\s*[–-]\s*)?([A-Za-z]+)\s+(\d{1,2})[,.]\s*(\d{4})', t)
    if not m or m.group(1).lower() not in MONTHS: return None
    return f"{m.group(3)}-{MONTHS.index(m.group(1).lower())+1:02d}-{int(m.group(2)):02d}"
memos, chunks = [], []
for i, m in enumerate(idx):
    pages = json.load(open(f"{src}/txt/{m['file'].split('/')[-1][:-4]}.json"))
    title = re.sub(r'^.*?\d{4}\s*-\s*', '', m['title']).strip() or m['title']
    memos.append({'id': i, 'title': title, 'date': parse_date(m['title']), 'url': m['url'], 'pages': len(pages),
                  'sha1': hashlib.sha1(open(f"{src}/{m['file']}", 'rb').read()).hexdigest()[:12]})
    for p, t in enumerate(pages, 1):
        words = re.sub(r'\s+', ' ', t).strip().split(' ')
        if len(words) < 25: continue
        step = 120
        for s in range(0, max(1, len(words) - 40), step):
            w = words[s:s + 160]
            if len(w) < 25: break
            chunks.append({'m': i, 'p': p, 't': ' '.join(w)})
json.dump({'source': 'City of Long Beach, Memos to the Mayor and Council, 2026 (longbeach.gov/citymanager/memos-to-the-mayor-and-council/)',
           'memos': memos, 'chunks': chunks}, open(out, 'w'), separators=(',', ':'))
print(len(memos), 'memos', len(chunks), 'passages')
