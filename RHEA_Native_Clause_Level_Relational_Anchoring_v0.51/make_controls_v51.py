import json
C=[]
def test(n,ss,q,a,i=0):
 C.append([n,ss if isinstance(ss,list) else [ss],q,a,[i] if a is not None else None])
for i,(a,b,place,other,year,pred,past,profession) in enumerate([
 ('Nolan Quill','Ivory Chapel','Port Azure','Dove Bay',1989,'relocate','relocated','architect'),
 ('Mira Snow','Cedar Archive','Maple Town','Rain Borough',1997,'move','moved','historian'),
 ('Elian Frost','Amber Museum','Coral City','Slate Harbor',2005,'transport','transported','physician')
]):
 s=f'The council approved the proposal when {a} {past} the collection from {other} to {place} in {year}.'
 q=f'What year did {a} {pred} the collection to {place}?'
 test(f'embedded-{i}',s,q,str(year))
 test(f'embedded-swap-{i}',s,f'What year did {place} {pred} the collection to {a}?',None)
 test(f'embedded-goal-{i}',s,f'What year did {a} {pred} the collection to {other}?',None)
 test(f'embedded-negative-{i}',s.replace(past,'did not '+pred),q,None)
 test(f'embedded-conditional-{i}',f'The council would approve the proposal if {a} {past} the collection to {place} in {year}.',q,None)
 test(f'embedded-conflict-{i}',[s,s.replace(str(year),str(year+1))],q,None)
 test(f'coordinated-time-conflict-{i}',f'{a} {past} the collection in {year} and {past} the collection in {year+1}.',f'When did {a} {pred} the collection?',None)
 test(f'coordinated-time-range-{i}',f'{a} {past} the collection in {year} and in {year+1}.',f'When did {a} {pred} the collection?',None)
 test(f'embedded-same-record-conflict-{i}',s+' '+s.replace(str(year),str(year+1)),q,None)
 test(f'embedded-history-{i}',[s,s.replace(str(year),str(year+1))],'As of sentence 1, '+q,str(year))
 test(f'embedded-duplicate-{i}',[s,s],q,str(year))
 test(f'nested-{i}',f'Rhea said “{s}”',f'According to Rhea, {q}',str(year))
 test(f'nested-leak-{i}',f'Rhea said “{s}”',q,None)
 s=f'The veteran {profession} {a} designed {b} in {year} during the reign of Owen Voss.'
 test(f'title-{i}',s,f'Who designed {b}?',a)
 test(f'typed-title-{i}',s,f'Which {profession} designed {b}?',a)
 test(f'title-swap-{i}',s,f'Who designed {a}?',None)
 test(f'type-mismatch-{i}',s,f'Which pilot designed {b}?',None)
 s=f'The outspoken {profession} {a} ({year-70}–{year}) wrote a paper.'
 test(f'life-death-{i}',s,f'When did {a} die?',str(year))
 test(f'life-birth-{i}',s,f'When was {a} born?',str(year-70))
 test(f'life-entity-{i}',s,f'When did Owen Voss die?',None)
 test(f'life-nonhuman-{i}',f'The building {b} ({year-70}–{year}) housed a collection.',f'When did {b} die?',None)
 test(f'count-{i}',f'As of August {year}, {place} had {i+14} clinics, {i+31} libraries and {i+72} schools.',f'By August {year} how many libraries did {place} have?',str(i+31))
 test(f'count-unrelated-late-{i}',[f'As of August {year}, {place} had {i+31} libraries.',f'{place} has about 300 teachers.'],f'By August {year} how many libraries did {place} have?',str(i+31))
 test(f'count-related-late-{i}',[f'As of August {year}, {place} had {i+31} libraries.',f'{place} did not have {i+31} libraries.'],f'By August {year} how many libraries did {place} have?',None)
 test(f'count-unit-{i}',f'As of August {year}, {place} had {i+14} clinics, {i+31} libraries and {i+72} schools.',f'By August {year} how many stadiums did {place} have?',None)
 test(f'count-time-{i}',f'As of August {year}, {place} had {i+14} clinics, {i+31} libraries and {i+72} schools.',f'By August {year+1} how many libraries did {place} have?',None)
 test(f'relative-{i}',f'{a}, who designed {b} in {year}, lives in {place}.',f'Who designed {b}?',a)
 test(f'relative-wrong-{i}',f'{a}, who designed {b} in {year}, lives in {place}.',f'Who designed {place}?',None)
 test(f'means-{i}',f'Through thermal recovery, {a} heated the chamber.',f'How did {a} heat the chamber?','thermal recovery')
 test(f'cause-{i}',f'Due to high demand, {a} opened the hall.',f'Why did {a} open the hall?','Due to high demand')
 test(f'cause-swap-{i}',f'Due to high demand, {a} opened the hall.',f'Why did {a} close the hall?',None)
 test(f'copula-{i}',f'However, algae is the primary food of {b}.',f'What is the primary food of {b}?','algae')
 test(f'copula-negative-{i}',f'However, algae is not the primary food of {b}.',f'What is the primary food of {b}?',None)
 test(f'copula-conflict-{i}',[f'However, algae is the primary food of {b}.',f'However, plankton is the primary food of {b}.'],f'What is the primary food of {b}?',None)
json.dump(C,open('clause_cases_v51.json','w'),indent=2)
print(len(C))
