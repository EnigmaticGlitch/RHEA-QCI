"""Reproducible, explicitly supervised constructed training/development data.

These are not human-authored natural-prose holdouts. Separate entity, predicate
and date values are used for development. No prospective fixture is read.
"""
from pathlib import Path
import re,json,hashlib
P=Path(__file__).resolve().parent
STRUCTURES=[
 ('active','{actor} {predicate} {patient} in {time}.','active'),
 ('active-had','{actor} had {predicate} {patient} in {time}.','active'),
 ('active-official','{actor} officially {predicate} {patient} in {time}.','active'),
 ('active-initial','{actor} initially {predicate} {patient} in {time}.','active'),
 ('active-year','{actor} {predicate} {patient} in the year {time}.','active'),
 ('active-during','{actor} {predicate} {patient} during {time}.','active'),
 ('front-in','In {time}, {actor} {predicate} {patient}.','active'),
 ('front-during','During {time}, {actor} {predicate} {patient}.','active'),
 ('front-had','In {time}, {actor} had {predicate} {patient}.','active'),
 ('passive-by','{patient} was {predicate} by {actor} in {time}.','by'),
 ('passive-by-had','{patient} had been {predicate} by {actor} in {time}.','by'),
 ('passive-by-official','{patient} was officially {predicate} by {actor} in {time}.','by'),
 ('passive','{patient} was {predicate} in {time}.','passive'),
 ('passive-front','In {time}, {patient} was {predicate}.','passive'),
 ('passive-had','{patient} had been {predicate} in {time}.','passive'),
 ('passive-ultimate','{patient} was ultimately {predicate} in {time}.','passive'),
 ('intransitive','{actor} {predicate} in {time}.','intransitive'),
 ('intransitive-had','{actor} had {predicate} in {time}.','intransitive'),
 ('active-on','{actor} {predicate} {patient} on {time}.','active'),
 ('front-on','On {time}, {actor} {predicate} {patient}.','active'),
 ('passive-by-on','{patient} was {predicate} by {actor} on {time}.','by'),
 ('passive-on','{patient} was {predicate} on {time}.','passive'),
]
QUERIES=dict(active='When did {actor} {predicate} {patient}?',by='When was {patient} {predicate} by {actor}?',
 passive='When was {patient} {predicate}?',intransitive='When did {actor} {predicate}?')
TRAIN=[('Aster Civic Trust','the east gallery','restored','restore','1931'),
 ('Kiva Works Council','the river archive','renovated','renovate','1942'),
 ('Linden Research Society','the stone observatory','refurbished','refurbish','1953')]
DEV=[('Cobalt Cultural Board','the western conservatory','repainted','repaint','1964'),
 ('Pine Valley Institute','the maritime auditorium','redecorated','redecorate','1975')]

def render(template,values):
    out='';spans={};i=0
    for m in re.finditer(r'\{(\w+)\}',template):
        out+=template[i:m.start()];role=m[1];start=len(out);out+=values[role]
        spans[role]=[start,len(out)];i=m.end()
    return out+template[i:],spans

def pair(template,kind,vals):
    actor,patient,past,base,date=vals
    if kind=='intransitive':
        mapping={'restore':('arrived','arrive'),'renovate':('docked','dock'),'refurbish':('returned','return'),
                 'repaint':('landed','land'),'redecorate':('departed','depart')}
        past,base=mapping[base]
    source,sr=render(template,dict(actor=actor,patient=patient,predicate=past,time=date))
    question,qr=render(QUERIES[kind],dict(actor=actor,patient=patient,predicate=past if kind in ('by','passive') else base))
    return source,sr,question,qr,past,base

