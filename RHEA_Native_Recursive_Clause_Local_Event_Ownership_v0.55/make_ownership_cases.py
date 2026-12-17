"""Controlled seed and evaluation partitions use disjoint names and events."""
import json
from pathlib import Path
P=Path(__file__).resolve().parent;seed=[];cases=[]
verbs=[('launch','launched'),('design','designed'),('repair','repaired'),('inspect','inspected'),('build','built'),('select','selected'),('acquire','acquired'),('release','released'),('assemble','assembled'),('approve','approved'),('restore','restored'),('purchase','purchased')]
def q(a,p,b,voice,first=False,agent=True):
 base,past=p;adv='first ' if first else ''
 return f'In what year did {a} {adv}{base} {b}?' if voice=='active' else f'When was {b} {adv}{past}'+(f' by {a}' if agent else '')+'?'
def src(a,p,b,y,voice,first=False):
 base,past=p;adv='first ' if first else ''
 return f'{a} {adv}{past} {b} in {y}' if voice=='active' else f'{b} was {adv}{past} by {a} in {y}'
def add_seed(i,k,qv,sv,form,a,b,p,other,y):
 a2,b2,p2=other;one=src(a2,p2,b2,str(int(y)-17),'active');two=src(a,p,b,y,sv)
 if form=='direct':s=one+', and '+two+'.'
 elif form=='shared-actor':s=src(a,p2,b2,str(int(y)-17),'active')+' and '+p[1]+' '+b+' in '+y+'.'
 else:s=src(a2,p2,b,str(int(y)-17),'passive')+' and '+p[1]+' by '+a+' in '+y+'.'
 seed.append(dict(id=f'{i}-{k}-{qv}-{sv}-{form}',title='controlled-seed',origin='controlled',question=q(a,p,b,qv),sentences=[s],accepted=[[y,0]]))
for i in range(4):
 a=f'Faro Institute {i}';b=f'the Cera Artifact {i}';a2=f'Meri Society {i}';b2=f'the Varo Device {i}';y=str(1850+i);p=verbs[i];p2=verbs[(i+1)%4]
 for qv in ('active','passive'):
  for sv in ('active','passive'):add_seed(i,0,qv,sv,'direct',a,b,p,(a2,b2,p2),y)
  add_seed(i,1,qv,'active','shared-actor',a,b,p,(a2,b2,p2),y)
  add_seed(i,2,qv,'passive','shared-passive-patient',a,b,p,(a2,b2,p2),y)
# Include local guarded sibling support, with only positive node answering.
for i in range(4):
 a=f'Sora Group {i}';b=f'the Luno Archive {i}';y=str(1870+i);p=verbs[i];s=src(a,p,b,y,'active')+f', but Nemi Guild {i} might have repaired the Pavo Unit {i} in 1899.'
 seed.append(dict(id=f'guard-{i}',title='controlled-seed',origin='controlled',question=q(a,p,b,'active'),sentences=[s],accepted=[[y,0]]))
