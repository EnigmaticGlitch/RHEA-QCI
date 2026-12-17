import json
from pathlib import Path
P=Path(__file__).resolve().parent
s='In 1941, The Fern Society had restored the western gallery.'
q='When did The Fern Society restore the western gallery?'
rows=[]
def add(n,ss,q0=q,a=None,i=None):
 rows.append(dict(id=n,family='dependency-stress',sentences=ss,question=q0,expected=a,gold=i,prompt=None))
add('global-scope',[s,'Correction: all years in the preceding passage were incorrect.'])
add('global-before',['All dates in the preceding passage were wrong.',s],a='1941',i=1)
add('quoted-global',[s,'Dana said “All dates in the preceding passage were wrong.”'],a='1941',i=0)
add('unknown-correction',[s,'That statement was withdrawn.'])
add('revision-with-conflict',[s,'Read 1941 as 1948.','The Fern Society restored the western gallery in 1956.'])
add('revision-other-date',[s,'Read 1943 as 1948.'],a='1941',i=0)
add('two-revisions',[s,'Read 1941 as 1948.','Read 1948 as 1956.'],a='1956',i=2)
add('hypothetical',[f'If {s[:-1]}, but the eastern gallery was not repaired until 1951, the archive would be open.'])
add('attributed',[f'A report claimed that {s[:-1]}, but the eastern gallery was not repaired until 1951.'])
add('dependent-tail',[s[:-1]+', but only in a fictional story.'])
add('unknown-sibling',[s[:-1]+', but nobody knows whether this occurred.'])
add('negated-sibling',[s[:-1]+', but that date was incorrect.'])
add('two-claims',[s[:-1]+', and The Moss Guild restored the eastern gallery in 1951.'],a='1941',i=0)
add('same-actor-other-patient',[s[:-1]+', but The Fern Society had restored the eastern gallery in 1951.'],a='1941',i=0)
add('all-dates-same-entity-other-event',[s,'The Fern Society had demolished the eastern gallery in 1941.'],a='1941',i=0)
add('role-swap-joined',[s[:-1]+'; The Moss Guild repaired the eastern gallery in 1951.'],'When did the western gallery restore The Fern Society?')
add('unsupported-specificity',[s],'On what date did The Fern Society restore the western gallery?')
add('complete-day',['On October 2, 1941, The Fern Society restored the western gallery.'],'On what date did The Fern Society restore the western gallery?','October 2, 1941',0)
add('month-year',['In October 1941, The Fern Society had restored the western gallery.'],'On what date did The Fern Society restore the western gallery?')
sc='Oak Pavilion opened in 1907.'
qc='When did Oak Pavilion open?'
add('named-target',[sc,'The opening year of Oak Pavilion was corrected from 1907 to 1908.'],qc,'1908',1)
add('named-other',[sc,'The opening year of Elm Pavilion was corrected from 1907 to 1908.'],qc,'1907',0)
add('named-old-mismatch',[sc,'The opening year of Oak Pavilion was corrected from 1906 to 1908.'],qc)
add('named-predicate-mismatch',[sc,'The closing year of Oak Pavilion was corrected from 1907 to 1908.'],qc,'1907',0)
add('named-qualifier',[sc,'The opening year of Oak Pavilion was corrected from 1907 to 1908 in a fictional story.'],qc,'1907',0)
add('named-ambiguity',[sc,'Elm Pavilion opened in 1907.','Read 1907 as 1908.'],qc)
add('compound-source-revoke',[s[:-1]+', and The Moss Guild restored the eastern gallery in 1951.','All dates in the preceding passage were wrong.'])
(P/'stress_v63.json').write_text(json.dumps(rows,indent=2)+'\n')
print(len(rows))
