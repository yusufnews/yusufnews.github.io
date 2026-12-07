# Classification phase 2 (2026-12-07)

Local only. Not committed, not published. All labels are from ONE rater (the build agent), not an independent human review; a human-review file was prepared for Yusuf (`yusufnews-human-review*.xlsx`, keys in `reports/human-review-*key.json`). Borderline items carry interpretation noise.

## Method and protection of the test sets
- dev-120: used for tuning (in-sample). eval-150 and test2-300: not tuned on. test3-300: drawn and labelled after rules were frozen, used once for final validation.
- The publisher-URL map and trust rule were fixed from dev only. test2/eval/test3 were used to measure.
- Methodology change vs earlier docs: a 4th set (test3) and a confidence layer were added. No keyword was changed in this phase after seeing test2/test3 results.

## Results (production classifier v3, URL signal OFF)
| set | n | accuracy | Macro-F1 |
|---|---|---|---|
| dev-120 (in-sample) | 120 | 0.700 | 0.697 |
| eval-150 | 150 | 0.633 | 0.596 |
| test2-300 (frozen baseline) | 300 | 0.640 | 0.628 |
| test3-300 (final validation) | 300 | 0.623 | 0.594 |

Acceptance targets (accuracy >= 80%, Macro-F1 >= 75%, main-category precision >= 75%) are NOT met on any set.

## Publisher URL section experiment
| set | scenario | accuracy | Macro-F1 | with section (n, acc) | without section (n, acc) |
|---|---|---|---|---|---|
| dev-120 (in-sample) | current | 0.700 | 0.697 | 32, 0.844 | 88, 0.648 |
| dev-120 (in-sample) | raw_url | 0.567 | 0.565 | 32, 0.344 | 88, 0.648 |
| dev-120 (in-sample) | trusted_url | 0.683 | 0.677 | 32, 0.781 | 88, 0.648 |
| eval-150 | current | 0.633 | 0.596 | 43, 0.628 | 107, 0.636 |
| eval-150 | raw_url | 0.620 | 0.567 | 43, 0.581 | 107, 0.636 |
| eval-150 | trusted_url | 0.653 | 0.603 | 43, 0.698 | 107, 0.636 |
| test2-300 (frozen baseline) | current | 0.640 | 0.628 | 78, 0.679 | 222, 0.626 |
| test2-300 (frozen baseline) | raw_url | 0.640 | 0.629 | 78, 0.679 | 222, 0.626 |
| test2-300 (frozen baseline) | trusted_url | 0.663 | 0.645 | 78, 0.769 | 222, 0.626 |
| test3-300 (final validation) | current | 0.623 | 0.594 | 47, 0.596 | 253, 0.628 |
| test3-300 (final validation) | raw_url | 0.597 | 0.549 | 47, 0.426 | 253, 0.628 |
| test3-300 (final validation) | trusted_url | 0.620 | 0.587 | 47, 0.574 | 253, 0.628 |

Coverage: raw sections 15.7-28.7% of items; trusted (unambiguous) sections 4.7-11.7%. Section label agrees with the rater label in only 34-68% (raw) and 44-97% (trusted; 50% on test3). Trust rule: URL section is ignored when content scores >= 6 for a different non-misc category. Net effect: mean +0.6 point over 4 sets, not proven. Decision: disabled (`config/url_sections.json` `_enabled:false`), code and 7 tests kept.

