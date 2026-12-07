# Search-index split study (local, 2026-12-07)

Articles in index: 1910 (30-day window). Single file: raw 1451 KB, gzip 366 KB.

| Split | shards | sum raw KB | sum gzip KB | largest shard raw KB | duplicate entries |
|---|---|---|---|---|---|
| by country | 19 | 1634 | 410 | 331 | 227 |
| by category | 15 | 1451 | 368 | 346 | 0 |

Findings:
- Search (all news), the facet counts in the filter panel and the home sections all need every article, so a visitor would load every shard: the total is not smaller (gzip sum is equal or larger, plus 15-19 requests instead of 1).
- Country split duplicates articles that carry two countries (they must be de-duplicated again in the browser).
- Only single-country or single-category views would load less (largest shard about a quarter of the file), but multi-select filters (e.g. ctry=SA,AE + cat) would need several shards and a merge.
- Cost of the single file is the gzip size GitHub Pages sends (about 350 KB), which is within the 400 KB gzip budget; the raw 1 MB budget is a proxy for parse time.
Decision: not split now (no clear gain, extra complexity). Keep one file, keep the gzip budget (400 KB) as the binding limit, set the raw guard to 1.6 MB, and keep the 30-day window so the size is bounded. If the gzip size passes 400 KB, split by recency (recent + archive), not by country. This override of the 1 MB raw limit is flagged for Yusuf's confirmation.

## Update 2026-12-07 (supersedes any "raw guard 1.6MB" wording above)
- The 1.6MB raw limit is **NOT approved**. The test limit stays 1MB raw / 400KB gzip. Local index: 1451KB raw, ~354-366KB gzip, 1910 items, so the raw check FAILS.
- Growth finding: live inflow is ~988 items/day (stats.json last24h). About 760 bytes raw / 190 bytes gzip per item, so 400KB gzip is ~2100 items = 2 days of inflow. A 30-day window means ~30,000 items = ~22MB raw / ~5.7MB gzip. A fixed byte limit cannot hold with a time window; the index must be bounded by item count or recency.
- Options (awaiting Yusuf's decision, nothing implemented): A) cap at newest N items (~2000); B) recent index (3 days) + per-day files already served at #/day/YYYY-MM-DD; C) shorter summaries + A; D) shorter window. Dropping redundant fields saves only ~6KB gzip; splitting by country/category is worse (410KB / 368KB).

## الخيار B – منفّذ ومختبر محليًا (2026-12-07، بموافقة يوسف)
- **المعمارية**: search/index.json = أحدث 1200 خبر فقط (settings: search_days=3، search_max_items=1200) مع الحقل from (أقدم خبر مضمّن). الأخبار الأقدم تُبحث عبر ملفات days/YYYY-MM-DD.json الموجودة أصلًا، تُحمَّل عند الطلب (زر "حمّل أخبارًا أقدم"، يومان لكل ضغطة)، وتلقائيًا فقط لما فلتر التاريخ (مخصص/48h/7d/30d) يتجاوز نطاق الفهرس. الدمج بالـ id (بلا تكرار) وترتيب الأحدث أولًا. بلا backend ولا خدمات خارجية.
- **قبل/بعد (نفس البيانات المحلية 1910 خبر → الآن 2097 مخزّن)**: الفهرس قبل 1451KB raw / 354-366KB gzip لـ1910 خبر (وكان سينمو لنحو 22MB raw مع نافذة 30 يوم)؛ بعد 913KB raw / 229KB gzip ثابت تقريبًا مهما زاد التدفق. أول فتح ~14 طلب و~291KB gzip (حسب archive_test).
- **الاختبارات**: scripts/tests/archive_test.py 16/16 (لا فقد، لا تكرار، ترتيب، بحث قديم/حديث، عدّادات). اختبار ui_test كشف ثغرة حقيقية (فلتر "أمس" كان يعيد 0 لأن الفهرس لا يغطيه) وأُصلحت بـ coverRange ثم 60/60.
- **قيود**: ملف اليوم الواحد قد يكون كبيرًا (~260KB gzip لأكثر الأيام ازدحامًا محليًا) فتحميل الأرشيف مكلف نسبيًا؛ البحث النصي في الأقدم يحتاج ضغطة زر؛ عدّادات الفلاتر وبلاطات الصفحة الرئيسية تعتمد على الفهرس الحديث حتى يُحمَّل الأرشيف.
- **قرار بنية**: سقف 1200 (وليس 1800) لأن 1800 = 1341KB raw. حد raw<1MB وgzip<400KB كلاهما يُختبر ويتحقق.
- الحد 1.6MB **غير معتمد** ولم يُستخدم.
