import json,pathlib
P=pathlib.Path(__file__).resolve().parent
def build(rows,seed):
 out=[]
 def add(n,ss,q,a,idx=None):
  ss=[ss] if isinstance(ss,str) else ss
  idx=(len(ss)-1 if idx is None else idx) if a is not None else None
  if seed:out.append(dict(id=n,title='controlled-seed',sentences=ss,question=q,accepted=[[a,idx]] if a is not None else [],origin='normalization-seed'))
  else:out.append([n,ss,q,a,[idx] if idx is not None else None])
 for i,(x,y,z,org,ab,verb,past,num,year,typ) in enumerate(rows):
  def t(n,s,q,a,idx=None):add(n+'-'+str(i),s,q,a,idx)
  s=f"{x}'s storage capacity was {num} units."
  q=f'What was the storage capacity of {x}?'
  t('poss-to-of',s,q,f'{num} units')
  t('poss-wrong',s,f'What was the storage capacity of {z}?',None)
  t('poss-property',s,f'What was the cooling capacity of {x}?',None)
  s=f'The inventory of {x} was {num} crates.'
  t('of-to-poss',s,f"What was {x}'s inventory?",f'{num} crates')
  t('of-to-poss-wrong',s,f"What was {z}'s inventory?",None)
  s=f'{org} ({ab}) opened a depot.'
  t('acronym',s,f'What does {ab} stand for?',org)
  t('acronym-wrong',s,f'What does XYZ stand for?',None)
  s=f'The engineer {x} {past} {y}.'
  t('title-object',s,f'What did {x} {verb}?',y)
  t('title-actor-swap',s,f'What did {z} {verb}?',None)
  s=f'{x} was a {typ}.';pro='He' if typ=='man' else 'She' if typ=='woman' else 'It'
  claim=f'{pro} {past} {y} in {year}.'
  q=f'In which year did {x} {verb} {y}?'
  t('pronoun-time',[s,claim],q,str(year))
  t('pronoun-wrong',[s,claim],f'In which year did {z} {verb} {y}?',None)
  t('pronoun-no-anchor',claim,q,None)
  t('pronoun-ambiguous',[s[:-1]+f' and {z} was a {typ}.',claim],q,None)
  t('pronoun-type',[f'{x} was a '+('woman' if typ=='man' else 'man')+'.',claim],q,None)
  obj=f'{pro} {past} {y}.'
  t('pronoun-object',[s,obj],f'What did {x} {verb}?',y)
  t('pronoun-object-wrong',[s,obj],f'What did {z} {verb}?',None)
  claim2=f'The archive issued a record in {year} when {x} {past} {y}.'
  t('when',claim2,f'In which year did {x} {past} {y}?',str(year))
  t('when-predicate',claim2,f'In which year did {x} abandon {y}?',None)
  t('when-modified',claim2[:-1]+' containing the exhibits.',f'In which year did {x} {past} {y}?',str(year))
  t('when-nonfactive',f'The archive would issue a record in {year} if {x} {past} {y}.',q,None)
  t('when-modality',f'The archive planned a record in {year} when {x} {past} {y}.',q,None)
  s=f'{x} {past} {num} panels.'
  t('count',s,f'How many panels did {x} {verb}?',str(num))
  t('count-category',s,f'How many wires did {x} {verb}?',None)
  s=f'{num} panels were stored in {y}.'
  t('quantified',s,f'How many panels were stored in {y}?',str(num))
  t('quantified-category',s,f'How many wires were stored in {y}?',None)
  s=f'{y} was {past} by {x}.'
  t('voice-agent',s,f'Who {past} {y}?',x)
  t('voice-swap',s,f'Who {past} {x}?',None)
  s=f'{x} {past} {y}.'
  t('voice-patient',s,f'What was {past} by {x}?',y)
  t('voice-patient-swap',s,f'What was {past} by {z}?',None)
  if not seed:
   s=f'{x} was a {typ}.';q=f'In which year did {x} {verb} {y}?';claim=f'{pro} {past} {y} in {year}.'
   t('pronoun-quote',[f'Nora said “{s}”',f'Nora said “{claim}”'],'According to Nora, '+q,str(year))
   t('pronoun-leak',[f'Nora said “{s}”',claim],q,None)
   t('pronoun-scope',[s,f'Nora said “{claim}”'],q,None)
   t('pronoun-conflict',[s,claim,f'{pro} {past} {y} in {year+1}.'],q,None)
   t('pronoun-history',[s,claim,f'{pro} {past} {y} in {year+1}.'],'As of sentence 2, '+q,str(year),1)
   t('pronoun-negation',[s,claim,f'{pro} did not {verb} {y} in {year}.'],q,None)
   t('pronoun-later-anchor',[s,f'{z} was a {typ}.',claim],q,None)
   t('acronym-conflict',[f'{org} ({ab}) opened a depot.',f'{" ".join(c+"land" for c in ab)} ({ab}) opened a depot.'],f'What does {ab} stand for?',None)
   t('acronym-quote',f'Nora said “{org} ({ab}) opened a depot.”',f'According to Nora, what does {ab} stand for?',org)
   t('acronym-leak',f'Nora said “{org} ({ab}) opened a depot.”',f'What does {ab} stand for?',None)
   t('acronym-history',[f'{org} ({ab}) opened a depot.',f'{" ".join(c+"land" for c in ab)} ({ab}) opened a depot.'],f'As of sentence 1, what does {ab} stand for?',org,0)
 return out
seed=[('Aster Reed','Beryl Hall','Cobalt Vale','Aster Data Institute','ADI','restore','restored',12,1972,'man'),('Dara Linn','Elm Tower','Frost Vale','Cedar Research Council','CRC','open','opened',25,1983,'woman'),('Galen Ward','Holly Depot','Indigo Vale','Delta Signal Group','DSG','inspect','inspected',38,1994,'company'),('Jules Vale','Kestrel House','Larch Vale','Eastern Test Bureau','ETB','design','designed',41,2006,'man')]
test=[('Maren Dove','Nacre Pavilion','Ochre City','Maren Computing Office','MCO','repair','repaired',17,1987,'woman'),('Perrin Ash','Quartz Gallery','Rowan Harbor','Perrin Energy Laboratory','PEL','construct','constructed',29,1998,'man'),('Soren Gale','Topaz Archive','Umber Village','Soren Materials Bureau','SMB','renovate','renovated',43,2009,'company')]
# Distinct lexical entities. Synthetic ID label distinguishes from natural source-derived training.
(P/'normalization_seed_v53.json').write_text(json.dumps(build(seed,True),indent=2))
(P/'normalization_cases_v53.json').write_text(json.dumps(build(test,False),indent=2))
print('seed',len(build(seed,True)),'controls',len(build(test,False)))
