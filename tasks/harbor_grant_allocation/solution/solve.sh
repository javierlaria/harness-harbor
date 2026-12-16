#!/bin/sh
set -eu
python - <<'PY'
import csv, os
src='/workspace/app/applications.csv'
out='/workspace/output'
os.makedirs(out, exist_ok=True)
with open(src, newline='') as f:
    rows=list(csv.DictReader(f))
eligible=[r for r in rows if r['eligible']=='yes']
ranked=sorted(eligible, key=lambda r:(-int(r['score']), int(r['requested_amount']), r['application_id']))
ranks={r['application_id']:i+1 for i,r in enumerate(ranked)}
budget=50000
awarded={}
reasons={}
rural=[r for r in ranked if r['region']=='Rural' and int(r['score'])>=75]
if rural:
    r=rural[0]
    awarded[r['application_id']]=int(r['requested_amount'])
    budget-=int(r['requested_amount'])
    reasons[r['application_id']]='Rural reserve; highest-ranked qualifying rural application.'
for r in ranked:
    aid=r['application_id']
    if aid in awarded: continue
    org=r['organization']
    if any(x['organization']==org for x in eligible if x['application_id'] in awarded):
        reasons[aid]='Not awarded: organization already received an award.'
    elif int(r['requested_amount'])<=budget:
        awarded[aid]=int(r['requested_amount'])
        budget-=int(r['requested_amount'])
        reasons[aid]='Awarded in general ranking; full request fit the remaining budget.'
    else:
        reasons[aid]='Not awarded: full request exceeded the remaining budget.'
with open(out+'/decisions.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['application_id','organization','decision','awarded_amount','rank','rationale'])
    for r in rows:
        aid=r['application_id']
        if r['eligible']!='yes':
            decision='NOT_AWARDED'; amount=0; rank=''; why='Not awarded: application is ineligible.'
        elif aid in awarded:
            decision='AWARDED'; amount=awarded[aid]; rank=ranks[aid]; why=reasons[aid]
        else:
            decision='NOT_AWARDED'; amount=0; rank=ranks[aid]; why=reasons.get(aid,'Not awarded under allocation constraints.')
        w.writerow([aid,r['organization'],decision,amount,rank,why])
ids=list(awarded)
total=sum(awarded.values())
with open(out+'/summary.md','w') as f:
    f.write(f'# Allocation summary\n\n- Budget: $50,000\n- Total awarded: ${total:,}\n- Unspent balance: ${50000-total:,}\n- Number of awards: {len(ids)}\n- Awarded application IDs: {', '.join(ids)}\n')
PY
