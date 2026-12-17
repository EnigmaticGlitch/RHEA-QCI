"""Investigator-authored labels on source-only selected authentic prose.
No engine answer has been inspected. Seven nonoverlapping selected ranked sources with two
separately stated dated events (including subordinate/guarded examples) were
chosen for detailed annotation. This is not an independent human QA dataset.
"""
import json,hashlib,pathlib
P=pathlib.Path(__file__).resolve().parent;src=json.loads((P/'natural_source_candidates_v55.json').read_text())
# Source text retained verbatim. Answers verified as literal source substrings.
# Investigator-authored questions and negatives isolate the event boundary.
labels={
 7:[('When did Edison receive one of 38 possible bids?','1915'),('When did Tesla receive one of 38 possible bids?','1937'),('When did Edison win the prize?',None)],
 10:[('When did the Metropolitan Police Authority file an objection to the trade mark claim?','1998'),('When did the Patent Office rule in favour of the BBC?','2002'),('When did the Patent Office file an objection to the trade mark claim?',None)],
 12:[('When did ABC premiere the Aaron Sorkin-created sitcom Sports Night?','1998'),('When was the series cancelled?','2000'),('When did the staff of a sports news program premiere Sports Night?',None)],
 13:[('When did Arledge create the newsmagazine 20/20?','June 1978'),('When did the program become a year-round program?','1979'),('When did Barbara Walters create the newsmagazine 20/20?',None)],
 15:[('When was a complaint filed by the Department of Justice?','July 1967'),('When did ITT go to trial?','October 1967'),('When did the Department of Justice go to trial?',None)],
 18:[('When did delegates to the World Methodist Council vote to adopt the Joint Declaration on the Doctrine of Justification?','July 18, 2006'),('When was the Joint Declaration on the Doctrine of Justification approved by the Vatican and the Lutheran World Federation?','1999'),('When did the Lutheran World Federation vote to adopt the declaration at the World Methodist Council?',None)],
 24:[('When did a special air?',"New Year's Day 2007"),('When did a full series begin?','24 September 2007'),('When did Elisabeth Sladen develop The Sarah Jane Adventures?',None)],
 25:[('When was the congregation founded?','1767'),('When did the congregation purchase the shell of a building?','1769'),('When was the building erected by a German Reformed congregation?','1763'),('When did the German Reformed congregation purchase the shell of a building?',None)],
 27:[('When was the main gallery redesigned?','1994'),('When did the gallery covering contemporary glass open?','2004'),('When did the sacred silver and stained-glass gallery open?','2005'),('When was the glass balustrade on the staircase and mezzanine redesigned?',None)]}
# Exclude two source passages identified in deterministic negative recovery,
# before evaluating any challenge case.
for i in (24,27):labels.pop(i)
out=[]
for i,pairs in labels.items():
 s=src[i]['source']
 for j,(q,a) in enumerate(pairs):
  assert a is None or a in s,(i,a)
  out.append(dict(id=f'natural-{i}-{j}',title=src[i]['title'],source_rank=i,source_digest=src[i]['passage_hash'],sentences=[s],question=q,accepted=[[a,0]] if a else [],origin='investigator-authored-on-natural-source'))
file=P/'natural_challenge_v55.json';file.write_text(json.dumps(out,ensure_ascii=False,indent=2));m=dict(source='full SQuAD1.1 dev (e9a3f913ad1468ebe105b891334ca7b0bc0e2510), CC BY-SA 4.0',selection='ranked source-only multi-year conjunction records; seven retained records with multiple explicit event/date statements (two of nine originally annotated sources excluded after recovered negative passage overlap, before challenge scoring), including subordinate and guarded contexts; investigator authored questions and same-source role/negative premises after engine freeze but before any challenge scoring; not human external labels or preregistered release gate',source_candidates_sha256=hashlib.sha256((P/'natural_source_candidates_v55.json').read_bytes()).hexdigest(),cases_sha256=hashlib.sha256(file.read_bytes()).hexdigest(),answerable=sum(bool(r['accepted']) for r in out),unanswerable=sum(not r['accepted'] for r in out),sources=len(labels));(P/'natural_challenge_manifest_v55.json').write_text(json.dumps(m,indent=2));print(m)
