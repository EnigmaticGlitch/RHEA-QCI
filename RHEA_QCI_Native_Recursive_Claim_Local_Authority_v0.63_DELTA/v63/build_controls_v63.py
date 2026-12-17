"""Paired constructed development cases; unrelated entity/date, revisions and scope."""
import json
from pathlib import Path
P=Path(__file__).resolve().parent
rows=[]
def add(f,ss,q,a=None,i=None):
 rows.append(dict(id=f'{f}-{len(rows):03}',family=f,sentences=ss,question=q,expected=a,gold=i,prompt=None))
for entity,other,action,part,year,new in [
 ('Juniper Hall','Linden Hall','open','opened','1947','1953'),
 ('Harbor Museum','Pine Museum','close','closed','1981','1985'),
 ('Aster Bridge','Spruce Bridge','collapse','collapsed','1921','1928'),
 ('Cobalt Archive','Quartz Archive','relocate','relocated','1970','1979')]:
 s=f'{entity} {part} in {year}.'; q=f'When did {entity} {action}?'
 add('plain',[s],q,year,0)
 add('unrelated-correction',[s,f'The {action}ing year of {other} was corrected from {year} to {new}.'],q,year,0)
 add('targeted-correction',[s,f'The {action}ing year of {entity} was corrected from {year} to {new}.'],q,new,1)
 add('single-revision',[s,f'Read {year} as {new}.'],q,new,1)
 add('ambiguous-revision',[s,f'{other} {part} in {year}.',f'Read {year} as {new}.'],q)
 add('global-withdrawal',[s,'Correction: all dates in the preceding passage were wrong; the correct dates are unknown.'],q)
 add('deictic-withdrawal',[s,'That year was wrong.'],q)
 add('independent-negative',[s,f'{other} was not opened in {new}.'],q,year,0)
 add('distinct-date',[s,f'{other} {part} in {new}.'],q,year,0)
 add('competing-date',[s,f'{entity} {part} in {new}.'],q)
 add('exact-role-negative',[s],f'When did {other} {action}?')
 add('joined-claim',[s[:-1]+f', but the {other} was not opened until {new}.'],q,year,0)
 add('conditional-joined',[f'If {entity} {part} in {year}, but the {other} was not opened until {new}.'],q)
 add('same-record-revocation',[s+' That assertion is fictional.'],q)
 add('quoted',[f'A note reads “{s}”'],q)
 add('date-projection',[s],f'In what year did {entity} {action}?',year,0)
 # Date precision is not inferred from a bare year.
 add('day-projection',[s],f'On what date did {entity} {action}?')
# Add clauses whose complete source and question correspond to authenticated layouts.
for a,b,p,part,y,z in [('Elder Council','Meadow Council','restore','restored','1944','1967'),('Lake Trust','Birch Trust','repair','repaired','1952','1962'),('Violet Guild','Marsh Guild','paint','painted','1982','1998')]:
 s=f'In {y}, {a} had {part} the eastern gallery'
 q=f'When did {a} {p} the eastern gallery?'
 add('complete-first-clause',[s+f', but the northern tower was not restored until {z}.'],q,y,0)
 add('complete-independent-record',[s+'.',f'{b} did not {p} the western gallery in {z}.'],q,y,0)
 add('related-negation',[s+'.',f'{a} did not {p} the eastern gallery in {y}.'],q)
 add('dependent-quotation',[f'The rehearsal script contains: {s}.'],q)
 add('explicit-competing',[s+f'; {a} had {part} the eastern gallery in {z}.'],q)
 add('same-date-distinct',[s+'.',f'In {y}, {b} had {part} the western gallery.'],q,y,0)
 add('year-query',[s+'.'],q.replace('When','In what year'),y,0)
# Use a correct morphological nominal (opening, closing, collapsing, relocating).
for r in rows:
 r['sentences']=[s.replace('closeing','closing').replace('collapseing','collapsing').replace('relocateing','relocating') for s in r['sentences']]
(P/'controls_v63.json').write_text(json.dumps(rows,indent=2)+'\n')
print(len(rows))
