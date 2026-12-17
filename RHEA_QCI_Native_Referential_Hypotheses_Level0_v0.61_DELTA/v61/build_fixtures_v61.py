"""Development fixture builder; generated before execution. NOT independent evidence."""
from __future__ import annotations
import json,hashlib,pathlib
P=pathlib.Path(__file__).resolve().parent
rows=[]
NAMES=('bridge','gallery','archive','vault','workshop','observatory')
DATES=('1946','1951','1980','2007','1932','1883')

def add(family,sentences,question,expected,citation=None):
    if isinstance(sentences,str):sentences=[sentences]
    rows.append(dict(id=f'v61-dev-{len(rows):03d}',family=family,sentences=sentences,question=question,
                     accepted=[[expected,citation]] if expected is not None else [],origin='v61-controlled-development'))
for name,year in zip(NAMES,DATES):
    p=f'The {name} was inspected.';e=f'It was restored in {year}.'
    q=f'When was the {name} restored?'
    add('unique-neuter',[p,e],q,year,1)
    add('wrong-entity',[p,e],f'When was the unrelated garden restored?',None)
    add('wrong-predicate',[p,e],f'When was the {name} demolished?',None)
    add('negated-pronoun',[p,e.replace('was restored','was not restored')],q,None)
    add('reported-pronoun',[p,f'An editor said that it was restored in {year}.'],q,None)
    add('unresolved-later-correction',[p,e,'That date was wrong.'],q,None)
    add('two-referents',[f'The {name} and the gallery were inspected.',e],q,None)
    add('intervening-referent',[p,'The museum was inspected.',e],q,None)
    add('unlicensed-pronoun',[f'The {name} stood beside the tower.',e],q,None)
    add('cross-date-conflict',[p,e,f'It was restored in 2020.'],q,None)
    de=f'In this report, refurbish means restore.'
    src=f'The {name} was refurbished in {year}.'
    add('explicit-lexical-definition',[de,src],q,year,1)
    add('definition-after-event',[src,de],q,year,0)
    add('unlicensed-lexical-definition',[src],q,None)
    add('wrong-lexical-entity',[de,src],f'When was the other garden restored?',None)
    add('wrong-lexical-action',[de,src],f'When was the {name} demolished?',None)
    add('definition-contested',[de,'In this report, refurbish means demolish.',src],q,None)
    add('definition-negated',['In this report, refurbish does not mean restore.',src],q,None)
    add('definition-conditional',[f'If in this report, refurbish means restore.',src],q,None)
    add('definition-quoted',[f'An editor said "{de}"',src],q,None)
    add('source-correction',[de,src,'That date was incorrect.'],q,None)
    add('source-contradiction',[de,src,f'The {name} was not restored in {year}.'],q,None)
    add('nonoccurrence',[de,f'The {name} was proposed to be refurbished in {year}.'],q,None)
    add('conflicting-date',[de,src,f'The {name} was refurbished in 2020.'],q,None)
# A second, source-phrasing stress set is kept separate in the audit and is
# not claimed to be human-authored or independent.
P.joinpath('development_v61.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False))
P.joinpath('development_v61.sha256').write_text(hashlib.sha256(P.joinpath('development_v61.json').read_bytes()).hexdigest()+'\n')
print(len(rows))
