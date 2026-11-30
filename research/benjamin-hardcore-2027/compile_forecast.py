import json
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

BASE = Path(__file__).parent
source_files = ["early_history.json", "preference_signals.json", "root_sources.json", "independent_signals.json", "tolkien_scope_correction.json"]
pages = {}
for filename in source_files:
    data = json.loads((BASE / filename).read_text())
    for source in data.get("sources", []):
        url = source.get("url")
        if not url:
            continue
        parts = urlsplit(url)
        key = urlunsplit((parts.scheme, parts.netloc, parts.path.rstrip("/"), parts.query, ""))
        item = pages.setdefault(key, {"url": url, "records": [], "files": []})
        item["records"].append(source)
        item["files"].append(filename)
        eligible = source.get("count_as_consulted", True)
        item["consulted"] = item.get("consulted", False) or eligible

extra = {"source_id": "ROOT-011", "url": "https://benjaminmcevoy.com/book-choose-next-podcast/", "date": "2020-08-17", "access": "Public article and creator replies examined", "note": "Direct Nabokov/Pale Fire appreciation; Conrad thesis; Bradbury enthusiasm. Reader suggestions not attributed to creator."}
pages[extra["url"].rstrip("/")] = {"url": extra["url"], "records": [extra], "files": ["additional root consultation"], "consulted": True}
# These mirrors reproduce one annual reveal. Count the underlying announcement once.
reveal_groups = {
 "https://www.patreon.com/cw/hardcoreliterature": "annual-2026-programme",
 "https://www.patreon.com/hardcoreliterature/posts/revealing-book-144738393": "annual-2026-programme",
 "https://podscan.fm/podcasts/hardcore-literature/episodes/ep-89-book-club-schedule-for-2026": "annual-2026-programme",
 "https://pod.wave.co/podcast/hardcore-literature/ep-89-book-club-schedule-for-2026": "annual-2026-programme",
 "https://www.patreon.com/hardcoreliterature/posts/hardcore-book-58897261": "annual-2022-programme",
 "https://www.tapesearch.com/episode/ep-48-book-club-schedule-for-2022/CMTz3HihrHZ8NcWz89yw6u": "annual-2022-programme",
}
eligible_pages = [p for p in pages.values() if p["consulted"]]
for p in eligible_pages:
    key = p["url"].rstrip("/")
    p["underlying_source"] = reveal_groups.get(key, key)
    p["domain"] = urlsplit(p["url"]).netloc
    p["independence_note"] = "Creator posts/speech are one decision-maker's evidence, not independent votes. Fan lists derive from annual programmes."
audit = {
 "consulted_unique_pages": len(eligible_pages),
 "underlying_documents_after_annual_mirror_deduplication": len({p["underlying_source"] for p in eligible_pages}),
 "domains": dict(Counter(p["domain"] for p in eligible_pages)),
 "excluded_metadata_only_pages": [p["url"] for p in pages.values() if not p["consulted"]],
 "limitations": [
  "Many consulted pages expose only public title/date/preview; this supports programme membership, not claims about unheard lectures.",
  "Source count does not measure predictive sample size: only six annual cycles and one curator.",
  "AI summaries are not authoritative; direct machine transcripts inspected separately and may contain transcription errors.",
  "Locked 2026 Dickens and Oct2026 top-ten contents remain unavailable.",
  "No app database changes or forecast publication as a researched merit ranking."
 ]
}
ledger = {"target_id": "benjamin-hardcore-2027", "as_of": "2026-11-20", "scope": "Programme forecast, not a merit ranking or faithful import of an announced2027 list", "status": "Public-evidence forecast completed; no official2027 outcome yet", "audit": audit, "sources": list(pages.values())}
(BASE / "sources.json").write_text(json.dumps(ledger, indent=2, ensure_ascii=False) + "\n")

history = json.loads((BASE / "early_history.json").read_text())["main_novel_titles_by_year"]
history["2025"] = ["One Hundred Years of Solitude", "Madame Bovary", "The Sound and the Fury", "Brave New World / Nineteen Eighty-Four (paired course)", "The Three Musketeers", "Rebecca", "Emma"]
history["2026"] = ["Lonesome Dove", "The Idiot", "Neapolitan Quartet (one course)", "Swann's Way / Within a Budding Grove (paired course)", "The Picture of Dorian Gray", "The Left Hand of Darkness"]
stats = {
 "main_novel_courses_by_year": {year: len(titles) for year,titles in history.items()},
 "total_reconstructed_main_courses": sum(map(len, history.values())),
 "classification_limit": "Provisional sustained main novel courses, counting paired or series courses once; excludes seasonal Dickens and parallel projects, including Middlemarch/Clarissa. Not a verbatim transcription of paid syllabuses.",
 "russian_main_novel_years": [2021,2023,2024,2026],
 "dostoevsky_main_novel_years": [2021,2023,2026],
 "austen_main_novel_years": [2021,2024,2025],
 "seasonal_dickens_years": [2021,2022,2023,2024,2025,2026],
 "main_novel_titles_by_year": history,
 "interpretation": "Descriptive frequencies only; nonstationary editor choices, not independent random trials. No fitted model or validation accuracy."
}
(BASE / "historical_analysis.json").write_text(json.dumps(stats, indent=2, ensure_ascii=False)+"\n")

