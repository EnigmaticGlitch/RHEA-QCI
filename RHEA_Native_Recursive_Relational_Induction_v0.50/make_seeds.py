import json
S=[];C=[]
def seed(s,q,a):
 S.append(dict(id='seed50-'+str(len(S)),title='synthetic-r50',sentences=[s],question=q,accepted=[[a,0]] if a else []))
def test(n,s,q,a):
 C.append([n,[s] if isinstance(s,str) else s,q,a,[0] if a else None])
for i,(person,obj,base,past) in enumerate([
 ('Maya Hart','Alder Gallery','design','designed'),('Nora Venn','Juniper Tower','paint','painted'),('Ravi Shah','Copper Vessel','invent','invented'),('Lucia Bell','Azure Pavilion','build','built'),('Ilya Moss','Pearl Hall','decorate','decorated'),('Tara Finn','Lime Theatre','restore','restored')]):
 y=1971+i
 for s in (f'{person} {past} {obj}.',f'{obj} was {past} by {person}.',f'{obj}, {past} by {person}, attracted visitors.',f'{person} {past} {obj} in {y}.'):
  seed(s,f'Who {past} {obj}?',person);seed(s,f'Who {past} {person}?',None)
 for s in (f'{person} {past} {obj}.',f'{obj} was {past} by {person}.',f'{person} {past} {obj} in {y}.',f'In {y}, {person} {past} {obj}.'):
  seed(s,f'What did {person} {base}?',obj)
 for s in (f'{obj} was {past} in {y}.',f'In {y}, {obj} was {past}.',f'{person} {past} {obj} in {y}.',f'In {y}, {person} {past} {obj}.'):
  seed(s,f'When was {obj} {past}?',str(y))
 for s in (f'{person} {past} {obj} in {y}.',f'In {y}, {person} {past} {obj}.'):
  seed(s,f'When did {person} {base} {obj}?',str(y))
 seed(f'{person} planned to {base} {obj}.',f'What did {person} {base}?',None)
 seed(f'There are {i+3} clinics in Province {i}.',f'How many clinics are in Province {i}?',str(i+3))
 seed(f'In Province {i}, there are {i+3} clinics.',f'How many clinics are in Province {i}?',str(i+3))
 seed(f'{obj}, the oldest theatre in Province {i}, attracts visitors.',f'What is the oldest theatre in Province {i}?',obj)
 seed(f'{obj} is the oldest theatre in Province {i}.',f'What is the oldest theatre in Province {i}?',obj)
 seed(f'The oldest theatre in Province {i} is {obj}.',f'What is the oldest theatre in Province {i}?',obj)
 seed(f'{obj}, also known as Site {i}, attracts visitors.',f'What is {obj} known as?',f'Site {i}')
 seed(f'{obj} is known as Site {i}.',f'What is {obj} known as?',f'Site {i}')
 seed(f'{person} wrote a document {i}.',f'What document did {person} write?',f'a document {i}')
for i,(person,obj,base,past) in enumerate([
 ('Maya Hart','Alder Gallery','design','designed'),('Nora Venn','Juniper Tower','paint','painted'),('Ravi Shah','Copper Vessel','invent','invented'),('Lucia Bell','Azure Pavilion','build','built'),('Ilya Moss','Pearl Hall','decorate','decorated'),('Tara Finn','Lime Theatre','restore','restored')]):
 y=1971+i
 seed(f'{obj} was {past} by {person} in {y}.',f'When was {obj} {past}?',str(y))
 seed(f'{obj} was {past} by {person} in {y}.',f'Who {past} {obj}?',person)
 seed(f'{obj}, {past} in {y}, attracts visitors.',f'When was {obj} {past}?',str(y))
 place=['Moon Harbor','Lake Haven','Blue City','Cedar Town','Pine Ridge','Moss Valley'][i]
 seed(f'{obj} is situated in {place}.',f'Where is {obj}?',place)
 seed(f'{obj} is in {place}.',f'Where is {obj}?',place)
 seed(f'{obj} is situated in {place}.',f'Where is {obj} situated?',place)
 seed(f'{obj} is a civic centre of Province {i}.',f'What is {obj}?',f'a civic centre of Province {i}')
 seed(f"{obj}'s capacity is {i+10}.",f'What is the capacity of {obj}?',str(i+10))
 seed(f'The capacity of {obj} is {i+10}.',f'What is the capacity of {obj}?',str(i+10))
 seed(f'{obj} has a capacity of {i+10}.',f'What is the capacity of {obj}?',str(i+10))
