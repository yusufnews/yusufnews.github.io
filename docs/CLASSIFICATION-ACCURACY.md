# Classification and country accuracy (honest limits)

Method used: score-based keyword matching (title hit = 3, snippet hit = 1, threshold 3), plus evidence from the feed (category tags, URL section, forced category for sports-only sources, source default). No machine-learning model and no external service. This is NOT 100% accurate and the site says so on the About page.

## Manual audit (done by the developer agent, not by an independent reviewer)
Two random samples of 60 articles from the live local data (seed 2026 before keyword improvements, seed 777 after a first round of improvements). I judged each assignment by reading the headline.

| Sample | Wrong category | Left in "misc" though a category fits | Acceptable | Precision of assigned categories | Strictly correct overall |
|---|---|---|---|---|---|
| 1 (before) | 8 | 14 | 38 | about 81% (43 assigned, 8 wrong) | about 63% |
| 2 (after round 1) | 4 | 8 | 48 | about 91% (47 assigned, 4 wrong) | about 80% |

Sample 2 was drawn after the first keyword round, so sample 1 items influenced the keywords; sample 2 is the fairer number, but both samples are small (60), so treat the figures as rough (plus or minus 10 points). A third round fixed the 4 wrong items found in sample 2 (bus "driver" counted as sports, "defender" counted as cannon, stock market points), so the true number after that round is not measured again.

"misc" share fell from 26% to about 13% of stored articles.

## Known failure types
- Words with two meanings (Arabic "مدافع": defender or cannons; "driver").
- Headlines without any keyword (opinion, analysis headlines) stay in misc.
- Country: detected from names in the title/snippet; stories about a country that never names it fall to the source's country or "international". A named Arab country outranks OTHER. Unnamed Gulf/Maghreb countries rely on keywords only.
- French: a keyword list exists but is small; one French source only.

## What would improve it (not done, needs approval or external services)
A trained classifier or an LLM would be more accurate but needs a paid/external service or accounts, which are out of scope.