## Category merges (computed only, NOT applied to UI or data)
| set | merge | accuracy | Macro-F1 |
|---|---|---|---|
| dev-120 (in-sample) | none | 0.683 | 0.677 |
| dev-120 (in-sample) | econ+business | 0.708 | 0.698 |
| dev-120 (in-sample) | tech+ai+science | 0.692 | 0.652 |
| dev-120 (in-sample) | accidents+security | 0.717 | 0.709 |
| dev-120 (in-sample) | all three | 0.750 | 0.715 |
| eval-150 | none | 0.653 | 0.603 |
| eval-150 | econ+business | 0.693 | 0.653 |
| eval-150 | tech+ai+science | 0.653 | 0.642 |
| eval-150 | accidents+security | 0.660 | 0.596 |
| eval-150 | all three | 0.700 | 0.703 |
| test2-300 (frozen baseline) | none | 0.663 | 0.645 |
| test2-300 (frozen baseline) | econ+business | 0.693 | 0.690 |
| test2-300 (frozen baseline) | tech+ai+science | 0.667 | 0.646 |
| test2-300 (frozen baseline) | accidents+security | 0.667 | 0.650 |
| test2-300 (frozen baseline) | all three | 0.700 | 0.711 |
| test3-300 (final validation) | none | 0.620 | 0.587 |
| test3-300 (final validation) | econ+business | 0.633 | 0.599 |
| test3-300 (final validation) | tech+ai+science | 0.640 | 0.625 |
| test3-300 (final validation) | accidents+security | 0.623 | 0.583 |
| test3-300 (final validation) | all three | 0.657 | 0.643 |

Per-category precision/recall for every merge is in `reports/classification-phase2.json` (`merges.<name>.per_cat`).

Information lost: economy+business loses the macro-vs-company split; tech+ai+science loses the AI section (a distinct reader interest); accidents+security loses the safe/unsafe distinction (accident vs crime). A merge that only lifts the numbers by removing editorial detail is not accepted automatically. Suggested structure if approved: keep the original category as a sub-category and show a parent category (Economy & Business, Tech & Science, Security & Accidents). Gains are 0-6 points; none reaches 80%. Recommendation: merge economy+business only if Yusuf wants a simpler menu (gain 1-4 points); do not merge the others on this evidence.

## Confidence and the 'uncertain' state (computed, not yet in data/UI)
See `scripts/confidence.py`. high score>=6, medium 3-5, low score<=2 with a source default category, uncertain score<=2 with none. Measured accuracy: high 80.8-88.3%, medium 53.8-59.0%, uncertain 23.1-28.0% across four sets. Share of all 2097 items: high 49.4%, medium 32.5%, uncertain 17.7%, low 0.5%. Excluding uncertain, accuracy on the rest is 70.4-71.0% at 83% coverage. Limits: score counts keyword hits, not meaning; thresholds come from dev+eval and were checked on test2/test3; the 'low' state is almost empty today.

## DW Arabic (rss-ar-sci): stays disabled
- DW general terms: content is for private use only; other use, in particular commercial, reproduction or publishing is prohibited without prior permission (https://corporate.dw.com/en/general-terms-and-conditions/a-878547).
- DW RSS page (https://corporate.dw.com/en/rss-feeds/a-68693346) offers feeds for subscription; it does not say whether headlines may be re-displayed on a third-party site, nor image or attribution terms. Unresolved, so not enabled.

## RSS lateness monitoring
`config/sources.json` `monitoring` flag on almasry, independentarabia, sky_tech. `scripts/ingest.py` records per source `newest_item` (feed timestamp), `newest_item_age_h` and `lateness` = fresh | publisher_late (>12h, `publisher_late_hours`) | fetch_failed. Old items keep their real dates. Tested offline with an injected fetch: `scripts/tests/ingest_offline_test.py` 11/11 (no network).

## Live version and rollback
Live site and remote main = 73439e5 (as recorded earlier; not re-checked against GitHub in this phase because external access is out of scope). Local annotated tag `stable-live-73439e5` created on 73439e5 after `git fsck` OK. `stable-pre-masterprompt2` = 4f317fd is the OLDER pre-master-prompt-2 state, not the live one. Restore tests: `git archive` of both tags extracts and the unit tests pass on 73439e5; `final-local-2026-12-07.tgz` extracts intact. A real rollback needs a push (token) and a Pages redeploy.

## Local simulation vs real GitHub
Not simulated locally: runner IPs being blocked by publishers, Pages source setting, existence of the `data` branch, OIDC deploy, real cron timing. `scripts/tests/simulate_workflow.sh` runs the real ingest against live feeds, so it was not run (no external collection allowed).
