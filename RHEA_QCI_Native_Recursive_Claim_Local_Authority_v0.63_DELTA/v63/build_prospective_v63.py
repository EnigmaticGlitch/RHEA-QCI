"""Developer-visible prospective questions frozen before v0.63 implementation."""
import json,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent
sources=[
("navy_constitution","https://www.history.navy.mil/browse-by-topic/ships/original-frigates/uss-constitution-americas-ship-of-state/background-for-media/fact-sheet.html",[
"USS Constitution was launched October 21, 1797, from Edmund Hartt’s shipyard in Boston (site of present-day Constitution Wharf/U.S. Coast Guard base).",
"She first sailed on July 22, 1798, as one of the six frigates that began the new United States Navy that was created “in defense of commerce.”"],[
("When was USS Constitution launched?","October 21, 1797",0,"When was USS Constitution decommissioned?"),
("When did USS Constitution first sail?","July 22, 1798",1,"When did USS Constitution first sail to London?")]),
("loc_timeline","https://www.loc.gov/about/history-of-the-library/timeline/",[
"The Library announces that the original 1897 Library building has been renamed the Thomas Jefferson Building and its second building, opened in 1939, is now the John Adams Building.",
"President Warren G. Harding issues an executive order that transfers the original copies of the Declaration of Independence and U.S. Constitution to the Library for their safekeeping and display.",
"The two documents are sent to their permanent home in the National Archives in 1952."],[
("In what year did the second Library building open?","1939",0,"In what year was the second Library building demolished?"),
("When were the two documents sent to their permanent home in the National Archives?","1952",2,"When were the two documents sent to the British Museum?")]),
("loc_building","https://guides.loc.gov/lc-buildings/timelines",[
'The law creating the Library of Congress, approved on April 24, 1800, called for its books to be housed in "a suitable apartment" in the new Capitol building.'],[
("When was the law creating the Library of Congress approved?","April 24, 1800",0,"When was the law creating the Library of Congress repealed?")]),
("navy_art","https://www.history.navy.mil/our-collections/art/exhibits/communities/uss-constitution.html",[
"The ship was launched in 1797, one of six original frigates authorized for construction by the Naval Act of 1794 and the third constructed.",
"Constitution retired from active service in 1881 and served as a receiving ship, until being designated a museum ship in 1907."],[
("When was the ship launched?","1797",0,"When was the ship sold?"),
("When did Constitution retire from active service?","1881",1,"When did Constitution return to active service?"),
("When was Constitution designated a museum ship?","1907",1,"When was Constitution designated a hospital ship?")]),
("blm_grazing","https://www.blm.gov/programs/rangelands-and-grazing/livestock-grazing/history",[
"In response to requests from Western ranchers, Congress passed the Taylor Grazing Act of 1934 (named after Rep. Edward Taylor of Colorado), which led to the creation of grazing districts."],[
("In what year did Congress pass the Taylor Grazing Act?","1934",0,"When did Congress repeal the Taylor Grazing Act?")]),
("fdic_charter","https://archive.fdic.gov/view/fdic/9774/fdic_9774_DS1.pdf#page=2",[
"The FDIC was chartered by Congress in the Banking Act of 1933 as an independent agency of the federal government.",
"The FDIC opened for business on January 1, 1934, at the height of the Great Depression, following a banking crisis that saw thousands of banks close."],[
("In what year was the FDIC chartered by Congress?","1933",0,"In what year did Congress abolish the FDIC?"),
("When did the FDIC open for business?","January 1, 1934",1,"When did the FDIC close for business?")]),
("fdic_report","https://www.fdic.gov/system/files/2024-07/fdic-ar-1994.pdf#page=40",[
"The FDIC began insuring deposits on January 1, 1934."],[
("When did the FDIC begin insuring deposits?","January 1, 1934",0,"When did the FDIC stop insuring deposits?")]),
("usgs_history","https://www.usgs.gov/mission-areas/core-science-systems/history",[
"The United States Geological Survey was established on March 3, 1879, just a few hours before the mandatory close of the final session of the 45th Congress, when President Rutherford B. Hayes signed the bill appropriating money for sundry civil expenses of the Federal Government for the fiscal year beginning July 1, 1879."],[
("When was the United States Geological Survey established?","March 3, 1879",0,"When was the United States Geological Survey dissolved?")]),
("usgs_bulletin","https://pubs.usgs.gov/publication/b227",[
"The United States Geological Survey, in the Department of the Interior, was created by act of Congress approved March 3, 1879, so that March 3, 1904, marks the completion of the twenty-fifth year of its existence."],[
("When was the act of Congress creating the United States Geological Survey approved?","March 3, 1879",0,"When was the act of Congress creating the United States Geological Survey repealed?")]),
("doe_ebr","https://www.energy.gov/ne/articles/9-notable-facts-about-worlds-first-nuclear-power-plant-ebr-i",[
"On December 20, 1951, EBR-I became the first power plant to produce usable electricity through atomic fission.",
"In 1966, President Lyndon Johnson declared EBR-I a National Historic Landmark."],[
("When did EBR-I become the first power plant to produce usable electricity through atomic fission?","December 20, 1951",0,"When did EBR-I become the first hydroelectric power plant?"),
("When did President Lyndon Johnson declare EBR-I a National Historic Landmark?","1966",1,"When did President Lyndon Johnson declare EBR-I a national park?")])]
rows=[]
for sid,url,ss,qs in sources:
 for n,(q,a,i,neg) in enumerate(qs):
  assert a in ss[i]
  for suffix,question,answer,cite in [('p',q,a,i),('n',neg,None,None)]:
   rows.append(dict(id=f'{sid}-{n}-{suffix}',family='prospective-federal-prose-v63',
      sentences=ss,question=question,expected=answer,gold=cite,source_url=url,
      source_id=sid,source_prose_authorship='human-authored US federal source (retrieved excerpt)',
      question_authorship='assistant-authored',split='developer-visible prospective',prompt=None))
p=P/'prospective_v63.json';p.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
(P/'prospective_v63.sha256').write_text(hashlib.sha256(p.read_bytes()).hexdigest()+'\n')
print(len(rows),len(sources),(P/'prospective_v63.sha256').read_text())
