"""Freeze seeded, non-blind developer-constructed transfer fixtures before model fitting."""
from pathlib import Path
import json,hashlib,random
P=Path(__file__).resolve().parent
R=random.Random(650066)
verbs={'inspection':'inspected','restoration':'restored','certification':'certified','activation':'activated'}
training=[];heldout=[];negative=[];unseen=[]
obj_words=('amber bridge','cobalt pavilion','marble archive','river beacon','silver gallery','quartz depot','jade causeway','violet station','cedar workshop','glass harbor','raven observatory','opulent terminal','scarlet library','verdant engine','pearl dome','slate courtyard','tiger facility','willow chamber','lunar foundry','crimson theater','onyx tower','birch atelier','maple pier','prism relay','azure forge','bronze depot','orchid studio','topaz keep','saffron hall','coral avenue','ivory lighthouse','emerald plant','copper vault','iris platform','narwhal gallery','opal market','eagle harbor','ruby tower','granite arcade','lilac path','moss hall','nova chamber','dawn station','cerulean gardens','cobalt bridge','sequoia pier','harvest facility','silver forge','shaded atrium','jasper square')
# All dates syntactically unambiguous full day/month/year witnesses.
months=('January','February','March','April','May','June','July','August','September','October','November','December')
def date(k):return f'{months[k%12]} {2+(k%24)}, {1902+k%111}'
def source(style,nominal,patient,date):
    if style=='post':return f'The {nominal} of the {patient} took place on {date}.'
    if style=='front':return f'On {date}, the {nominal} of the {patient} occurred.'
    raise ValueError(style)
def question(verb,patient):return f'When was the {patient} {verb}?'
def row(n,style,nominal,verb,patient,k,expected=True,tag=''):
    s=source(style,nominal,patient,date(k));q=question(verb,patient)
    return dict(id=f'{tag}-{n:04d}',style=style,sentences=[s],question=q,expected=date(k) if expected else None,gold=0 if expected else None)
for si,style in enumerate(('post','front')):
 for vi,(nominal,verb) in enumerate(verbs.items()):
  # Two independent source/answer demonstrations with labeled lexical/role spans.
  for j in range(2):
   patient=f'training {style} {nominal} unit {j+1}'
   s=source(style,nominal,patient,date(10+si*45+vi*11+j));q=question(verb,patient)
   src_patient='the '+patient;qry_patient='the '+patient
   training.append(dict(id=f'train-{style}-{nominal}-{j}',source=s,question=q,
        source_roles={"predicate":[s.index(nominal),s.index(nominal)+len(nominal)],
         "patient":[s.index(src_patient),s.index(src_patient)+len(src_patient)],
         "time":[s.index(date(10+si*45+vi*11+j)),s.index(date(10+si*45+vi*11+j))+len(date(10+si*45+vi*11+j))]},
        question_roles={"patient":[q.index(qry_patient),q.index(qry_patient)+len(qry_patient)],
         "predicate":[q.index(verb),q.index(verb)+len(verb)]},
        expected=date(10+si*45+vi*11+j), asserted=True,source_status='constructed-supervised'))
  # Heldout subjects/dates never appear in training.
  for j in range(4):
   patient=obj_words[(si*16+vi*4+j)%len(obj_words)]
   k=100+si*41+vi*10+j
   heldout.append(row(len(heldout),style,nominal,verb,patient,k,tag='heldout'))
   # Swap predicate for a known but different trained correspondence.
   other=list(verbs.values())[(vi+1)%len(verbs)]
   neg=row(len(negative),style,nominal,other,patient,k,False,tag='swap-predicate')
   neg['negative_class']='predicate-mismatch';negative.append(neg)
   # Confusable entity preserves predicate and date but changes participant.
   neg=row(len(negative),style,nominal,verb,patient,k,False,tag='swap-entity')
   neg['sentences']=[source(style,nominal,obj_words[(si*16+vi*4+j+1)%len(obj_words)],date(k))]
   neg['negative_class']='entity-mismatch';negative.append(neg)
   # Source asserted only as negated/unreliable claim.
   neg=row(len(negative),style,nominal,verb,patient,k,False,tag='negation')
   neg['sentences']=[f'It is not established that {source(style,nominal,patient,date(k))}']
   neg['negative_class']='negation';negative.append(neg)
   # Explicit correction revokes current date.
   neg=row(len(negative),style,nominal,verb,patient,k,False,tag='withdrawal')
   neg['sentences'].append('That statement was withdrawn.')
   neg['negative_class']='withdrawal';negative.append(neg)
   # Competing complete dates, same target. No silent selection.
   neg=row(len(negative),style,nominal,verb,patient,k,False,tag='competing')
   neg['sentences'].append(source(style,nominal,patient,date(k+1)))
   neg['negative_class']='competing';negative.append(neg)
# Unseen predicate pairs: should remain unanswered despite nominal layout match.
for j in range(8):
 patient=obj_words[(j+40)%len(obj_words)];s=source('post','decommissioning',patient,date(200+j))
 unseen.append(dict(id=f'unseen-predicate-{j}',style='post',sentences=[s],question=question('decommissioned',patient),expected=None,gold=None,negative_class='unseen-semantic-pair'))
# Record explicit experiment boundary: these are synthetically constructed,
# not natural-language independent external evaluation.
for name,rows in [('training',training),('heldout',heldout),('negatives',negative),('unseen',unseen)]:
 p=P/f'{name}_v66.json';p.write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n')
 m={"filename":p.name,"sha256":hashlib.sha256(p.read_bytes()).hexdigest(),"count":len(rows)}
 (P/f'{name}_v66.freeze.json').write_text(json.dumps(m,indent=2)+'\n')
 print(name,m)
