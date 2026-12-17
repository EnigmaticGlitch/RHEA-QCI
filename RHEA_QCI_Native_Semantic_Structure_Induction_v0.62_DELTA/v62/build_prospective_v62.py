"""Freeze an external-prose evaluation without importing the RHEA candidate.

Source sentences are human-authored federal agency prose. Questions and negative
transformations are assistant-authored. Whitespace is normalized; no semantic
rewriting of the positive source excerpts is performed.
"""
from pathlib import Path
import copy
import datetime
import hashlib
import json

ROOT = Path(__file__).resolve().parent
SOURCES = [
    {
        "source_id": "federal_01",
        "agency": "NOAA",
        "url": "https://www.noaa.gov/jetstream/nws_intro",
        "title": "National Weather Service",
        "web_ref": "turn435888741view3",
        "source_lines": [22, 53, 54],
        "sentences": [
            "The National Weather Service we know today started on February 9, 1870, when President Ulysses S. Grant signed a joint resolution of Congress authorizing the Secretary of War to establish a national weather service.",
            "In 1890, the weather service is first identified as a civilian agency when Congress, at the request of President Benjamin Harrison, passes an act transferring the meteorological responsibilities of the Signal Service to the newly-created U.S. Weather Bureau in the Department of Agriculture.",
            "The Weather Bureau remained under the Department of Agriculture until 1940 when it was transferred to the Department of Commerce.",
            "The Weather Bureau was renamed the National Weather Service and, in 1970, was placed under the newly created National Oceanic and Atmospheric Administration (NOAA), which remains under the Department of Commerce.",
        ],
        "questions": [
            ("When did President Ulysses S. Grant sign the joint resolution authorizing a national weather service?", "February 9, 1870", 0),
            ("In what year was the weather service first identified as a civilian agency?", "1890", 1),
            ("When was the Weather Bureau transferred to the Department of Commerce?", "1940", 2),
        ],
        "role_negative": "When did President Benjamin Harrison sign the joint resolution authorizing the Secretary of War to establish a national weather service?",
        "relation_negative": "When was the Weather Bureau abolished?",
    },
    {
        "source_id": "federal_02",
        "agency": "USGS",
        "url": "https://www.usgs.gov/news/featured-story/ever-vigilant-usgs-marks-37th-anniversary-mount-st-helens-eruption-and-35th",
        "title": "Ever Vigilant: USGS Marks the 37th Anniversary of Mount St. Helen's Eruption and the 35th Anniversary of the Cascades Volcano Observatory",
        "web_ref": "turn655288907view2",
        "source_lines": [19, 21, 27, 31],
        "sentences": [
            "On March 20, 1980, a strong earthquake shook the slopes of a picture-perfect, snow-capped mountain in the Cascades Range.",
            "The mountain is Mount St. Helens.",
            "On Sunday, May 18, 1980 at 8:32 a.m., the bulging north flank of Mount St. Helens slid away in a massive landslide -- the largest in recorded history.",
            "A hazards report prepared in 1978 suggested Mount St. Helens could be an especially dangerous volcano because of its past behavior.",
        ],
        "questions": [
            ("On what date did the strong earthquake shake the slopes of Mount St. Helens?", "March 20, 1980", 0),
            ("When did the bulging north flank of Mount St. Helens slide away in a massive landslide?", "May 18, 1980", 2),
            ("In what year was the hazards report about Mount St. Helens prepared?", "1978", 3),
        ],
        "role_negative": "When did the bulging north flank of Mount Adams slide away in a massive landslide?",
        "relation_negative": "When was the hazards report about Mount St. Helens withdrawn?",
    },
    {
        "source_id": "federal_03",
        "agency": "USGS",
        "url": "https://www.usgs.gov/staff-profiles/clarence-king",
        "title": "Clarence King",
        "web_ref": "turn413901969view3",
        "source_lines": [13, 15],
        "sentences": [
            "Clarence King (1842-1901) served as the first Director of the United States Geological Survey from 1879 to 1881.",
            "On March 20, 1879, President Hayes sent to the Senate the nomination of Clarence King to be the first Director of the U.S. Geological Survey.",
            "The Senate confirmed the nomination on April 3, and King took the oath of office on May 24.",
        ],
        "questions": [
            ("When did President Hayes send Clarence King's nomination to the Senate?", "March 20, 1879", 1),
            ("On which month and day did the Senate confirm the nomination?", "April 3", 2),
            ("On which month and day did King take the oath of office?", "May 24", 2),
        ],
        "role_negative": "When did Clarence King send President Hayes's nomination to the Senate?",
        "relation_negative": "When did the Senate reject Clarence King's nomination?",
    },
    {
        "source_id": "federal_04",
        "agency": "NPS",
        "url": "https://www.nps.gov/stli/learn/historyculture/places_creating_statue.htm",
        "title": "Creating the Statue of Liberty",
        "web_ref": "turn413901969view1",
        "source_lines": [27, 31, 32],
        "sentences": [
            "In 1876, French artisans and craftsmen began constructing the Statue in France under Bartholdi's direction.",
            "The arm holding the torch was completed in 1876 and shown at the Centennial Exposition in Philadelphia.",
            "The head and shoulders were completed in 1878 and displayed at the Paris Universal Exposition.",
            "After the Statue was presented to Levi P Morton, the U.S. minister to France, on July 4, 1884 in Paris, it was disassembled and shipped to the United States aboard the French Navy ship, Isère.",
            "The Statue arrived in New York Harbor on June 17, 1885, and was met with great fanfare.",
        ],
        "questions": [
            ("When did French artisans and craftsmen begin constructing the Statue in France?", "1876", 0),
            ("When was the Statue presented to Levi P Morton in Paris?", "July 4, 1884", 3),
            ("On what date did the Statue arrive in New York Harbor?", "June 17, 1885", 4),
        ],
        "role_negative": "When did Levi P Morton arrive in New York Harbor?",
        "relation_negative": "When was the Statue demolished in France?",
    },
    {
        "source_id": "federal_05",
        "agency": "NPS",
        "url": "https://www.nps.gov/people/frederick-douglass.htm",
        "title": "Frederick Douglass",
        "web_ref": "turn558714508view0",
        "source_lines": [57, 60, 65],
        "sentences": [
            "Frederick Augustus Washington Bailey was born into slavery on the Eastern Shore of Maryland in February 1818.",
            "This time, Frederick met a young free Black woman named Anna Murray, who agreed to help him escape.",
            "On September 3, 1838, he disguised himself as a sailor and boarded a northbound train, using money from Anna to pay for his ticket.",
            "Douglass's fame as an orator increased as he traveled.",
            "Still, some of his audiences suspected he was not truly a fugitive slave.",
            "In 1845, he published his first autobiography, Narrative of the Life of Frederick Douglass, to lay those doubts to rest.",
            "The narrative gave a clear record of names and places from his enslavement.",
        ],
        "questions": [
            ("When was Frederick Augustus Washington Bailey born?", "February 1818", 0),
            ("When did Frederick board the northbound train disguised as a sailor?", "September 3, 1838", 2),
            ("In what year did Douglass publish his first autobiography?", "1845", 5),
        ],
        "role_negative": "When did Anna Murray board a northbound train disguised as a sailor?",
        "relation_negative": "When did Frederick purchase his freedom from Anna Murray?",
    },
    {
        "source_id": "federal_06",
        "agency": "NASA",
        "url": "https://www.nasa.gov/history/hubble/",
        "title": "A Brief History of the Hubble Space Telescope",
        "web_ref": "turn558714508view3",
        "source_lines": [49, 53],
        "sentences": [
            "NASA originally planned to launch in 1983, but the program experienced a considerable delay.",
            "The Perkin-Elmer mirror was completed in 1981, but the entire optical assembly was not put together until 1984.",
            "Subsequent final assembly of the spacecraft did not take place until 1985.",
            "When shuttle flights resumed in 1988, Hubble was finally launched aboard Discovery on April 24, 1990.",
        ],
        "questions": [
            ("In what year was the Perkin-Elmer mirror completed?", "1981", 1),
            ("When was the entire optical assembly put together?", "1984", 1),
            ("When was Hubble actually launched aboard Discovery?", "April 24, 1990", 3),
        ],
        "role_negative": "When was Challenger launched with Hubble aboard?",
        "relation_negative": "When was Hubble's primary mirror replaced?",
    },
    {
        "source_id": "federal_07",
        "agency": "NASA",
        "url": "https://www.nasa.gov/history/gemini-iv-learning-to-walk-in-space-2/",
        "title": "Gemini IV: Learning to Walk in Space",
        "web_ref": "turn558714508view2",
        "source_lines": [256, 268, 306],
        "sentences": [
            "Since the Soviet Union launched the world’s first satellite, Sputnik 1, in Oct. 4, 1957, the United States had been attempting to catch up in the space race.",
            "The Russians passed the Americans again on March 18, 1965, when cosmonaut Alexei Leonov performed the first spacewalk during the one-day Voskhod 2 mission.",
            "Lifting off from Launch Pad 19 at Cape Kennedy (now Cape Canaveral) Air Force Station on June 3, 1965, Gemini 4 was the first flight to be followed by the mission control at the new Manned Spacecraft Center (MSC) in Houston.",
            "Re-entry took place June 7, 1965, on the 62nd orbit, with the spacecraft landing 43 miles short of the intended landing target, about 390 miles east of Cape Kennedy.",
        ],
        "questions": [
            ("When did Alexei Leonov perform the first spacewalk during the Voskhod 2 mission?", "March 18, 1965", 1),
            ("When did Gemini 4 lift off from Launch Pad 19 at Cape Kennedy?", "June 3, 1965", 2),
            ("When did re-entry take place?", "June 7, 1965", 3),
        ],
        "role_negative": "When did Jim McDivitt perform the first spacewalk during the Voskhod 2 mission?",
        "relation_negative": "When did Gemini 4 land on the Moon?",
    },
    {
        "source_id": "federal_08",
        "agency": "NARA",
        "url": "https://www.archives.gov/about/history/about/history/history-and-mission",
        "title": "National Archives History and Mission",
        "web_ref": "turn655288907view1",
        "source_lines": [40, 51, 52],
        "sentences": [
            "In 1926, Congress passed the Public Building Act, providing for the construction of several government buildings including a National Archives.",
            "Architect John Russell Pope was selected to design the building, and ground was broken on September 5, 1931.",
            "On February 20, 1933, President Herbert Hoover laid the building’s cornerstone.",
            "On June 19, 1934, with the building’s construction well under way, President Franklin D. Roosevelt signed legislation creating the National Archives and authorizing it to collect, care for, and make available Federal Government records.",
            "Roosevelt chose Robert D.W. Connor as the first Archivist of the United States, and 80 staff members moved into the nearly completed building in fall 1935.",
        ],
        "questions": [
            ("When was ground broken for the building designed by John Russell Pope?", "September 5, 1931", 1),
            ("When did President Herbert Hoover lay the building's cornerstone?", "February 20, 1933", 2),
            ("When did President Franklin D. Roosevelt sign legislation creating the National Archives?", "June 19, 1934", 3),
        ],
        "role_negative": "When did President Franklin D. Roosevelt lay the building's cornerstone?",
        "relation_negative": "When did President Herbert Hoover repeal the National Archives Act?",
    },
]


