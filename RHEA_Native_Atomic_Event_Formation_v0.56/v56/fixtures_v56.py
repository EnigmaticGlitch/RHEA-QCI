"""Controlled contrastive structural cases, separate seed and evaluation entities."""
import json,pathlib
P=pathlib.Path(__file__).resolve().parent
def create(names,seed):
 out=[]
 for i,(a,b,c,d,v,past,w,wp,prof) in enumerate(names):
  y=str(1930+i*11+(0 if seed else 2));z=str(int(y)+3)
  def add(k,s,q,x=None,g=0):
   ss=[s] if isinstance(s,str) else s
   out.append(dict(id=f'{"seed" if seed else "test"}-{i}-{k}',sentences=ss,question=q,accepted=[[x,g]] if x else [],origin='controlled-seed' if seed else 'controlled',family=k))
  subj=f'{a} and {b}'
  obj=f'the {c} and the {d}'
  s=f'{subj} {past} the {c} in {y}.'
  add('joint-actor',s,f'When did {subj} {v} the {c}?',y)
  add('joint-passive-query',s,f'When was the {c} {past} by {subj}?',y)
  add('no-distribution',s,f'When did {a} alone {v} the {c}?')
  add('joint-swap',s,f'When did the {c} {v} {subj}?')
  s=f'{a} {past} {obj} in {y}.'
  add('joint-patient',s,f'When did {a} {v} {obj}?',y)
  add('patient-unmentioned',s,f'When did {a} {v} the auditorium?')
  s=f'{obj} were {past} by {a} in {y}.'
  add('passive-joint',s,f'When were {obj} {past} by {a}?',y)
  add('cross-voice-joint',s,f'When did {a} {v} {obj}?',y)
  s=f'{a}, a {prof}, {past} the {c} in {y}.'
  add('apposition-active',s,f'When did {a} {v} the {c}?',y)
  add('apposition-active-passive-query',s,f'When was the {c} {past} by {a}?',y)
  add('apposition-wrong-role',s,f'When did the {prof} {v} {a}?')
  s=f'The {c}, a historic building, was {past} by {a} in {y}.'
  add('apposition-passive',s,f'When was the {c} {past} by {a}?',y)
  add('apposition-passive-active-query',s,f'When did {a} {v} the {c}?',y)
  s=f'{a} {past} the {c} in {y}; but {b} {wp} the {d} in {z}.'
  add('delimiter-first',s,f'When did {a} {v} the {c}?',y)
  add('delimiter-second',s,f'When did {b} {w} the {d}?',z)
  add('delimiter-swapped',s,f'When did {a} {w} the {d}?')
  add('guard-envelope','If '+s,f'When did {a} {v} the {c}?')
  add('range-not-point',f'{a} {past} the {c} in {y}–{z}.',f'In what year did {a} {v} the {c}?')
  add('hard-block',f'{a} {past} the {c} in {y}; various administrative matters, with no further details.',f'When did {a} {v} the {c}?',y)
  add('hard-block-passive-query',f'{a} {past} the {c} in {y}; various administrative matters, with no further details.',f'When was the {c} {past} by {a}?',y)
  add('hard-block-related',f'{a} {past} the {c} in {y}; {a} did not {v} the {c}.',f'When did {a} {v} the {c}?')
  add('hard-block-quoted',f'Mira said “{a} {past} the {c} in {y}; various administrative matters, with no further details.”',f'When did {a} {v} the {c}?')
  s=f'{a} was {past} by {b} in {y}; various administrative matters, with no further details.'
  add('hard-block-passive',s,f'When was {a} {past} by {b}?',y)
  add('hard-block-cross-voice',s,f'When did {b} {v} {a}?',y)
  add('nested-typed',f'Mira said “{subj} {past} the {c} in {y}.”',f'According to Mira, when did {subj} {v} the {c}?',y)
  add('nested-typed-leak',f'Mira said “{subj} {past} the {c} in {y}.”',f'When did {subj} {v} the {c}?')
  add('late-contradiction',[f'{subj} {past} the {c} in {y}.',f'{subj} {past} the {c} in {z}.'],f'When did {subj} {v} the {c}?')
  add('historical-before-contradiction',[f'{subj} {past} the {c} in {y}.',f'{subj} {past} the {c} in {z}.'],f'As of sentence 1, when did {subj} {v} the {c}?',y)
  add('negated-joint',f'{subj} did not {v} the {c} in {y}.',f'When did {subj} {v} the {c}?')
  add('nominal-vs-event',f'{a} {past} the {c} and {b} {wp} the {d} in {z}.',f'When did {a} {v} the {c}?')
  add('nested-qualifier-guard',f'{a}, a {prof}, may have {past} the {c} in {y}.',f'When did {a} {v} the {c}?')
 return out
seed=[('Alden Roe','Bina Vale','museum','archive','build','built','open','opened','historian'),('Caro Wen','Dena Linn','gallery','library','repair','repaired','visit','visited','engineer'),('Eren Voss','Fina Moss','lab','workshop','design','designed','inspect','inspected','architect'),('Galen Oren','Hela Venn','center','hall','establish','established','close','closed','scientist')]
test=[('Iona Pell','Jori Dell','observatory','college','construct','constructed','launch','launched','architect'),('Kara West','Lio Renn','station','theater','restore','restored','acquire','acquired','scientist'),('Mara Dean','Neri Sol','institute','school','found','founded','rename','renamed','historian'),('Ona Fox','Piri Hall','garden','depot','visit','visited','repair','repaired','engineer'),('Quin Daro','Ria Thorne','bridge','tower','inspect','inspected','build','built','architect')]
if __name__=='__main__':
 for n,x in [('seed_v56.json',create(seed,True)),('controls_v56.json',create(test,False))]:
  (P/n).write_text(json.dumps(x,indent=2));print(n,len(x),sum(bool(r['accepted']) for r in x))