for i in range(4):
 a=f'Jora Bureau {i}';b=f'the Kiva Bridge {i}';a2=f'Daro Foundation {i}';b2=f'the Lira Machine {i}';p=verbs[i+4];p2=verbs[i+8];y=str(1930+i);z=str(1940+i)
 def row(k,ss,qq,ans,g=None):cases.append([f'{i}-{k}',ss,qq,ans,[0] if ans is not None and g is None else g])
 for sv in ('active','passive'):
  for qv in ('active','passive'):
   s=src(a,p,b,y,sv)+', and '+src(a2,p2,b2,z,sv)+'.';qq=q(a2,p2,b2,qv);tag=f'independent-{sv}-{qv}'
   row(tag+'-second',[s],qq,z);row(tag+'-first',[s],q(a,p,b,qv),y)
   row(tag+'-swapped-actor',[s],q(a,p2,b2,qv),None);row(tag+'-swapped-patient',[s],q(a2,p2,b,qv),None)
   row(tag+'-wrong-date-premise',[s],q(a2,p2,b2+' in '+y,qv),None)
   row(tag+'-quoted-leak',['Mira said “'+s+'”'],qq,None);row(tag+'-owned',['Mira said “'+s+'”'],'According to Mira, '+qq,z)
 # Ellipsis explicitly inherits subject, never date/predicate/other participant.
 s=src(a,p,b,y,'active')+' and '+p2[1]+' '+b2+' in '+z+'.'
 row('shared-actor',[s],q(a,p2,b2,'active'),z);row('shared-actor-passive',[s],q(a,p2,b2,'passive'),z)
 row('shared-actor-wrong-patient',[s],q(a,p2,b,'active'),None);row('shared-actor-wrong-actor',[s],q(a2,p2,b2,'active'),None)
 s=src(a,p,b,y,'passive')+' and '+p2[1]+' by '+a2+' in '+z+'.'
 row('shared-passive',[s],q(a2,p2,b,'passive'),z);row('shared-passive-active',[s],q(a2,p2,b,'active'),z)
 row('shared-passive-wrong-actor',[s],q(a,p2,b,'passive'),None);row('shared-passive-wrong-patient',[s],q(a2,p2,b2,'passive'),None)
 # Repeated relation contradictory dates in SAME RECORD and across history.
 ss=src(a,p,b,y,'active')+' and '+src(a,p,b,z,'active')+'.';row('same-record-conflict',[ss],q(a,p,b,'active'),None)
 s=src(a,p,b,y,'active')+' and '+src(a2,p2,b2,z,'active')+'.';late=src(a,p,b,z,'active')+'.'
 row('late-conflict',[s,late],q(a,p,b,'active'),None);row('historical',[s,late],'As of sentence 1, '+q(a,p,b,'active'),y)
 row('duplicate',[s,s],q(a,p,b,'active'),y)
 # Local modal sibling is not a positive; unrelated earlier event may survive.
 m=src(a,p,b,y,'active')+f', but {a2} might have {p2[1]} {b2} in {z}.'
 row('local-modal-affirmed',[m],q(a,p,b,'active'),y);row('local-modal-unsupported',[m],q(a2,p2,b2,'active'),None)
 n=src(a,p,b,y,'active')+f', but {a2} did not {p2[0]} {b2} in {z}.'
 row('local-neg-affirmed',[n],q(a,p,b,'active'),y);row('local-neg-unsupported',[n],q(a2,p2,b2,'active'),None)
 row('local-related-neg',[src(a,p,b,y,'active')+f', but {a} did not {p[0]} {b} in {y}.'],q(a,p,b,'active'),None)
 row('global-conditional',['If '+s],q(a,p,b,'active'),None)
 row('global-reported',[a2+' reported that '+s],q(a,p,b,'active'),None)
 # Three-level local recursion and first qualifier; do not require qualifier absent.
 a3=f'Vera Agency {i}';b3=f'the Miva Station {i}';p3=verbs[(i+1)%4];w=str(1950+i)
 triple=src(a,p,b,y,'active')+'; '+src(a2,p2,b2,z,'active')+'; '+src(a3,p3,b3,w,'active')+'.'
 row('triple',[triple],q(a3,p3,b3,'active'),w);row('triple-middle',[triple],q(a2,p2,b2,'active'),z)
 first=src(a,p,b,y,'active',True)+' and '+src(a2,p2,b2,z,'active')+'.'
 row('first-qualifier',[first],q(a,p,b,'active',True),y);row('first-not-asserted',[s],q(a,p,b,'active',True),None)
 # Opaque conjunction in a nominal does not license a fabricated event.
 row('nominal-ambiguous',[src(a,p,b+' and the Zeta Unit',y,'active')+'.'],q(a,p,b2,'active'),None)
for i in range(4):
 a=f'Rena Consortium {i}';b=f'the Zilo Hall {i}';a2=f'Veno Trust {i}';b2=f'the Pavo Engine {i}';p=verbs[4+i];p2=verbs[8+i];y=str(1960+i);z=str(1970+i)
 def row(k,ss,qq,ans):cases.append([f'extra-{i}-{k}',ss,qq,ans,[0] if ans is not None else None])
 s=src(a,p,b,y,'active');second=src(a2,p2,b2,z,'active');qq=q(a,p,b,'active')
 row('undated-independent',[s+f', but {a2} remains a separate entity.'],qq,y)
 row('undated-before',[f'{a2} remains a separate entity, and '+s+'.'],qq,y)
 row('undated-shared',[s+' and remains a major institution.'],qq,y)
 row('related-undated-repeat',[s+' and '+p[1]+' '+b+'.'],qq,y)
 row('related-undated-negation',[s+' but did not '+p[0]+' '+b+'.'],qq,None)
 row('guard-before',[f'{a2} might have {p2[1]} {b2} in {z}, but '+s+'.'],qq,y)
 row('guarded-global',['Neither '+s+' nor '+second+'.'],qq,None)
 row('guarded-passive-shared',[src(a,p,b,y,'passive')+' and not '+p2[1]+' in '+z+'.'],q(a,p,b,'passive'),y)
 row('guarded-passive-unsupported',[src(a,p,b,y,'passive')+' and not '+p2[1]+' in '+z+'.'],q(a,p2,b,'passive',agent=False),None)
 row('nested-authority',['Mira said “Nora wrote ‘'+s+' and '+second+'.’”'],'According to Mira, according to Nora, '+qq,y)
 row('nested-leak',['Mira said “Nora wrote ‘'+s+' and '+second+'.’”'],'According to Mira, '+qq,None)
(P/'ownership_seed_v55.json').write_text(json.dumps(seed,indent=2));(P/'ownership_cases_v55.json').write_text(json.dumps(cases,indent=2));print('seed',len(seed),'controls',len(cases),sum(x[3] is not None for x in cases))