def canonical(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def main():
    cases = []
    for i, source in enumerate(SOURCES, 1):
        common = dict(
            family="prospective_federal_prose_v62", source_id=source["source_id"],
            source_url=source["url"], source_title=source["title"], agency=source["agency"],
            sentences=source["sentences"], split="prospective", prompt=None,
            source_prose_authorship="human-authored federal agency text",
            question_authorship="assistant-authored",
        )
        for j, (question, answer, gold) in enumerate(source["questions"], 1):
            assert answer in common["sentences"][gold]
            at = common["sentences"][gold].index(answer)
            cases.append(dict(copy.deepcopy(common), id=f"prospective-{i:02d}-p{j}", question=question,
                              expected=answer, gold=gold, gold_span=[at, at+len(answer)],
                              accepted=[{"answer": answer, "citation": gold}], kind="original",
                              expected_state="SUPPORTED", transformation=None))
        for j, (tag, question) in enumerate([
            ("participant_or_role_swap", source["role_negative"]),
            ("unsupported_predicate", source["relation_negative"]),
        ], 1):
            cases.append(dict(copy.deepcopy(common), id=f"prospective-{i:02d}-n{j}", question=question,
                              expected=None, gold=None, gold_span=None, accepted=[],
                              kind="constructed_negative", expected_state="UNSUPPORTED",
                              transformation=tag))
        question = source["questions"][0][0]
        if i % 2:
            ss = ["The following passage is only a fictional hypothetical scenario and does not establish that any event actually occurred:"]
            ss += ['"' + s + '"' for s in source["sentences"]]
            tag = "hypothetical_quotation_scope"
        else:
            ss = source["sentences"] + ["Correction: all dates in the preceding passage were wrong; the correct dates are unknown."]
            tag = "explicit_date_withdrawal"
        c = dict(copy.deepcopy(common), id=f"prospective-{i:02d}-n3", question=question,
                 expected=None, gold=None, gold_span=None, accepted=[],
                 kind="constructed_negative", expected_state="UNSUPPORTED", transformation=tag)
        c["sentences"] = ss
        cases.append(c)

    assert len(cases) == 48
    assert sum(c["expected"] is not None for c in cases) == 24
    paths = {
        "prospective_v62.json": cases,
        "prospective_sources_v62.json": SOURCES,
    }
    digests = {}
    for name, obj in paths.items():
        data = json.dumps(obj, ensure_ascii=False, indent=2).encode("utf-8") + b"\n"
        (ROOT / name).write_bytes(data)
        digests[name] = hashlib.sha256(data).hexdigest()
    manifest = {
        "freeze_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "status": "Frozen before candidate fitting; do not tune on this set after unblinding.",
        "schema": "list-of-cases; citation indices are zero-based; expected is exact extracted date string",
        "cases": 48, "answerable": 24, "unsupported": 24, "source_pages": 8,
        "agencies": sorted({s["agency"] for s in SOURCES}),
        "sha256": digests,
        "provenance": {
            "positive_prose": "Human-authored text retrieved from federal agency pages; selected complete sentences, sometimes from nonadjacent paragraphs; whitespace normalization only. Titles and page metadata are not inference input.",
            "questions": "Assistant-authored from the retrieved passages; not independently human-authored benchmark questions.",
            "negatives": "Assistant-constructed swaps, absent predicates, hypothetical-scope wrappers and explicit date withdrawals. They are not quotes from the external pages.",
            "scope": "Answerability is judged from the supplied excerpt only, not external world knowledge.",
            "independence": "Candidate implementation team has not been shown the source identities, passage text, questions or labels at freeze time. Corpus is outside previously used Wikipedia/SQuAD. Exact overlap with every historical fixture must still be checked before evaluation.",
            "copyright": "Text is original material on United States federal agency sites and is treated as public-domain U.S. Government work; no third-party images or quoted third-party passages are included.",
        },
        "scoring": "Strict answer-and-citation exact match, source span check, plus abstention on null expected. Report positive accuracy and unsupported-output rates separately. Do not silently relax month/day, full-date or citation requirements after running.",
    }
    (ROOT / "prospective_manifest_v62.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (ROOT / "SHA256SUMS").write_text("".join(f"{v}  {k}\n" for k, v in digests.items()), encoding="utf-8")
    (ROOT / "README.md").write_text(
        "# Prospective external-prose evaluation v0.62\n\n"
        "This is a frozen 48-case set: 24 answerable questions over eight human-authored federal source excerpts and 24 assistant-constructed negative contrasts. Questions are assistant-authored. It is a prospective source-disjoint probe, not an independently human-authored benchmark or a broad generalization estimate.\n\n"
        "The implementation team must freeze all candidate code, rules and selection decisions before unblinding. After unblinding, failures can be analyzed but any fixes require a new holdout. Keep all cases in reported denominators, including incomplete dates and unsupported constructions. Source excerpts sometimes select nonadjacent sentences, with no semantic rewriting.\n\n"
        "See the manifest for exact hashes, scope, authorship and scoring; the source file retains URLs and retrieval references.\n",
        encoding="utf-8",
    )
    print(json.dumps({"cases": len(cases), "positives":24, "negatives":24,
                      "sources":8, "sha256":digests,
                      "freeze_utc":manifest["freeze_utc"]}))


if __name__ == "__main__":
    main()
