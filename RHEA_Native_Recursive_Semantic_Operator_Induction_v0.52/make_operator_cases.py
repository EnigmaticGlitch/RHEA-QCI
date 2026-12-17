import json,pathlib
P=pathlib.Path(__file__).resolve().parent
def build(rows,seed):
 out=[]
 def add(n,ss,q,a):
  ss=ss if isinstance(ss,list) else [ss]
  if seed:out.append(dict(id=n,sentences=ss,question=q,accepted=[[a,0]] if a is not None else [],origin='operator-seed'))
  else:out.append([n,ss,q,a,[0] if a is not None else None])
 for i,(x,y,z,v,past,count,money,year) in enumerate(rows):
  def t(n,s,q,a):add(n+'-'+str(i),s,q,a)
  s=f'{x} {past} {y} in {year}.'
  t('year',s,f'In which year did {x} {v} {y}?',str(year))
  t('year-swap',s,f'In which year did {y} {v} {x}?',None)
  t('year-apposition',f'{x}, formerly {z}, {past} {y} in March {year}.',f'In which year did {x} {v} {y}?',str(year))
  if not seed:
   t('year-front',f'In March {year}, {x} {past} {y}.',f'In which year did {x} {v} {y}?',str(year))
   t('year-apposition-swap',f'{x}, formerly {z}, {past} {y} in March {year}.',f'In which year did Raven Court {v} {y}?',None)
  rangeverb,rangeform=[('operate','operated'),('manage','managed'),('maintain','maintained'),('lease','leased')][i] if seed else [('occupy','occupied'),('rent','rented'),('administer','administered')][i]
  s=f'{x} {rangeform} the facility from {year} to {year+5}.'
  t('range',s,f'In what years did {x} {rangeverb} the facility?',f'{year} to {year+5}')
  t('range-wrong',s,f'In what years did {x} {rangeverb} the archive?',None)
  pv=['stored','installed','assembled','displayed'][i] if seed else ['secured','mounted','preserved'][i]
  s=f'{y} was {pv} in {z}.'
  t('passive-loc',s,f'Where was {y} {pv}?',z)
  t('passive-loc-swap',s,f'Where was {x} {pv}?',None)
  t('passive-loc-time',f'{y} was {pv} in {year}.',f'Where was {y} {pv}?',None)
  st=['built','located','established','constructed'][i] if seed else ['opened','rebuilt','erected'][i]
  s=f'{y} was {st} on Cedar Street.'
  t('street',s.replace('Cedar',z.split()[0]),f'On what street was {y} {st}?',z.split()[0]+' Street')
  t('street-wrong',s,f'On what street was {x} {st}?',None)
  pv=['dedicated','assigned','presented','transferred'][i] if seed else ['awarded','offered','entrusted'][i]
  s=f'{y} was {pv} to {x}.'
  t('passive-who',s,f'Who was {y} {pv} to?',x)
  t('passive-who-direction',s,f'Who was {x} {pv} to?',None)
  pv=['based','modeled','patterned','founded'][i] if seed else ['built','developed','structured'][i]
  s=f'{y} was {pv} on a field survey.'
  t('passive-what',s,f'What was {y} {pv} on?','a field survey')
  # Diverse literal answers per schema, no memorization of one descriptor.
  if seed:
   out[-1]['sentences'][0]=s.replace('a field survey',f'the {z} survey');out[-1]['accepted']=[[f'the {z} survey',0]]
  t('passive-what-prep',s,f'What was {y} {pv} under?',None)
  av,ap=[('send','sent'),('route','routed'),('deliver','delivered'),('forward','forwarded')][i] if seed else [('dispatch','dispatched'),('transport','transported'),('carry','carried')][i]
  s=f'{x} {ap} the package to {z}.'
  t('active-what',s,f'What did {x} {av} the package to?',z)
  t('active-what-object',s,f'What did {x} {av} the letter to?',None)
  av,ap=[('write','wrote'),('apologize','apologized'),('appeal','appealed'),('reply','replied')][i] if seed else [('respond','responded'),('complain','complained'),('donate','donated')][i]
  # human names, not buildings, are used for the who projection.
  person=['Ansel Fox','Bram Hale','Cora Finn','Dion West','Etta Moss','Faye Rose','Gina Bell'][i+(0 if seed else 4)]
  s=f'{x} {ap} to {person}.'
  t('active-who',s,f'Who did {x} {av} to?',person)
  t('active-who-swap',s,f'Who did {person} {av} to?',None)
  av,ap=[('raise','raised'),('earn','earned'),('spend','spent'),('collect','collected')][i] if seed else [('donate','donated'),('receive','received'),('invest','invested')][i]
  s=f'{x} {ap} {money}.'
  t('money',s,f'How much money did {x} {av}?',money)
  t('money-unit',s.replace(money,f'{count} barrels'),f'How much money did {x} {av}?',None)
  av,ap=[('ship','shipped'),('purchase','purchased'),('sell','sold'),('produce','produced')][i] if seed else [('install','installed'),('repair','repaired'),('manufacture','manufactured')][i]
  s=f'{x} {ap} {count} panels.'
  t('count',s,f'How many panels did {x} {av}?',str(count))
  t('count-category',s,f'How many wires did {x} {av}?',None)
  av,ap=[('increase','increased'),('decrease','decreased'),('rise','rose'),('fall','fell')][i] if seed else [('expand','expanded'),('shrink','shrank'),('decline','declined')][i]
  if av=='shrink':av,ap='contract','contracted'
  s=f'{x} {ap} by {count}% between {year} and {year+5}.'
  t('measure',s,f'How much did {x} {av} between {year} and {year+5}?',f'{count}%')
  t('measure-time',s,f'How much did {x} {av} between {year} and {year+6}?',None)
  s=f'{z} is the largest port in {x}.'
  t('superlative',s,f'What port is the largest port in {x}?',z)
  t('superlative-wrong',s,f'What port is the smallest port in {x}?',None)
  # Recursive conjunction and explicit time-indexed object gap.
  av,ap=[('write','wrote'),('paint','painted'),('record','recorded'),('build','built')][i] if seed else [('restore','restored'),('design','designed'),('compose','composed')][i]
  bv,bp=[('inspect','inspected'),('deliver','delivered'),('repair','repaired'),('publish','published')][i] if seed else [('examine','examined'),('prepare','prepared'),('complete','completed')][i]
  s=f'{x} {ap} {y} and subsequently {bp} the display.'
  q=f'Who {ap} {y} and subsequently {bp} the display?'
  t('conjunction',s,q,x)
  t('conjunction-role',s,f'Who {ap} the display and subsequently {bp} {y}?',None)
  t('conjunction-cross',[f'{x} {ap} {y}.',f'{z} {bp} the display.'],q,None)
  t('dated-object',f'In {year}, {x} {ap} {y}.',f'What did {x} {av} in {year}?',y)
  t('dated-object-wrong',f'In {year}, {x} {ap} {y}.',f'What did {x} {av} in {year+1}?',None)
  if not seed:
   s=f'{x} raised {money}.';q=f'How much money did {x} raise?'
   t('money-conflict',[s,s.replace(money,'$99 million')],q,None)
   t('money-past',[s,s.replace(money,'$99 million')],'As of sentence 1, '+q,money)
   t('money-duplicate',[s,s],q,money)
   t('money-negation',[s,f'{x} did not raise {money}.'],q,None)
   t('money-quote',f'Nora said “{s}”','According to Nora, '+q,money)
   t('money-no-leak',f'Nora said “{s}”',q,None)
   t('money-nested',f'Iris wrote “Nora said ‘{s}’”','According to Iris, according to Nora, '+q,money)
   t('money-nested-no-leak',f'Iris wrote “Nora said ‘{s}’”','According to Iris, '+q,None)
   t('money-malformed',f'Nora said “{s}',q,None)
   t('money-conditional',f'If the board agreed, {s}',q,None)
   t('money-compound',s+' '+s.replace(money,'$99 million'),q,None)
   t('money-reported',f'{x} reportedly raised {money}.',q,None)
   # Cross-role counterexamples and contradictory scope.
   t('range-conflict',[f'{x} operated the facility from {year} to {year+5}.',f'{x} operated the facility from {year} to {year+9}.'],f'In what years did {x} operate the facility?',None)
 return out
seed=[('Aster Reed','Beryl Hall','Cobalt Bay','restore','restored',12,'$4 million',1972),('Dara Linn','Elm Tower','Frost Port','open','opened',25,'£7 million',1983),('Galen Ward','Holly Depot','Indigo Town','inspect','inspected',38,'€11 million',1994),('Jules Vale','Kestrel House','Larch Point','design','designed',41,'$13 million',2006)]
test=[('Maren Dove','Nacre Pavilion','Ochre City','repair','repaired',17,'$16 million',1987),('Perrin Ash','Quartz Gallery','Rowan Harbor','construct','constructed',29,'£19 million',1998),('Soren Gale','Topaz Archive','Umber Village','renovate','renovated',43,'€23 million',2009)]
# distinct source strings, predicate families and values in seeds vs controls
(P/'operator_seed_v52.json').write_text(json.dumps(build(seed,True),indent=2))
(P/'operator_cases_v52.json').write_text(json.dumps(build(test,False),indent=2))
print('seed',len(build(seed,True)),'controls',len(build(test,False)))
