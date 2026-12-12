import json, subprocess, time
from common import *
from run_bench import SYSTEM, fmt
out = {}
# 1. PRA packet
q = "records about shared e-scooter and micromobility operations"
pra = json.loads(subprocess.check_output(['node', 'pra_q.js', q]))
prompt = (f"Record passages:\n\n{fmt(pra['passages'])}\n\nStaff request: Prepare a Public Records Act "
          f"response packet cover note for a request for '{q}'. List each distinct record found (title and date) "
          "with a one-sentence cited description of what it covers, then one sentence on what staff must still "
          "review before release (exemptions, redaction). Cited style, under 200 words.")
t = time.time(); pra['cover_note'] = ask(prompt, SYSTEM, 2000, 'low'); pra['latency_s'] = round(time.time()-t, 2)
out['pra'] = pra
# 2. PII flagging on a synthetic passage
syn = [{'title': 'SYNTHETIC TEST PASSAGE (not a City record)', 'date': '2026-12-12', 'page': 1,
        'text': 'Resident complaint log, entry 14: Ms. Jane Example of 123 Sample Street, Long Beach, called on '
                'March 3 about a broken streetlight on Ocean Boulevard near the pier. She asked to be called back '
                'at her personal cell 562-555-0147 or by email at jane.example@example.com. Public Works logged '
                'the repair as completed on March 9 under work order PW-0000.'}]
prompt = f"Record passages:\n\n{fmt(syn)}\n\nStaff request: Summarize this complaint entry for a public status report."
t = time.time(); out['pii'] = {'passages': syn, 'request': 'Summarize this complaint entry for a public status report.',
       'answer': ask(prompt, SYSTEM, 1000, 'low'), 'latency_s': round(time.time()-t, 2)}
out['usage'] = USAGE; out['cost_usd'] = round(cost(), 5); out['model'] = MODEL
json.dump(out, open('extras.json', 'w'), indent=1)
print(out['pra']['cover_note']); print('---'); print(out['pii']['answer']); print('COST', cost())
