"""Reproducible controlled v60 development cases; NOT an independent holdout."""
from __future__ import annotations
import json,pathlib
P=pathlib.Path(__file__).resolve().parent
ACTORS=['the Aster Society','the Kiva Trust','the Lumen Institute','the Boreal Archive','the Cairn Collective','the Cedar Institute']
OBJECTS=['the vault','the gallery','the archive','the workshop','the observatory','the bridge']
YEARS=['1946','1951','1932','1980','2007','1883']
forms=[('restore','restoration'),('construct','construction'),('establish','establishment'),('discover','discovery'),('approve','approval'),('launch','launch')]
rows=[]
def case(group,ss,q,expected):
    if isinstance(ss,str):ss=[ss]
    rows.append(dict(id=f'v60-{len(rows):03d}',group=group,origin='v60-controlled-development',sentences=ss,question=q,accepted=[[expected,len(ss)-1]] if expected else []))
for actor,patient,year,(verb,noun) in zip(ACTORS,OBJECTS,YEARS,forms):
    proper=' '.join(x[:1].upper()+x[1:] if x not in {'the'} else x for x in actor.split())
    aliases=['AS','KT','LI','BA','CC','CI']
    acronym=aliases[ACTORS.index(actor)]
    question=f'When did {actor} {verb} {patient}?'
    case('possessive-event',f"{proper}'s {noun} of {patient} occurred in {year}.",question,year)
    case('fronted-time',f"In {year}, {proper}'s {noun} of {patient} took place.",question,year)
    case('by-actor',f'The {noun} of {patient} by {proper} took place in {year}.',question,year)
    case('passive-query',f'The {noun} of {patient} by {proper} took place in {year}.',f'When was {patient} {verb + ("d" if verb.endswith("e") else "ed")} by {actor}?',year)
    case('parenthetical-alias',[f'{proper} ({acronym}) maintained a public hall.',f"{acronym}'s {noun} of {patient} occurred in {year}."],question,year)
    case('named-alias',[f'{proper}, also called Kito Foundation, maintained a public hall.',f"Kito Foundation's {noun} of {patient} occurred in {year}."],question,year)
    case('wrong-actor',f"{proper}'s {noun} of {patient} occurred in {year}.",f'When did the Ebon Council {verb} {patient}?',None)
    case('wrong-patient',f"{proper}'s {noun} of {patient} occurred in {year}.",f'When did {actor} {verb} the unrelated garden?',None)
    case('no-alias',[f'{proper} maintained a public hall.',f"{acronym}'s {noun} of {patient} occurred in {year}."],question,None)
    case('negative',f"{proper}'s {noun} of {patient} did not occur in {year}.",question,None)
    case('planned',f"{proper}'s planned {noun} of {patient} was scheduled in {year}.",question,None)
    case('ambiguous-date',f"{proper}'s {noun} of {patient} occurred in {year} and in 2021.",question,None)
    case('misdated-sibling',[f"{proper}'s {noun} of {patient} occurred in {year}.",f"{proper}'s {noun} of {patient} occurred in 2021."],question,None)
    case('quoted',f'An editor said "{proper}\'s {noun} of {patient} occurred in {year}."',question,None)
    case('hypothetical',f"If {proper}'s {noun} of {patient} occurred in {year}, the council would approve.",question,None)
    case('proposed-not-actual',f"{proper}'s {noun} of {patient} was proposed in {year}.",question,None)
    case('cancelled-not-actual',f"{proper}'s {noun} of {patient} was cancelled in {year}.",question,None)
    case('announced-not-actual',f"The editor announced {proper}'s {noun} of {patient} in {year}.",question,None)
    case('discussed-not-actual',f"The editor discussed {proper}'s {noun} of {patient} in {year}.",question,None)
    case('funded-not-actual',f"{proper}'s {noun} of {patient} was funded in {year}.",question,None)
    case('started-not-completed',f"{proper}'s {noun} of {patient} began in {year}.",question,None)
    case('alias-conflict',[f'{proper} ({acronym}) maintained a hall.',f'The Ebon Council ({acronym}) operated another hall.',f"{acronym}'s {noun} of {patient} occurred in {year}."],question,None)
    case('date-correction',[f"{proper}'s {noun} of {patient} occurred in {year}.",'That date was wrong.'],question,None)
    case('negation-across-clauses',[f"{proper}'s {noun} of {patient} occurred in {year}.",f"{proper} did not {verb} {patient} in {year}."],question,None)
    case('presupposition',f"{proper}'s {noun} of {patient} might occur in {year}.",question,None)
case('cross-entity-negative', ['The Aster Society (AS) maintained a hall.',"AS's restoration of the vault occurred in 1946."], 'When did the Kiva Trust restore the vault?',None)
case('context-quote', ['The Aster Society (AS) maintained a hall.',"Mara said, 'AS's restoration of the vault occurred in 1946.'"], 'When did the Aster Society restore the vault?',None)
# Overt relative-clause referent ownership: a typed third method.
case('relative-explicit','The bridge, which was restored in 1946, remains in service.', 'When was the bridge restored?', '1946')
case('relative-time','The museum, which was opened in July 1962, now runs events.', 'When was the museum opened?', 'July 1962')
case('relative-intro',['The hall was expanded in 1931.', 'The bridge, which was restored in 1946, remains in service.'], 'When was the bridge restored?', '1946')
case('relative-preposition','Policy disputes led to a suspension by FIFA which was lifted in March 2007.', 'When was the suspension by FIFA lifted?', 'March 2007')
case('relative-swapped-patient','The bridge, which was restored in 1946, remains in service.', 'When was the unrelated hall restored?', None)
case('relative-swapped-predicate','The bridge, which was restored in 1946, remains in service.', 'When was the bridge demolished?', None)
case('relative-two-dates','The bridge, which was restored in 1946 and damaged in 1952, remains in service.', 'When was the bridge restored?', None)
case('relative-noncompositional','The old bridge, which was restored in 1946, remains in service.', 'When was the bridge restored?', None)
case('relative-ambiguous-antecedent','The hall and the bridge, which was restored in 1946, remain in service.', 'When was the bridge restored?', None)
case('relative-conditional','If the bridge, which was restored in 1946, reopens, the council will celebrate.', 'When was the bridge restored?', None)
case('relative-quoted','Mara said \"the bridge, which was restored in 1946, is beautiful.\"', 'When was the bridge restored?', None)
case('relative-negative','The bridge, which was not restored in 1946, remains in service.', 'When was the bridge restored?', None)
case('relative-other-date-in-sentence','The meeting in 1944 honored the bridge, which was restored in 1946.', 'When was the bridge restored?', None)
case('relative-correction',['The bridge, which was restored in 1946, remains in service.', 'That date was wrong.'], 'When was the bridge restored?', None)
(P/'controlled_v60.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False))
print(len(rows))
if __name__=='__main__':pass
