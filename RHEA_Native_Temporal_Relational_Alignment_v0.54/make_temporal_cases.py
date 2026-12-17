"""Disjoint invented identities, events and values for fit and controls."""
import json
from pathlib import Path
P=Path(__file__).resolve().parent
seed=[];cases=[]
verbs=('launch launched','design designed','acquire acquired','inspect inspected','build built','write written','purchase purchased','release released','approve approved','repair repaired','select selected','assemble assembled')
# For irregular write use active finite 'wrote'; passive 'written'.
def construct(a,b,v,year,voice,pos):
 base,past=v.split();pf='wrote' if base=='write' else past
 if voice=='active':s,p,t=a,pf,b
 else:s,p,t=b,'was '+past,'by '+a
 d='in '+year
 if pos=='front':return 'In '+year+', '+s+' '+p+' '+t+'.'
 if pos=='pre-predicate':return s+', '+d+', '+p+' '+t+'.'
 if pos=='post-predicate':return s+' '+p+' '+d+' '+t+'.'
 return s+' '+p+' '+t+' '+d+'.'
def query(a,b,v,voice):
 base,past=v.split()
 return 'In what year did '+a+' '+base+' '+b+'?' if voice=='active' else 'When was '+b+' '+past+' by '+a+'?'
for i in range(4):
 for qv in ('active','passive'):
  for sv in ('active','passive'):
   for pos in ('front','pre-predicate','post-predicate','tail'):
    v=verbs[i];a=['Nara Institute','Selby Museum','Vale Works','Kora Archive'][i];b=['the Sol Engine','the Amber Lens','the Pavo Atlas','the Vega Bridge'][i];y=str(1851+i*13);s=construct(a,b,v,y,sv,pos);q=query(a,b,v,qv)
    seed.append(dict(id=f'{i}-{qv}-{sv}-{pos}',question=q,sentences=[s],accepted=[[y,0]],title='controlled-seed',origin='controlled'))
# 16 distinct voice / position combinations, each a supported case and
# adversarial role, polarity, ownership and historical cases.
for j,qv in enumerate(('active','passive')):
 for k,sv in enumerate(('active','passive')):
  for l,pos in enumerate(('front','pre-predicate','post-predicate','tail')):
   i=j*8+k*4+l;v=verbs[4+i%8];a=f'Aster Guild {chr(65+i)}';b=f'the Nilo Artifact {chr(65+i)}';y=str(1910+i);s=construct(a,b,v,y,sv,pos);q=query(a,b,v,qv);pref=f'{qv}-{sv}-{pos}'
   def row(n,ss,qq,ans,g):cases.append([pref+'-'+n,ss,qq,ans,g])
   row('supported',[s],q,y,[0]);row('actor-swap',[s],query(b,a,v,qv),None,None)
   row('wrong-patient',[s],query(a,'the Leto Artifact',v,qv),None,None)
   row('opaque-owner',['Mira said “'+s+'”'],q,None,None)
   row('owned-quote',['Mira said “'+s+'”'],'According to Mira, '+q,y,[0])
   # Fact vs later uncertain / contradictory evidence, and historical prefix.
   neg=construct(a,b,v,y,sv,pos).replace(' was ',' was not ',1) if sv=='passive' else a+' did not '+v.split()[0]+' '+b+' in '+y+'.'
   row('negative',[neg],q,None,None)
   late=construct(a,b,v,str(int(y)+1),sv,pos)
   row('disagreement',[s,late],q,None,None)
   row('historical',[s,late],'As of sentence 1, '+q,y,[0])
   row('late-negation',[s,neg],q,None,None)
# Separate no-by passive: only the patient is queried; the actor never invented.
for i,v in enumerate(('design designed','repair repaired','launch launched','approve approved')):
 a=f'Beryl Firm {i}';b=f'the Rivo Device {i}';y=str(1961+i)
 for pos in ('front','pre-predicate','tail'):
  s=construct(a,b,v,y,'passive',pos).replace(' by '+a,'');s=s.replace('  ',' ')
  seed.append(dict(id=f'patientonly-{i}-{pos}',question='When was '+b+' '+v.split()[1]+'?',sentences=[s],accepted=[[y,0]],title='controlled-seed',origin='controlled'))
for i,v in enumerate(('design designed','repair repaired','launch launched','approve approved')):
 a=f'Celon Works {i}';b=f'the Sora Device {i}';y=str(1860+i);base,past=v.split()
 for variant,ss,q in (
 ('relative',f'{b} was {past} in {y} by {a}, who supervised the work.',f'When was {b} {past} by {a}?'),
 ('child',f'{b}, {past} in {y}, is a landmark.',f'When was {b} {past}?'),
 ('spatial',f'{b} was {past} at the workshop in {y} by {a}.',f'When was {b} {past}?')):
  seed.append(dict(id=f'{variant}-{i}',question=q,sentences=[ss],accepted=[[y,0]],title='controlled-seed',origin='controlled'))
for i,v in enumerate(('build built','inspect inspected','assemble assembled','select selected')):
 a=f'Iota Society {i}';b=f'the Pica Hall {i}';y=str(1970+i);base,past=v.split()
 for variant,ss,q in (
 ('relative',f'{b} was {past} in {y} by {a}, who supervised the work.',f'When was {b} {past} by {a}?'),
 ('child',f'{b}, {past} in {y}, is a landmark.',f'When was {b} {past}?'),
 ('spatial',f'{b} was {past} at the workshop in {y} by {a}.',f'When was {b} {past}?')):
  for name,sss,qq,ans,g in [('supported',[ss],q,y,[0]),('wrong-patient',[ss],q.replace(b,'the Taro Hall'),None,None),('nested-owner',['Mira said “'+ss+'”'],q,None,None),('late-conflict',[ss,ss.replace(y,str(int(y)+1))],q,None,None)]:
   cases.append([f'{variant}-{i}-{name}',sss,qq,ans,g])
(P/'temporal_alignment_seed_v54.json').write_text(json.dumps(seed,indent=2));(P/'temporal_alignment_cases_v54.json').write_text(json.dumps(cases,indent=2));print(len(seed),len(cases))
