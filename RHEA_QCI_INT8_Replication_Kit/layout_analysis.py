from pathlib import Path
import json, statistics as st, random

policies=['time','channel','planned','full']
data={p:json.loads(Path('layout-'+p+'.json').read_text()) for p in policies}
reference=data['time']['rows']
summary={}
for p,record in data.items():
    rows=record['rows']
    assert len(rows)==len(reference)==192
    changes=[]
    for r,b in zip(rows,reference):
        assert all(r[k]==b[k] for k in ['doc','name','answer','doc_tokens'])
        if p!='full': assert r['bytes']==b['bytes']
        changes.append(int(r['correct'])-int(b['correct']))
    docs=[st.mean(changes[i:i+3]) for i in range(0,len(rows),3)]
    assert len(docs)==64 and abs(st.mean(docs)-st.mean(changes)) < 1e-12
    rng=random.Random(823001)
    boot=sorted(st.mean(rng.choices(docs[::2],k=32)+rng.choices(docs[1::2],k=32)) for _ in range(10000))
    summary[p]=dict(correct=sum(x['correct'] for x in rows),gains=changes.count(1),losses=changes.count(-1),
                    delta=st.mean(docs),interval=[boot[249],boot[9749]],mean_nll=st.mean(x['nll'] for x in rows),
                    packed_bytes=st.mean(x['bytes'] for x in rows),median_pack_ms=st.median(x['packing_ms'] for x in rows),
                    median_read_ms=st.median(x['read_ms'] for x in rows),peak_rss_kib=record['peak_rss_kib'])
print(json.dumps(summary,indent=2))
