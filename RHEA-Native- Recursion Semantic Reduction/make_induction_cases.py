import json,pathlib
P=pathlib.Path(__file__).resolve().parent
# Independent lexical examples, relation mappings exist only in training
# data, not in engine. Unseen anchors/answers in transfer set.
families=[
("underwriting","Which institution underwrote {x}?","Financial backing for {x} came from {v}.",["Alder Expedition","Boreal Survey","Cedar Mission"],["East Trust","West Foundation","North Bank"],"Dorion Project","Harbor Cooperative"),
("designation","What nickname was assigned to {x}?","The informal designation for {x} was {v}.",["Alder Vessel","Boreal Probe","Cedar Module"],["Bluebird","Starling","Heron"],"Dorion Capsule","Osprey"),
("inauguration","When did {x} commence operations?","Operational commencement for {x} occurred in {v}.",["Alder Station","Boreal Factory","Cedar Plant"],["1981","1982","1983"],"Dorion Terminal","1991"),
("custody","Who assumed custody of {x}?","Responsibility for safekeeping {x} passed to {v}.",["Alder Manuscript","Boreal Scroll","Cedar Archive"],["Mara Vale","Nora Roe","Iris Pell"],"Dorion Codex","Luca Venn"),
("capacity","How many seats were allocated to {x}?","The seating allotment for {x} comprised {v}.",["Alder Delegation","Boreal Council","Cedar Committee"],["twelve","sixteen","twenty"],"Dorion Assembly","eighteen"),
("origin","Where did {x} originate?","The documented provenance of {x} traces to {v}.",["Alder Artifact","Boreal Relic","Cedar Tablet"],["North Valley","East Ridge","West Basin"],"Dorion Statue","South Harbor"),
("quarantine","What code identifies {x}?","The tracking marker assigned to {x} reads {v}.",["Alder Package","Boreal Parcel","Cedar Crate"],["Alpha","Beta","Gamma"],"Dorion Shipment","Delta")
]
train=[];cases=[]
def add(f,s,q,a,g=None):cases.append([f,s,q,a,g])
for f,q,s,xs,vs,x,v in families:
 for i,(a,b) in enumerate(zip(xs,vs)):
  train.append(dict(id=f"synthetic-{f}-{i}",question=q.format(x=a),sentences=[s.format(x=a,v=b)],accepted=[[b,0]]))
 if f=="quarantine":
  train.append(dict(id="synthetic-negative-quarantine",question=q.format(x="Mira Parcel"),sentences=[s.format(x="Mira Parcel",v="Omega"),s.format(x="Mira Parcel",v="Sigma")],accepted=[]))
  add(f,[s.format(x=x,v=v)],q.format(x=x),None);continue
 add(f+"-transfer",[s.format(x=x,v=v)],q.format(x=x),v,[0])
 add(f+"-wrong-anchor",[s.format(x=xs[0],v=v)],q.format(x=x),None)
 add(f+"-wrong-slot",[s.format(x=v,v=x)],q.format(x=x),None)
 add(f+"-conflict",[s.format(x=x,v=v),s.format(x=x,v=vs[0])],q.format(x=x),None)
 add(f+"-duplicate",[s.format(x=x,v=v)]*2,q.format(x=x),v,[0])
 add(f+"-historical",[s.format(x=x,v=v),s.format(x=x,v=vs[0])],"As of sentence 1, "+q.format(x=x),v,[0])
 add(f+"-scope",[f'Nora said “{s.format(x=x,v=v)}”'],"According to Nora, "+q.format(x=x),v,[0])
 add(f+"-scope-leak",[f'Nora said “{s.format(x=x,v=v)}”'],q.format(x=x),None)
 add(f+"-negated",[s.format(x=x,v=v),s.format(x=x,v=vs[0]).replace(" was "," was not ").replace(" came "," did not come ").replace(" occurred "," did not occur ").replace(" passed "," did not pass ").replace(" comprised "," did not comprise ").replace(" traces "," does not trace ")],q.format(x=x),None)
 add(f+"-alternative",[s.format(x=x,v=v),"An alternative account gives another value instead."],q.format(x=x),None)
(P/'synthetic_training_v44.json').write_text(json.dumps(train,indent=2))
(P/'induction_cases_v44.json').write_text(json.dumps(cases,indent=2))
