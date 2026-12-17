import csv,json
from pathlib import Path
P=Path(__file__).resolve().parent
read=lambda f:json.loads((P/f).read_text())
notes="""Attribution|Preserve the geneticists' proposed origin and their uncertainty.
Paraphrase|Resolve the measure referred to by the case-complexity discussion.
Attachment|The relative clause modifies fabric. Link the observer to the analysis separately.
Quantity|Keep nearly and bind the fraction to Australian pears and Victorian farms.
Time|Resolve at this time to a dynasty from the surrounding passage.
Negation|Translate did not extend into an exemption with jurisdiction and parties intact.
Negation|Distinguish the decision problem from the named arithmetic system.
Quantity|Map deaths to death toll and preserve the estimated interval and civilian group.
Context|Resolve the omitted land owner and convert sown for hay to the requested relation.
Discourse|Separate the concessive premise from the assertion about algorithms.
Modality|Source hedges plague attribution. Resolve epidemic identity before assigning deaths.
Question|Resolve declarative This as a missing subject and handle number agreement.
Context|Identify the disease governing the symptom list.
Attribution|Bind the speaker to the historical claim without asserting its truth.
Attachment|Bind the operator to the named school inside a coordinated list.
Quantifier|Many species does not by itself establish most species.
Paraphrase|Reconstruct the relative clause and preserve the frequency modifier.
Time|Link the coordinated direction to the event following emergence.
Attribution|Extract the Latin gloss while retaining the claim's attribution.
Attachment|Trace the causal sequence from projections to water currents and prey.
Context|Link the location to the sequence through the embedded clause.
Coordination|Bind juveniles and adults through the comparison within the genus.
Attachment|Assign the school to the correct denomination in a list.
Modality|Separate the enabled feeding behavior from an unconditional feeding assertion.
Quantity|Keep the validated interval separate from the possible additional species.
Attachment|Resolve the city within a long school list.
Quantity|Bind the percentage to the correct numerator and denominator.
Paraphrase|Match a way of expressing defiance to the action requested.
Segmentation|The gold record is a fragment. Reconstruct adjacent sentence boundaries first.
Coordination|Separate the additional source of funding from the two named sources.
Discourse|Resolve the broadcast example to the broader speech discussion.
Time|Recover the implicit city and preserve the relative time after liberation.
Quantity|Bind income threshold and date to the attendance cost.
Context|Verify the link between criminalized speech and enforcement difficulty.
Context|Resolve flow and lake identities and the water-level condition.
Attachment|Link a park to the correct parenthetical landmark list.
Quantifier|Check the stronger completely modifier and retain the additional cause.
Quantity|Separate metric gauge from the parenthetical imperial conversion.
Paraphrase|Reverse the direction of a passive diversion to the receiving lake.
Modality|A purpose clause alone does not establish completed supervision.
Attachment|Identify the location modified by the racetrack clause.
Paraphrase|Expand the parliamentary abbreviation and retain the disqualification scope.
Attribution|Separate the emperor's stated justification from the narrator's account.
Time|Bind merger to merge and the explicit year to the coordinated admissions subject.
Paraphrase|Align losing with loss and resolve geographic scope in context.
Negation|Preserve the conditional legal qualification and identify its governing act.
Time|Resolve the preceding event and scope of the relative time clause.
Quantity|Retain the unit and frequency qualification while separating the conversion.
Identity|Resolve the short name and align prefer with favored in its discourse context.
Attribution|Retain the environmentalists' perspective and the modal causal relation.""".splitlines()
rows=[x for x in read("candidate_diagnostics_v46.json") if x['version']==45 and x['rank'] and x['baseline'] is None]
cases={x['id']:x for x in read("external_holdout_v45.json")}
assert len(rows)==len(notes)==50
with (P/"review_50_v46.csv").open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['ID','Question','Recalled answer','Source index','Supporting record','Best rank','v45 plan count','v45 structural matches','v46 plan','New PMR attempt','Final answer','Review category','Analyst observation'])
 for x,n in zip(rows,notes):
  c=cases[x['id']];assert c['question']==x['question']
  pool,_=h.diagnose(c['sentences'],c['question'])
  z=pool[x['rank']-1];v,k=z.value,z.source
  assert [v,k] in c['accepted']
  w.writerow([x['id'],x['question'],v,k,c['sentences'][k],x['rank'],x['plans'],len(x['old_matches']),x['request'],x['pmr_attempt'],x['admitted'],*n.split('|')])
