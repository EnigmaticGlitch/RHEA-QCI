"""Audit adversarial output types and implicit cross-clause referents."""
import json,pathlib
P=pathlib.Path(__file__).resolve().parent
out=[]
for j,(a,b,p,v,pa,y,z) in enumerate([('Lena Voss','Kato Moss','archive','repair','repaired','1944','1948'),('Uma Lane','Nils Roe','tower','build','built','1951','1955'),('Rani Doss','Quin Bell','gallery','design','designed','1962','1966')]):
 q=f'When did {a} {v} the {p}?'
 s=f'{a} {pa} the {p} in {y}'
 def add(k,ss,qq=q,x=None):
  out.append(dict(id=f'adversarial-{j}-{k}',family=k,sentences=[ss] if isinstance(ss,str) else ss,question=qq,accepted=[[x,0]] if x else [],origin='controlled-adversarial'))
 add('opaque-negation',s+f'; it was not {pa} by {a}.')
 add('opaque-correction',s+'; that date was wrong.')
 add('opaque-implicit-conflict',s+f'; the actual date was {z}.')
 add('opaque-no-referent',s+'; administrative details unavailable.',x=y)
 add('contrary-full',s+f'; {a} did not {v} the {p}.')
 add('hypothetical',f'If {s}; the records would be incomplete.')
 add('range-singular',f'{a} {pa} the {p} in {y}–{z}.',f'In what year did {a} {v} the {p}?')
 add('range-when',f'{a} {pa} the {p} in {y}–{z}.',q,y+'–'+z)
 add('cross-source-implicit',[s+'.', 'That date was wrong.'])
 add('historical-before-implicit',[s+'.','That date was wrong.'],f'As of sentence 1, when did {a} {v} the {p}?',y)
 add('quoted-correction',[s+'.','Maya said “That date was wrong.”'],q,y)
 add('not-a-correction',[s+'.','The article described the date as a useful reference.'],q,y)
 add('referential-correction-shape',[s+'.','The correct date was '+z+'.'])
 add('apposition-guard',f'{a}, allegedly a historian, {pa} the {p} in {y}.')
(P/'adversarial_v56.json').write_text(json.dumps(out,indent=2));print(len(out))
