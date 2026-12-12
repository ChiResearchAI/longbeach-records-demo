"""Download every 2026 memo listed on the City of Long Beach 'Memos to the Mayor and Council' index
and extract per-page text. Polite: one request at a time with a pause.
Usage: python3 build/fetch_memos.py WORKDIR   (then: python3 build/build_corpus.py WORKDIR site/data/corpus.json)"""
import json, re, html, os, subprocess, sys, time
w = sys.argv[1]; os.makedirs(f'{w}/pdf', exist_ok=True); os.makedirs(f'{w}/txt', exist_ok=True)
INDEX = 'https://longbeach.gov/citymanager/memos-to-the-mayor-and-council/'
subprocess.run(['curl', '-s', '-f', '-o', f'{w}/memos.html', INDEX], check=True)
s = open(f'{w}/memos.html', encoding='utf-8', errors='ignore').read()
pat = r'href="(/globalassets/city-manager/media-library/documents/memos-to-the-mayor-tabbed-file-list-folders/2026/[^"]+)"[^>]*>(.*?)</a>'
idx, seen = [], set()
for h, t in re.findall(pat, s, re.S):
    if h in seen: continue
    seen.add(h)
    idx.append({'url': 'https://longbeach.gov' + h, 'title': html.unescape(re.sub('<[^>]+>', '', t)).replace('»', '').strip()})
for m in idx:
    m['file'] = f"pdf/{m['url'].rstrip('/').split('/')[-1][:120]}.pdf"
    if not os.path.exists(f"{w}/{m['file']}"):
        subprocess.run(['curl', '-s', '-f', '--max-time', '60', '-o', f"{w}/{m['file']}", m['url']]); time.sleep(0.7)
    n = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', f"{w}/{m['file']}"], capture_output=True, text=True).stdout).group(1))
    m['pages'] = n
    pages = [subprocess.run(['pdftotext', '-q', '-f', str(p), '-l', str(p), f"{w}/{m['file']}", '-'], capture_output=True, text=True).stdout for p in range(1, n + 1)]
    m['chars'] = sum(len(x) for x in pages)
    json.dump(pages, open(f"{w}/txt/{m['file'].split('/')[-1][:-4]}.json", 'w'))
json.dump(idx, open(f'{w}/memo_index_2026.json', 'w'), indent=1)
print(len(idx), 'memos')
