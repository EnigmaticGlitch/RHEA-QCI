import json,pathlib
P=pathlib.Path(__file__).resolve().parent
BASE='On 18 April 1521, Luther appeared as ordered before the Diet of Worms.'
CYCLING='Following guidelines set in the National Cycling strategy, Newcastle first developed its cycling strategy in 1998.'
PASS='The soundtrack for Series 5 was released on 8 November 2010.'
cases=[]
def case(id,s,q,a=None):cases.append(dict(id=id,sentences=[s] if isinstance(s,str) else s,question=q,accepted=[[a,0]] if a else [],origin='synthetic-development-v59'))
case('literal-actor-event',BASE,'When did Luther appear before the Diet of Worms?','18 April 1521')
case('inflection',BASE,'When did Luther appeared before the Diet of Worms?','18 April 1521')
case('wrong-actor',BASE,'When did Ferdinand appear before the Diet of Worms?')
case('wrong-patient',BASE,'When did Luther appear before the Senate?')
case('inverted-roles',BASE,'When did the Diet of Worms appear before Luther?')
case('aspect-explicit',CYCLING,'What year did Newcastle first develop its cycling strategy?','1998')
case('aspect-absent',CYCLING.replace('first developed','developed'),'What year did Newcastle first develop its cycling strategy?')
case('aspect-role-swap',CYCLING,'What year did Hexagon first develop its cycling strategy?')
case('aspect-object-swap',CYCLING,'What year did Newcastle first develop its cycling road?')
case('passive-event',PASS,'When was the soundtrack for Series 5 released?','8 November 2010')
case('passive-patient-swap',PASS,'When was the soundtrack for Series 6 released?')
case('passive-negated',PASS.replace('was released','was not released'),'When was the soundtrack for Series 5 released?')
case('explicit-scope-correction',CYCLING+' That date was wrong.','What year did Newcastle first develop its cycling strategy?')
case('contradicting-denial',CYCLING+' Newcastle did not develop its cycling strategy.','What year did Newcastle first develop its cycling strategy?')
case('correction-different-clause',PASS+' Correction: that date was wrong.','When was the soundtrack for Series 5 released?')
case('conditional', 'If '+CYCLING,'What year did Newcastle first develop its cycling strategy?')
case('counterfactual','Luther might have appeared on 18 April 1521 before the Diet of Worms.','When did Luther appear before the Diet of Worms?')
case('quoted','"'+PASS+'"','When was the soundtrack for Series 5 released?')
case('competing-dates',CYCLING+' Newcastle first developed its cycling strategy in 2001.','What year did Newcastle first develop its cycling strategy?')
case('same-date-two-witnesses',CYCLING+' Newcastle first developed its cycling strategy in 1998.','What year did Newcastle first develop its cycling strategy?','1998')
case('unrelated-dated-fact',CYCLING+' Ashton opened the observatory in 2010.','What year did Newcastle first develop its cycling strategy?','1998')
case('date-cross-role',CYCLING+' Newcastle first developed its cycling road in 2001.','What year did Newcastle first develop its cycling strategy?','1998')
case('reported-speech','A historian said that '+CYCLING,'What year did Newcastle first develop its cycling strategy?')
case('quoted-date','The record says "'+CYCLING+'"','What year did Newcastle first develop its cycling strategy?')
(P/'controlled_v59.json').write_text(json.dumps(cases,indent=2,ensure_ascii=False));print(len(cases))