# Transfer tests distinct verbs, participants, and surface forms.
for i,(person,obj,base,past) in enumerate([('Celia Reed','Marble Bridge','repair','repaired'),('Otto Hsu','Indigo Statue','sculpt','sculpted'),('Emil Frost','Cobalt Archive','buy','bought')]):
 y=1988+i
 test(f'apposition-{i}',f'{obj}, {past} by {person}, attracted visitors.',f'Who {past} {obj}?',person)
 test(f'passive-{i}',f'{obj} was {past} by {person}.',f'Who {past} {obj}?',person)
 test(f'date-front-{i}',f'In {y}, {obj} was {past}.',f'When was {obj} {past}?',str(y))
 test(f'object-front-{i}',f'In {y}, {person} {past} {obj}.',f'What did {person} {base}?',obj)
 test(f'swap-{i}',f'{obj} was {past} by {person}.',f'Who {past} {person}?',None)
 test(f'modal-{i}',f'{obj} was planned to be {past} by {person}.',f'Who {past} {obj}?',None)
 test(f'conflict-{i}',[f'{obj}, {past} by {person}, attracted visitors.',f'{obj} was {past} by Iris Voss.'],f'Who {past} {obj}?',None)
 test(f'late-veto-{i}',[f'{obj}, {past} by {person}, attracted visitors.',f'{obj} was not {past} by {person}.'],f'Who {past} {obj}?',None)
 test(f'quote-leak-{i}',f'Nolan said “{obj}, {past} by {person}, attracted visitors.”',f'Who {past} {obj}?',None)
 test(f'quote-owned-{i}',f'Nolan said “{obj}, {past} by {person}, attracted visitors.”',f'According to Nolan, who {past} {obj}?',person)
 test(f'historical-{i}',[f'{obj}, {past} by {person}, attracted visitors.',f'{obj} was {past} by Iris Voss.'],f'As of sentence 1, who {past} {obj}?',person)
 test(f'count-{i}',f'In Province X{i}, there are {i+9} archives.',f'How many archives are in Province X{i}?',str(i+9))
 test(f'wrong-count-{i}',f'In Province X{i}, there are {i+9} archives.',f'How many theatres are in Province X{i}?',None)
 test(f'descriptor-{i}',f'{obj}, the oldest archive in Province X{i}, attracts visitors.',f'What is the oldest archive in Province X{i}?',obj)
 test(f'label-{i}',f'{obj}, also known as Landmark X{i}, attracts visitors.',f'What is {obj} known as?',f'Landmark X{i}')
test('irregular-found-swap','Harold Vale founded the Abbey.','Who found the Abbey?',None)
test('irregular-find-swap','Harold Vale found the Abbey.','What did Harold Vale found?',None)
test('present-date','In 1980, Cobalt Archive is in Moon Harbor.','Where is Cobalt Archive?',None)
test('apposition-veto',['Cobalt Archive, sculpted by Emil Frost, attracted visitors.','Cobalt Archive, sculpted by Iris Voss, attracted visitors.'],'Who sculpted Cobalt Archive?',None)
test('apposition-veto-negative',['Cobalt Archive, sculpted by Emil Frost, attracted visitors.','Cobalt Archive was not sculpted by Emil Frost.'],'Who sculpted Cobalt Archive?',None)
test('apposition-duplicate',['Cobalt Archive, sculpted by Emil Frost, attracted visitors.','Cobalt Archive, sculpted by Emil Frost, attracted visitors.'],'Who sculpted Cobalt Archive?','Emil Frost')
for i,(person,entity,verb) in enumerate([
 ('Timo Shaw','Silver Museum','designed'),('Lara Noor','Poppy Museum','restored'),('Vera Song','Red Museum','painted'),
 ('Eli Mori','Blue Museum','built'),('Mira Ko','Rose Museum','invented'),('Felix Lin','Gold Museum','decorated')]):
 year=1920+i
 ss=[f'{entity} opened in {year}.',f'{entity}, {verb} by {person}, attracted visitors.']
 S.append(dict(id='seed50-'+str(len(S)),title='synthetic-r50',sentences=ss,question=f'Who {verb} the museum that opened in {year}?',accepted=[[person,1]]))
test('join-transfer',['Slate Theatre opened in 1991.','Slate Theatre, repaired by Quinn Lake, attracted visitors.'],'Who repaired the theatre that opened in 1991?','Quinn Lake')
C[-1][-1]=[1]
test('join-wrong-date',['Slate Theatre opened in 1991.','Slate Theatre, repaired by Quinn Lake, attracted visitors.'],'Who repaired the theatre that opened in 1992?',None)
test('join-ambiguous',['Slate Theatre opened in 1991.','Slate Theatre, repaired by Quinn Lake, attracted visitors.','Copper Theatre opened in 1991.'],'Who repaired the theatre that opened in 1991?',None)
test('join-cross-scope',['Slate Theatre opened in 1991.','Nolan said “Slate Theatre, repaired by Quinn Lake, attracted visitors.”'],'Who repaired the theatre that opened in 1991?',None)
test('join-late-denial',['Slate Theatre opened in 1991.','Slate Theatre, repaired by Quinn Lake, attracted visitors.','Slate Theatre did not open in 1991.'],'Who repaired the theatre that opened in 1991?',None)
test('join-historical',['Slate Theatre opened in 1991.','Slate Theatre, repaired by Quinn Lake, attracted visitors.','Copper Theatre opened in 1991.'],'As of sentence 2, Who repaired the theatre that opened in 1991?','Quinn Lake')
C[-1][-1]=[1]
json.dump(S,open('relational_seed_v50.json','w'),indent=2)
json.dump(C,open('relational_cases_v50.json','w'),indent=2)
print(len(S),len(C))