rows = [
 ("The Guermantes Way", "Marcel Proust",55,35,70,"Main continuation","Explicit conditional long-term completion plan after2026I-II; no2027 promise","ind_2026_schedule_transcript"),
 ("Sodom and Gomorrah / Cities of the Plain","Marcel Proust",40,20,60,"Possible paired continuation","Could pair withGuermantes; strongly correlated, pace uncertain","ind_2026_schedule_transcript"),
 ("Musashi","Eiji Yoshikawa",35,20,50,"Main epic","Repeated direct favorite and2020programme intention; weak timing","pref-30books-2019,pref-japanese-2020,pref-podcast-plan-2020"),
 ("Dune","Frank Herbert",30,15,45,"Main genre fiction","Direct2019personal choice plus2026genre enthusiasm; many rivals","pref-30books-2019,ind_2026_schedule_transcript"),
 ("Heart of Darkness","Joseph Conrad",25,10,40,"Main or standalone","Personal favorite, thesis, renewed2026affinity; old fatigue counternote","pref-30books-2019,pref-childrens-2026,ROOT-011"),
 ("To the Lighthouse","Virginia Woolf",25,10,40,"Main modernist","Author affinity, modernist pattern; weak title evidence, many rivalWoolfworks","pref-oxford-self-study-2019,pref-december-tbr-2019"),
 ("The Stand","Stephen King",20,10,35,"Main/horror epic","Direct favorite, horror/genre fit; oldsignal and longbook","pref-30books-2019"),
 ("Underworld","Don DeLillo",20,10,35,"Main postmodernist","Explicit2020plan; no recent commitment, competes for workload","pref-podcast-plan-2020"),
 ("Demons / The Devils","Fyodor Dostoevsky",20,10,35,"Main Russian novel","Remaining major gap; Idiot just2026, no annualDostoevsky rule","ind_current_contents,EARLY-02"),
 ("The Two Towers","J. R. R. Tolkien",20,10,35,"Possible continuation","Fellowship-focused2023lectures; fullscope unverified, no future promise","EARLY-02,EARLY-11"),
 ("The Magic Mountain","Thomas Mann",15,5,30,"Main challenge","Fits intellectual-European challenge; no strong work-specific scheduling signal","EARLY-02"),
 ("The Aeneid","Virgil",30,15,45,"Parallel epic","Namedself-studycanon; plausible follow-on toGreek/Romanreading, inferredsequence","pref-reading-list,ind_sitemap"),
 ("Alice's Adventures in Wonderland","Lewis Carroll",25,10,40,"Children's classic","Recentpositive named reading; no dominance over eight namedalternatives","pref-childrens-2026,pref-2026-schedule-audio"),
 ("Winnie-the-Pooh","A. A. Milne",20,10,35,"Children's classic","Recentdirectmentions; competing single-slotcandidate","pref-childrens-2026"),
 ("The Hobbit","J. R. R. Tolkien",20,10,35,"Children's classic","Recentdirectmentions; competing single-slotcandidate","pref-childrens-2026"),
 ("Nicomachean Ethics","Aristotle",30,15,45,"Foundational thought","Explicitpersonal touchstone; alreadypublicpodcast2020, no newcoursepromise","pref-reading-list,pref-podcast-plan-2020"),
 ("Man and His Symbols","Carl Jung",25,10,40,"Foundational thought","Affinity andoldplan; alreadypublicpodcast2020, no newcoursepromise","pref-podcast-plan-2020,pref-love-2020"),
 ("Purgatorio","Dante",20,10,35,"Parallel continuation","AfterInferno2024; no explicit2027promise","ind_current_contents,pref-reading-list"),
 ("Our Mutual Friend","Charles Dickens",20,5,35,"Seasonal title, fragile conditionalguess","2026secret title unavailable; may already occupy2026slot","ind_2026_schedule_transcript,ind_2026_dickens_reveal")
]
model = {
 "as_of":"2026-11-20",
 "event_definition":"Substantive assigned discussion/course in2027; main or supporting, excluding passing recommendations and existing-back-catalogue access.",
 "method":"Structured judgement informed by observed history and direct intentions. Not fitted regression, calibrated output, or statistical confidence intervals. Rounded to5points. Ranges are judgemental sensitivity bands.",
 "candidates":[dict(zip(["title","author","probability_percent","low_percent","high_percent","role","evidence_and_limit","source_ids"],r)) for r in rows],
 "categories":[
  {"event":"Year-endDickens","probability_percent":95,"range":[85,99]},
  {"event":"Anotherdesignatedchildrensclassic","probability_percent":85,"range":[65,95]},
  {"event":"Foundationalthoughtstrand","probability_percent":80,"range":[60,90]},
  {"event":"Newsciencefictionorfantasyselection","probability_percent":60,"range":[40,75]},
  {"event":"AtleastonefurtherProustvolume","probability_percent":60,"range":[35,75]}],
 "dependence":"Proustvolumes correlated; children compete; longnovels compete for limitedslots. Marginals do not sum100.",
 "validation":"No genuine out-of-sample backtest or accuracy claim possible with retrieved evidence; outcome pending."
}
(BASE / "forecast.json").write_text(json.dumps(model,indent=2,ensure_ascii=False)+"\n")
print(json.dumps({"audit":audit,"main_course_counts":stats["main_novel_courses_by_year"]},ensure_ascii=False,indent=2))

