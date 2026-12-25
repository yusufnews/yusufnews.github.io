# Changelog (local working tree, unpublished; HEAD 4f317fd is what is live)

## Master prompt 2 (local only)
- 28 enabled sources (10 original + 18 feed_published/conditional); terms recorded per source in config/sources.json. CNN, Science off (stale / date without time). RT Arabic, Arab News stay off.
- Per-source stats, groups.json (multi-source events), gzip handling.
- 15 categories + All (config/categories.json), 17 countries (config/countries.json), content types (breaking, analysis, interview, opinion, official, video), languages, periods incl. custom range, relevance sort (default newest), keyword search AR/EN.
- New filter engine js/filters.js, rewritten js/app.js, dashboard stats, filter chips panel, pagination.
- SEO: sitemap.xml, robots.txt, landing pages c/<id>/ and country/<id>/, JSON-LD.
- Mobile fixes: tap targets >= 32px, non-sticky header on small/short screens.
- Tests: see docs/TEST-REPORT.md. Source review: docs/SOURCES-REVIEW.md.
- Stable backup before changes: /downloads/yusufnews-backups/stable-pre-phase6-1425.tgz

## 2026-12-25 — إضافة مصادر
- أُعيد فحص المرشحين العرب المعطّلين (20) ومرشحين جدد (35+17 رابطاً بديلاً).
- فُعّل مصدران جديدان: القدس العربي (qudsarabi)، عربي21 (arabi21) — المفعّل 35 ← 37.
- الوكالة الوطنية للإعلام (nna) تستجيب لكن عناصرها قديمة، بقيت معطّلة stale_feed.
- الجزيرة نت وCNN عربية وأخبار 24 تعمل لكن شروط إعادة الاستخدام غير واضحة، بقيت معطّلة terms_unclear وفق السياسة.
- فُعّلت بقرار يوسف 2026-12-25 أربعة مصادر تعمل لكن شروط إعادة استخدامها غير واضحة: الجزيرة نت (ajar)، CNN عربية (cnnar)، أخبار 24 (akhbaar24)، آر تي عربية (rtar، موسومة إعلاماً حكومياً أجنبياً) — عرض عنوان ومقتطف ورابط فقط، والمفعّل 37 ← 41. تحقق الجلب: 25/20/50/100 عنصراً مقبولاً على التوالي بلا رفض.