def main():
    training=[];dev=[];negative_training=[]
    def case(id,family,ss,q,expected,gold):
        dev.append(dict(id=id,family=family,sentences=ss,question=q,expected=expected,gold=[gold] if gold is not None else None,
          accepted=[[expected,gold]] if expected is not None else [],origin='constructed_development'))
    for label,template,kind in STRUCTURES:
        for j,vals in enumerate(TRAIN):
            if label.endswith('-on'):vals=(*vals[:4],['March 4, 1931','June 8, 1942','October 12, 1953'][j])
            source,sr,q,qr,_,_=pair(template,kind,vals)
            training.append(dict(id=f'train-{label}-{j}',source=source,question=q,source_roles=sr,question_roles=qr,
              projection='time',asserted=True,scope='plain',origin='constructed_supervised',construction=label))
            actor,patient,_,_,_=vals
            negq=q.replace(patient if kind=='passive' else actor,'the unsupported depot')
            negative_training.append(dict(id=f'negative-{label}-{j}-entity',sentences=[source],question=negq,expected=None))
            if kind in ('active','by'):
                swapped=q.replace(actor,'__ACTOR__').replace(patient,actor).replace('__ACTOR__',patient)
                negative_training.append(dict(id=f'negative-{label}-{j}-role',sentences=[source],question=swapped,expected=None))
        for j,vals in enumerate(DEV):
            if label.endswith('-on'):vals=(*vals[:4],['April 6, 1964','August 9, 1975'][j])
            s,sr,q,qr,past,base=pair(template,kind,vals);actor,patient,_,_,date=vals
            case(f'{label}-positive-{j}',label+'-positive',[s],q,date,0)
        vals=DEV[0]
        if label.endswith('-on'):vals=(*vals[:4],'April 6, 1964')
        s,sr,q,qr,past,base=pair(template,kind,vals);actor,patient,_,_,date=vals
        if kind in ('active','by'):
            swapq=QUERIES[kind].format(actor=patient,patient=actor,predicate=past if kind=='by' else base)
        elif kind=='passive':swapq=f'When did {actor} {base} {patient}?'
        else:swapq=q.replace(actor,patient)
        case(label+'-role',label+'-role',[s],swapq,None,None)
        entity=patient if kind=='passive' else actor
        case(label+'-entity',label+'-entity',[s],q.replace(entity,'the northern depot'),None,None)
        verb=past if kind in ('by','passive') else base
        case(label+'-predicate',label+'-predicate',[s],q.replace(verb,'demolished' if kind in ('by','passive') else 'demolish'),None,None)
        # Minimal polarity mutation preserves an explicit finite clause.
        neg=s[:sr['predicate'][0]]+'never '+s[sr['predicate'][0]:]
        case(label+'-negative',label+'-negative',[neg],q,None,None)
        case(label+'-report',label+'-report',['An observer claimed “'+s+'”'],q,None,None)
        case(label+'-condition',label+'-condition',['If '+s.rstrip('.')+', the records require revision.'],q,None,None)
        case(label+'-correction',label+'-correction',[s,'That date was wrong.'],q,None,None)
        case(label+'-conflict',label+'-conflict',[s,s.replace(date,'1986')],q,None,None)
        case(label+'-distractor',label+'-distractor',['The Juniper Team inspected the lower depot in 1922.',s],q,date,1)
        # A trailing explicit nonoccurrence is deliberately one source record.
        case(label+'-trailing-veto',label+'-trailing-veto',[s.rstrip('.')+' was only a proposed event, and it never happened.'],q,None,None)
    for c in dev:
        if c['family'].startswith('active-year') and c['expected'] is not None:
            c['accepted'].append(['the year '+c['expected'],c['gold'][0]])
            c['label_note']='Also accept source-explicit year phrase; initial strict-span pilot counted this as a format mismatch.'
    for name,obj in [('training_v62.json',training),('negative_training_v62.json',negative_training),('development_v62.json',dev)]:
        data=json.dumps(obj,indent=2,ensure_ascii=False).encode();(P/name).write_bytes(data)
        (P/(name+'.sha256')).write_text(hashlib.sha256(data).hexdigest()+'\n')
    print(json.dumps(dict(training=len(training),development=len(dev),structures=len(STRUCTURES),positives=sum(x['expected'] is not None for x in dev))))
if __name__=='__main__':main()
