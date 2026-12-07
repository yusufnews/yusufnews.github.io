const T={ar:{tag:"أخبارك من مصادرها، في مكان واحد.",go:"بحث",search:"ابحث في الأخبار…",latest:"آخر الأخبار",foot:"Yusuf News يجمع العناوين والروابط من مصادرها الأصلية ولا يملك محتواها.",sources:"المصادر",about:"عن الموقع",saved:"المحفوظة",follow:"تابع يوسف عزت",followP:"حسابات يوسف عزت الرسمية على منصات التواصل. اتبعها للتواصل المباشر ومتابعة جديده.",allLinks:"كل الروابط على Linktree",all:"الكل",read:"اقرأ من المصدر",pub:"نُشر",col:"جُمع",min:"د",nodata:"لا توجد أخبار مطابقة.",loading:"جارٍ التحميل…",fail:"تعذر تحميل البيانات.",upd:"آخر تحديث للبيانات",cnt:"خبر",anyCat:"كل الأقسام",anySrc:"كل المصادر",anyLang:"كل اللغات",sort:{new:"الأحدث",old:"الأقدم"},per:{"":"كل الفترات","1h":"آخر ساعة","24h":"آخر 24 ساعة","7d":"آخر 7 أيام","30d":"آخر 30 يومًا"},anyCtry:"كل الدول",img:"بصور فقط",nodup:"إخفاء المكرر",clear:"مسح كل الفلاتر",more:"عرض المزيد",srcok:"يعمل",srcbad:"فشل في آخر جلب",blocked:"محظور على الزواحف (لم نتجاوزه)",skipped:"متوقف (شروط الاستخدام)",off:"غير مفعّل",archive:"الأرشيف",stale:"البيانات قديمة: آخر تحديث ناجح منذ أكثر من 3 ساعات",total:"عدد الأخبار",st:"الحالة",site:"الموقع",aboutT:"عن Yusuf News",aboutP:"منصة لتجميع الأخبار من مصادر مفتوحة (RSS) مع الإسناد الكامل. نعرض العنوان وملخصًا قصيرًا ورابط المصدر فقط. تصنيف الأقسام واكتشاف الدولة آليان بالكلمات المفتاحية وقد يخطئان، ونوع المحتوى يظهر فقط عند وجود علامة في الرابط أو الوسوم أو العنوان أو من المصدر نفسه. الأخبار الفرنسية من مصدر واحد فقط حاليًا. تُحدَّث البيانات دوريًا عبر GitHub Actions، وقد يتأخر التحديث أو يتوقف أحيانًا، وتظهر الصفحة تحذيرًا عند تقادم البيانات.",savedE:"لم تحفظ أي خبر بعد.",top:"أبرز"},
en:{tag:"Your News. Your Sources. One Platform.",go:"Search",search:"Search news…",latest:"Latest",foot:"Yusuf News shows headlines and links from original publishers and does not own their content.",sources:"Sources",about:"About",saved:"Saved",follow:"Follow Yusuf Ezzat",followP:"Yusuf Ezzat's accounts on social platforms, for direct contact and updates.",allLinks:"All links on Linktree",all:"All",read:"Read at source",pub:"Published",col:"Collected",min:"min",nodata:"No matching news.",loading:"Loading…",fail:"Could not load data.",upd:"Data updated",cnt:"items",anyCat:"All sections",anySrc:"All sources",anyLang:"All languages",sort:{new:"Newest",old:"Oldest"},per:{"":"Any time","1h":"Last hour","24h":"Last 24 hours","7d":"Last 7 days","30d":"Last 30 days"},anyCtry:"All countries",img:"With images",nodup:"Hide duplicates",clear:"Clear all filters",more:"Show more",srcok:"OK",srcbad:"Failed on last fetch",blocked:"Blocks bots (not bypassed)",skipped:"Skipped (terms)",off:"Disabled",archive:"Archive",stale:"Data is stale: last successful update over 3 hours ago",total:"Items",st:"Status",site:"Site",aboutT:"About Yusuf News",aboutP:"A news aggregator built on open sources (RSS) with full attribution. We show the headline, a short snippet and the link to the source only. Category and country are assigned automatically from keywords and can be wrong. Content type shows only when the URL, tags, title or the source itself carries a marker. French news comes from a single source for now. Data is refreshed periodically by GitHub Actions; updates can be delayed or paused, and the page warns when data is stale.",savedE:"No saved articles yet.",top:"Top"}};
Object.assign(T.ar,{
 per:{"":"كل الفترات","1h":"آخر ساعة","6h":"آخر 6 ساعات","12h":"آخر 12 ساعة","24h":"آخر 24 ساعة","48h":"آخر 48 ساعة","7d":"آخر 7 أيام","30d":"آخر 30 يومًا",custom:"فترة مخصصة"},
 sort:{new:"الأحدث أولًا",old:"الأقدم أولًا",rel:"الأكثر صلة بالبحث"},relNeedsQ:"ترتيب الصلة يحتاج كلمة بحث",
 filters:"الفلاتر",clear:"مسح كل الفلاتر",fCat:"التصنيف",fCtry:"الدولة",fSrc:"المصادر",fLang:"اللغة",fPer:"الفترة",fCt:"نوع المحتوى",fMore:"إضافي",from:"من تاريخ",to:"إلى تاريخ",
 langs:{"":"كل اللغات",ar:"العربية",en:"الإنجليزية",fr:"الفرنسية",other:"لغات أخرى"},
 cts:{breaking:"أخبار عاجلة",regular:"أخبار عادية",analysis:"تقارير وتحليلات",official:"بيانات رسمية",interview:"مقابلات",opinion:"مقالات رأي"},
 ctNote:"النوع يظهر فقط عند وجود دليل في بيانات المصدر (قسم الرابط أو وسم الخبر أو عنوانه). «عادي» تعني عدم وجود علامة خاصة.",
 img:"أخبار بصور",vid:"أخبار بفيديو",off:"من مصادر رسمية",nodup:"إخفاء الأخبار المكررة",kw:"كلمات مفتاحية (افصل بفاصلة)",
 breaking:"عاجل",video:"فيديو",official:"رسمي",srcs:"مصادر",nsrc:"مصادر تناولت الخبر",
 sBreaking:"الأخبار العاجلة",sLatest:"أحدث الأخبار",sCat:"الأخبار حسب التصنيف",sCtry:"الأخبار حسب الدولة",noBreaking:"لا توجد أخبار عاجلة بدليل واضح في بيانات المصادر الآن.",
 viewAll:"عرض كل النتائج",refresh:"تحديث الأخبار",refreshed:"تم التحديث",noNew:"لا توجد بيانات أحدث الآن",checking:"جارٍ التحقق…",
 stTotal:"إجمالي الأخبار",stSrc:"المصادر النشطة",st24:"آخر 24 ساعة",stLast:"آخر تحديث ناجح",stCat:"التصنيفات",stCtry:"الدول المغطاة",
 of:"من",shown:"المعروض",results:"نتيجة",ruleSrc:"المصدر",
 stat:{enabled:"يعمل",blocked:"محظور على الزواحف (لم نتجاوزه)",skipped_terms:"متوقف (شروط الاستخدام)",no_feed:"لا يوجد feed متاح",terms_unclear:"متوقف: شروط إعادة الاستخدام غير واضحة",restricted:"متوقف: الشروط تقيّد الاستخدام",stale_feed:"متوقف: الـ feed قديم",date_without_time:"متوقف: التاريخ بلا وقت"},
 terms:"الشروط",lastOk:"آخر نجاح",fails:"إخفاقات متتالية",newn:"جديد",dupn:"مكرر",
 pageTitle:"Yusuf News | أخبار عالمية وعربية من مصادرها في مكان واحد"});
Object.assign(T.en,{
 per:{"":"Any time","1h":"Last hour","6h":"Last 6 hours","12h":"Last 12 hours","24h":"Last 24 hours","48h":"Last 48 hours","7d":"Last 7 days","30d":"Last 30 days",custom:"Custom range"},
 sort:{new:"Newest first",old:"Oldest first",rel:"Most relevant to search"},relNeedsQ:"Relevance sort needs a search term",
 filters:"Filters",clear:"Clear all filters",fCat:"Category",fCtry:"Country",fSrc:"Sources",fLang:"Language",fPer:"Time",fCt:"Content type",fMore:"More",from:"From date",to:"To date",
 langs:{"":"All languages",ar:"Arabic",en:"English",fr:"French",other:"Other languages"},
 cts:{breaking:"Breaking",regular:"Regular",analysis:"Reports & analysis",official:"Official statements",interview:"Interviews",opinion:"Opinion"},
 ctNote:"A type shows only when the source data proves it (URL section, feed tag or title marker). \"Regular\" means no special marker was found.",
 img:"With images",vid:"With video",off:"Official sources",nodup:"Hide duplicates",kw:"Keywords (comma separated)",
 breaking:"Breaking",video:"Video",official:"Official",srcs:"sources",nsrc:"sources covered this",
 sBreaking:"Breaking news",sLatest:"Latest news",sCat:"News by category",sCtry:"News by country",noBreaking:"No breaking news with clear evidence in the source data right now.",
 viewAll:"View all results",refresh:"Refresh news",refreshed:"Updated",noNew:"No newer data right now",checking:"Checking…",
 stTotal:"Total news",stSrc:"Active sources",st24:"Last 24 hours",stLast:"Last successful update",stCat:"Categories",stCtry:"Countries covered",
 of:"of",shown:"Shown",results:"results",ruleSrc:"Source",
 stat:{enabled:"Working",blocked:"Blocks bots (not bypassed)",skipped_terms:"Off (terms)",no_feed:"No feed available",terms_unclear:"Off: reuse terms unclear",restricted:"Off: terms restrict use",stale_feed:"Off: feed is stale",date_without_time:"Off: date without time"},
 terms:"Terms",lastOk:"Last success",fails:"Consecutive failures",newn:"new",dupn:"duplicate",
 pageTitle:"Yusuf News | News from world and Arab sources"});
const GL={ar:"تغطية أخرى للخبر",en:"Also covered by"};
const DATA=((document.querySelector("meta[name=yn-root]")||{}).content||"")+"data/";
let SAVED=[];try{SAVED=JSON.parse(localStorage.yn_saved_v2||"[]")}catch(e){}
const S={lang:localStorage.yn_lang||"ar",theme:localStorage.yn_theme||(matchMedia("(prefers-color-scheme:dark)").matches?"dark":"light"),data:null,saved:SAVED,limit:24,list:[],err:null,index:null,ctx:null,checked:null};
let cache={};
async function jget(path){const v=S.data&&S.data.manifest.files[path]?"?v="+S.data.manifest.files[path].sha256.slice(0,12):"";
 if(cache[path])return cache[path];const r=await fetch(DATA+path+v,{cache:"no-cache"});if(!r.ok)throw new Error(path+" "+r.status);return cache[path]=await r.json()}
const $=s=>document.querySelector(s),t=k=>T[S.lang][k];
const norm=YNF.norm;
const esc=s=>(s==null?"":String(s)).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
function ago(iso){const m=Math.max(0,(Date.now()-new Date(iso))/6e4);const f=new Intl.RelativeTimeFormat(S.lang,{numeric:"auto"});
 return m<60?f.format(-Math.round(m),"minute"):m<1440?f.format(-Math.round(m/60),"hour"):f.format(-Math.round(m/1440),"day")}
const full=iso=>iso?new Date(iso).toLocaleString(S.lang==="ar"?"ar-EG-u-nu-latn":"en-GB",{dateStyle:"medium",timeStyle:"short"}):"";
const sname=id=>{const s=S.data.sources[id];return s?(S.lang==="ar"?s.name_ar:s.name_en):id};
const cname=id=>{const c=S.data.catMap[id];return c?c[S.lang]:id};
const kname=id=>{const c=S.data.ctryMap[id];return c?c[S.lang]:id};
function route(){const h=location.hash.replace(/^#\/?/,"");const [p,qs]=h.split("?");return{p:p||"",q:new URLSearchParams(qs||"")}}
function go(p,q){const s=q.toString();location.hash="#/"+p+(s?"?"+s:"")}
function ctxNow(){return {now:Date.now(),sources:S.data.sources,cats:S.data.catMap,ctries:S.data.ctryMap}}
function apply(){document.documentElement.lang=S.lang;document.documentElement.dir=S.lang==="ar"?"rtl":"ltr";document.documentElement.dataset.theme=S.theme;
 document.querySelectorAll("[data-i]").forEach(e=>e.textContent=t(e.dataset.i));
 document.querySelectorAll("[data-iph]").forEach(e=>e.placeholder=t(e.dataset.iph));
 $("#social-f").innerHTML=socialHTML(S.lang,false);
 $("#lang").textContent=S.lang==="ar"?"EN":"عربي";
 if(!S.data||!S.data.cats)return;
 const r=route(),f=YNF.parse(r.q);if(r.p.startsWith("c/"))f.cat=[r.p.slice(2)];
 $("#country").innerHTML=`<option value="">${S.lang==="ar"?"كل الدول":"All countries"}</option>`+S.data.ctries.map(c=>`<option value="${c.id}">${c[S.lang]}</option>`).join("");$("#country").value=f.ctry.length===1?f.ctry[0]:"";
 $("#nav").innerHTML=[["",t("all")],...S.data.cats.map(c=>[c.id,c[S.lang]])].map(([k,l])=>`<a href="#/${k?"?cat="+k:""}" class="${(k&&f.cat.length===1&&f.cat[0]===k)||(!k&&!f.cat.length&&!r.p)?"on":""}">${l}</a>`).join("");
 $("#q").value=f.q}
const PT={ar:"أخبار",en:"News"};
function badges(a){const o=[];if(YNF.isBreaking(a,Date.now()))o.push(`<span class="bdg brk">${t("breaking")}</span>`);if(a.v)o.push(`<span class="bdg">${t("video")}</span>`);
 if((S.data.sources[a.source]||{}).official)o.push(`<span class="bdg">${t("official")}</span>`);return o.join("")}
function card(a,big,info){const sv=S.saved.some(x=>x.id===a.id);
 const gs=info&&a.group?info.groupSize[a.group]||1:1,rel=gs>1?(info.groupMembers[a.group]||[]).filter(x=>x.id!==a.id):[];
 const relH=rel.length?`<details class="rel"><summary>${t("nsrc")}: ${gs}</summary>${rel.map(x=>`<div><a href="${esc(x.url)}" target="_blank" rel="noopener nofollow">${esc(sname(x.source))}</a> · ${full(x.published)}</div>`).join("")}</details>`:"";
 const cn=(a.ctry||[]).slice(0,2).map(kname).join(" · ");
 return `<article class="card ${big?"big":""}">${a.image?`<img class="im" loading="lazy" decoding="async" src="${esc(a.image)}" alt="" referrerpolicy="no-referrer" onerror="this.remove()">`:""}<div class="b">
 <div class="meta">${badges(a)}<span class="tag">${esc(cname(a.category))}</span><span class="tag">${esc(cn)}</span>${gs>1?`<span class="tag">${gs} ${t("srcs")}</span>`:""}</div>
 <h3><a href="${esc(a.url)}" target="_blank" rel="noopener nofollow">${esc(a.title)}</a></h3>${a.summary&&a.summary!==a.title?`<p>${esc(a.summary.slice(0,150))}</p>`:""}${relH}
 <div class="ft"><span title="${t("pub")}: ${full(a.published)}${a.collected?" | "+t("col")+": "+full(a.collected):""}"><b>${esc(sname(a.source))}</b> · <time datetime="${esc(a.published)}">${full(a.published)}</time> · ${ago(a.published)}</span>
 <button class="save ${sv?"on":""}" data-id="${a.id}" aria-label="save" aria-pressed="${sv}">${sv?"★":"☆"}</button></div>
 <a class="rd" href="${esc(a.url)}" target="_blank" rel="noopener nofollow">${t("read")}</a></div></article>`}
async function loadIndex(){if(S.index)return S.index;S.index=(await jget("search/index.json")).articles;return S.index}
function minirow(a){return `<li><a href="${esc(a.url)}" target="_blank" rel="noopener nofollow">${esc(a.title)}</a> <small>${esc(sname(a.source))} · ${ago(a.published)}</small></li>`}
function setP(k,v){const r=route(),q=new URLSearchParams(r.q);let p=r.p;if(p.startsWith("c/")){q.set("cat",p.slice(2));p=""}
 v===""||v==null||v===false?q.delete(k):q.set(k,v);if(k==="per"&&v!=="custom"){q.delete("from");q.delete("to")}go(p.startsWith("day/")?p:"",q)}
function toggle(k,id){const f=YNF.parse(route().q);const r=route();let cur=r.p.startsWith("c/")&&k==="cat"?[r.p.slice(2)]:f[k].slice();const i=cur.indexOf(id);i>=0?cur.splice(i,1):cur.push(id);setP(k,cur.join(","))}
function chips(k,items,sel){return items.map(([id,l])=>`<button type="button" class="chip" data-tg="${k}" data-v="${id}" aria-pressed="${sel.includes(id)}">${esc(l)}</button>`).join("")}
function panel(f,counts){const n=YNF.activeCount(f),opts=(arr,cur)=>arr.map(([v,l])=>`<option value="${v}" ${v===cur?"selected":""}>${esc(l)}</option>`).join("");
 const srcIds=Object.keys(S.data.sources).filter(k=>S.data.sources[k].enabled).sort((a,b)=>sname(a).localeCompare(sname(b),S.lang));
 return `<details class="fp" id="fp" ${n>0?"open":""}><summary>${t("filters")}${n?` <b class="cnt">${n}</b>`:""}</summary><div class="fgrid">
 <fieldset><legend>${t("fCat")}</legend><div class="chips">${chips("cat",S.data.cats.map(c=>[c.id,c[S.lang]+(counts.cat[c.id]?" ("+counts.cat[c.id]+")":"")]),f.cat)}</div></fieldset>
 <fieldset><legend>${t("fCtry")}</legend><div class="chips">${chips("ctry",S.data.ctries.map(c=>[c.id,c[S.lang]+(counts.ctry[c.id]?" ("+counts.ctry[c.id]+")":"")]),f.ctry)}</div></fieldset>
 <fieldset><legend>${t("fCt")}</legend><div class="chips">${chips("ct",Object.entries(t("cts")),f.ct)}</div><small class="note">${t("ctNote")}</small></fieldset>
 <fieldset><legend>${t("fPer")}</legend><select id="f-per" aria-label="${t("fPer")}">${opts(Object.entries(t("per")),f.per)}</select>
  <div class="dr" ${f.per==="custom"?"":"hidden"}><label>${t("from")} <input type="date" id="f-from" value="${esc(f.from)}"></label><label>${t("to")} <input type="date" id="f-to" value="${esc(f.to)}"></label></div></fieldset>
 <fieldset><legend>${t("fLang")}</legend><select id="f-lang" aria-label="${t("fLang")}">${opts(Object.entries(t("langs")).map(([k,l])=>[k,l+(k&&counts.lang[k]===0?" (0)":"")]),f.lang)}</select></fieldset>
 <fieldset><legend>${t("fSrc")}${f.src.length?` (${f.src.length})`:""}</legend><details class="msel"><summary>${f.src.length?f.src.map(sname).slice(0,2).join("، ")+(f.src.length>2?"…":""):t("anySrc")}</summary><div class="sl">${srcIds.map(k=>`<label><input type="checkbox" data-tg="src" data-v="${k}" ${f.src.includes(k)?"checked":""}> ${esc(sname(k))}</label>`).join("")}</div></details></fieldset>
 <fieldset><legend>${t("fMore")}</legend><label><input type="checkbox" id="f-img" ${f.img?"checked":""}> ${t("img")}</label> <label><input type="checkbox" id="f-vid" ${f.vid?"checked":""}> ${t("vid")}</label> <label><input type="checkbox" id="f-off" ${f.off?"checked":""}> ${t("off")}</label> <label><input type="checkbox" id="f-nodup" ${f.nodup?"checked":""}> ${t("nodup")}</label>
  <input type="text" id="f-kw" value="${esc(f.kw.join(", "))}" placeholder="${t("kw")}" aria-label="${t("kw")}"></fieldset>
 <fieldset><legend>↕</legend><select id="f-sort" aria-label="sort">${opts(Object.entries(t("sort")),f.sort)}</select>${f.sort==="rel"&&!f.q?`<small class="note">${t("relNeedsQ")}</small>`:""}</fieldset>
 </div><button type="button" class="btn" id="clr">${t("clear")}</button></details>`}
function countsOf(list){const c={cat:{},ctry:{},lang:{ar:0,en:0,fr:0,other:0}};for(const a of list){c.cat[a.category]=(c.cat[a.category]||0)+1;for(const k of a.ctry||[])c.ctry[k]=(c.ctry[k]||0)+1;const l=a.lang==="ar"||a.lang==="en"||a.lang==="fr"?a.lang:"other";c.lang[l]++}return c}
function statsBar(){const st=S.data.stats,sx=S.data.status;const cn=Object.values(st.by_category).filter(x=>x>0).length,co=Object.entries(st.by_country).filter(([k,v])=>v>0&&k!=="INT"&&k!=="OTHER").length;
 const box=(n,l)=>`<div class="sb"><b>${n}</b><span>${l}</span></div>`;
 return `<section class="stats" aria-label="stats">${box(st.total.toLocaleString(S.lang==="ar"?"ar-EG-u-nu-latn":"en"),t("stTotal"))}${box(`${sx.sources_ok}/${sx.sources_enabled}`,t("stSrc"))}${box(st.last24h.toLocaleString(S.lang==="ar"?"ar-EG-u-nu-latn":"en"),t("st24"))}${box(`${cn}/${S.data.cats.length}`,t("stCat"))}${box(`${co}`,t("stCtry"))}${box(`<time datetime="${esc(sx.last_success_run)}">${ago(sx.last_success_run)}</time>`,t("stLast"))}
 <button class="btn" id="rf">${t("refresh")}</button><span class="rfmsg" id="rfm" aria-live="polite"></span></section>`}
async function refresh(){const m=$("#rfm");if(m)m.textContent=t("checking");
 try{const nm=await (await fetch(DATA+"manifest.json?"+Date.now(),{cache:"no-store"})).json();const changed=nm.generated!==S.data.manifest.generated;
  if(changed){S.data.manifest=nm;cache={};S.index=null;await loadMeta()}S.checked=new Date();await view();const m2=$("#rfm");if(m2)m2.textContent=(changed?t("refreshed"):t("noNew"))+" · "+S.checked.toLocaleTimeString(S.lang==="ar"?"ar-EG-u-nu-latn":"en-GB",{hour:"2-digit",minute:"2-digit"});if(changed)ticker()}
 catch(e){const m2=$("#rfm");if(m2)m2.textContent=t("fail")}}
async function loadMeta(){const [s,c,k,st,sx]=await Promise.all([jget("sources.json"),jget("categories.json"),jget("countries.json"),jget("stats.json"),jget("status.json")]);
 Object.assign(S.data,{sources:s.sources,cats:c.categories,ctries:k.countries,stats:st,status:sx,catMap:Object.fromEntries(c.categories.map(x=>[x.id,x])),ctryMap:Object.fromEntries(k.countries.map(x=>[x.id,x]))})}
function titleFor(r,f){const bits=[];if(f.q)bits.push(`"${f.q}"`);if(f.cat.length===1)bits.push(cname(f.cat[0]));if(f.ctry.length===1)bits.push(kname(f.ctry[0]));return bits.length?bits.join(" · "):t("latest")}
async function view(){if(!S.data||!S.data.cats)return;const r=route(),app=$("#app");
 if(r.p==="sources")return srcPage(app);
 if(r.p==="about")return app.innerHTML=`<div class="page"><h1>${t("aboutT")}</h1><p>${t("aboutP")}</p><section class="follow" aria-labelledby="fh"><h2 id="fh">${t("follow")}</h2><p>${t("followP")}</p><div class="socials">${socialHTML(S.lang,true)}</div><p><a href="${SOCIAL_ALL}" target="_blank" rel="noopener noreferrer">${t("allLinks")}</a></p></section></div>`;
 if(r.p.startsWith("c/")){const q=new URLSearchParams(r.q);q.set("cat",r.p.slice(2));return go("",q)}   // legacy category links
 const ae=document.activeElement,keep=ae&&ae.id&&["f-kw","q"].includes(ae.id)?{id:ae.id,s:ae.selectionStart}:null;
 const f=YNF.parse(r.q),n=YNF.activeCount(f),home=r.p===""&&n===0;
 let all,info,list,title=titleFor(r,f);
 try{
  if(r.p==="saved"){all=S.saved.slice().reverse();title=t("saved")}
  else if(r.p.startsWith("day/")){all=(await jget("days/"+r.p.slice(4)+".json")).articles;title=r.p.slice(4)}
  else all=home?(await jget("latest.json")).articles:await loadIndex();
 }catch(e){return app.innerHTML=`<div class="empty">${r.p.startsWith("day/")?t("nodata"):t("fail")}</div>`}
 const ctx=ctxNow();S.list=all;const res=YNF.run(all,r.p==="saved"?{...f,nodup:false}:f,ctx);list=res.items;info=res;
 const counts=S.index?countsOf(S.index):{cat:{},ctry:{},lang:{ar:1,en:1,fr:0,other:0}};
 const days=Object.keys(S.data.manifest.files).filter(k=>k.startsWith("days/")).map(k=>k.slice(5,15)).sort().reverse();
 const age=(Date.now()-new Date(S.data.manifest.generated))/36e5;
 let html=(home?statsBar():"")+panel(f,counts)+`<div class="bar2"><select id="dayp" aria-label="archive">${[["",t("archive")],...days.map(d=>[d,d])].map(([v,l])=>`<option value="${v}" ${v===(r.p.startsWith("day/")?r.p.slice(4):"")?"selected":""}>${l}</option>`).join("")}</select>
 <span class="status">${t("upd")}: ${full(S.data.manifest.generated)} · <b id="rc">${list.length}</b> ${t("results")}${age>3?` · <b class="bad">${t("stale")}</b>`:""}</span></div>`;
 if(!list.length)html+=`<div class="empty">${r.p==="saved"?t("savedE"):t("nodata")}${n?`<p><button class="btn" id="clr2">${t("clear")}</button></p>`:""}</div>`;
 else{
  let rest=list,lim=S.limit;
  if(home){
   const br=list.filter(a=>YNF.isBreaking(a,Date.now())).slice(0,6);
   html+=`<h2 class="sec">${t("sBreaking")}</h2>${br.length?`<div class="grid">${br.map(a=>card(a,false,info)).join("")}</div>`:`<p class="mute" id="nobrk">${t("noBreaking")}</p>`}`;
   const withImg=list.filter(a=>a.image);
   if(withImg.length>=3){const h=withImg.slice(0,3);rest=list.filter(a=>!h.includes(a));html+=`<h2 class="sec">${t("top")}</h2><div class="hero">${card(h[0],true,info)}<div style="display:grid;gap:14px">${card(h[1],false,info)}${card(h[2],false,info)}</div></div>`}
   html+=`<h2 class="sec">${t("sLatest")}</h2>`}
  else html+=`<h2 class="sec">${esc(title)}</h2>`;
  html+=`<div class="grid" id="res">${rest.slice(0,lim).map(a=>card(a,false,info)).join("")}</div>`;
  html+=`<div class="pager"><span class="mute">${t("shown")} ${Math.min(lim,rest.length)} ${t("of")} ${rest.length}</span>${rest.length>lim?` <button class="btn" id="more">${t("more")}</button>`:""}</div>`;
  if(home)html+=`<div id="bycat"></div><div id="byctry"></div>`}
 app.innerHTML=html;document.title=n||r.p?((n===1&&(f.cat.length===1||f.ctry.length===1))?(S.lang==="ar"?"أخبار "+title:title+" news"):title)+" | Yusuf News":t("pageTitle");
 if(keep){const el=document.getElementById(keep.id);if(el){el.focus();try{el.setSelectionRange(keep.s,keep.s)}catch(e){}}}
 if(home)sections(list,info);
 if(!S.index&&r.p!=="saved"&&!r.p.startsWith("day/"))loadIndex().then(()=>{if(route().p===r.p&&location.hash===("#/"+(r.p?r.p:"")+(r.q.toString()?"?"+r.q:""))||(!r.p&&!r.q.toString()))view()}).catch(()=>{})}
async function sections(latest,info){try{const idx=await loadIndex(),ctx=ctxNow();const all=YNF.run(idx,{...YNF.parse(""),nodup:true},ctx).items;
 const tile=(k,label,items,total)=>`<div class="tile"><h3><a href="#/?${k}">${esc(label)}</a> <small>(${total})</small></h3><ul>${items.map(minirow).join("")}</ul><a class="va" href="#/?${k}">${t("viewAll")}</a></div>`;
 const cats=S.data.cats.map(c=>[c,all.filter(a=>a.category===c.id)]).filter(([c,l])=>l.length).sort((a,b)=>b[1].length-a[1].length).slice(0,8);
 const bc=$("#bycat");if(bc)bc.innerHTML=`<h2 class="sec">${t("sCat")}</h2><div class="tiles">${cats.map(([c,l])=>tile("cat="+c.id,c[S.lang],l.slice(0,3),l.length)).join("")}</div>`;
 const cts=S.data.ctries.map(c=>[c,all.filter(a=>a.ctry.includes(c.id))]).filter(([c,l])=>l.length).sort((a,b)=>b[1].length-a[1].length).slice(0,8);
 const bk=$("#byctry");if(bk)bk.innerHTML=`<h2 class="sec">${t("sCtry")}</h2><div class="tiles">${cts.map(([c,l])=>tile("ctry="+c.id,c[S.lang],l.slice(0,3),l.length)).join("")}</div>`;
 const nb=$("#nobrk");if(nb&&!nb.dataset.done){const br=all.filter(a=>YNF.isBreaking(a,Date.now())).slice(0,6);if(br.length){nb.outerHTML=`<div class="grid">${br.map(a=>card(a,false,info)).join("")}</div>`}}
}catch(e){}}
async function srcPage(app){const st=S.data.status.sources||{},cnt=S.data.stats.by_source||{};
 const rows=Object.entries(S.data.sources).sort((a,b)=>(b[1].enabled-a[1].enabled)||a[0].localeCompare(b[0]));
 app.innerHTML=`<h2 class="sec">${t("sources")}</h2><div class="tw"><table class="src"><tr><th>${t("sources")}</th><th>${t("site")}</th><th>${t("st")}</th><th>${t("total")}</th><th>${t("newn")}/${t("dupn")}</th><th>${t("lastOk")}</th><th>${t("terms")}</th></tr>${rows.map(([k,v])=>{const x=st[k];
  const state=!v.enabled?(t("stat")[v.status]||t("off")):x&&x.ok?t("srcok"):t("srcbad");
  return `<tr><td>${esc(sname(k))}</td><td>${esc(v.site)}</td><td class="${v.enabled&&x&&x.ok?"ok":"bad"}">${state}</td><td>${cnt[k]||0}</td><td>${x&&v.enabled?`${x.added||0}/${x.duplicate||0}`:"-"}</td><td>${x&&x.last_success?ago(x.last_success):"-"}</td><td>${v.terms_url?`<a href="${esc(v.terms_url)}" target="_blank" rel="noopener nofollow">${esc(v.terms_status||"")}</a>`:esc(v.terms_status||"")}</td></tr>`}).join("")}</table></div>`}
async function ticker(){try{const items=(await jget("latest.json")).articles.slice(0,15);$("#ticker").hidden=!items.length;$("#track").innerHTML=items.map(a=>`<a href="${esc(a.url)}" target="_blank" rel="noopener nofollow">${esc(a.title)} <small>(${esc(sname(a.source))})</small></a>`).join("")}catch(e){}}
document.addEventListener("click",e=>{const sv=e.target.closest(".save");if(sv){const id=sv.dataset.id;
 if(S.saved.some(x=>x.id===id))S.saved=S.saved.filter(x=>x.id!==id);else{const a=S.list.find(x=>x.id===id);if(a)S.saved=[...S.saved,a]}
 localStorage.yn_saved_v2=JSON.stringify(S.saved);return view()}
 const ch=e.target.closest(".chip");if(ch)return toggle(ch.dataset.tg,ch.dataset.v);
 if(e.target.closest("#clr,#clr2")){const r=route();return go(r.p.startsWith("day/")?r.p:"",new URLSearchParams())}
 if(e.target.closest("#more")){S.limit+=24;return view()}
 if(e.target.closest("#rf"))return refresh()});
document.addEventListener("change",e=>{const el=e.target;if(!el.closest("#app"))return;
 if(el.dataset.tg==="src")return toggle("src",el.dataset.v);
 const m={"f-per":["per",()=>el.value],"f-lang":["lang",()=>el.value],"f-sort":["sort",()=>el.value==="new"?"":el.value],"f-from":["from",()=>el.value],"f-to":["to",()=>el.value],"f-img":["img",()=>el.checked?"1":""],"f-vid":["vid",()=>el.checked?"1":""],"f-off":["off",()=>el.checked?"1":""],"f-nodup":["nodup",()=>el.checked?"":"0"]}[el.id];
 if(m)setP(m[0],m[1]());
 if(el.id==="dayp")location.hash=el.value?"#/day/"+el.value:"#/"});
let kwT;document.addEventListener("input",e=>{if(e.target.id!=="f-kw")return;clearTimeout(kwT);const v=e.target.value.split(",").map(x=>x.trim()).filter(Boolean).join(",");kwT=setTimeout(()=>setP("kw",v),250)});
$("#lang").onclick=()=>{S.lang=S.lang==="ar"?"en":"ar";localStorage.yn_lang=S.lang;apply();if(S.data&&S.data.cats){ticker();view()}};
$("#theme").onclick=()=>{S.theme=S.theme==="dark"?"light":"dark";localStorage.yn_theme=S.theme;apply()};
$("#country").onchange=e=>{const r=route(),q=new URLSearchParams(r.q);if(r.p.startsWith("c/")){q.set("cat",r.p.slice(2))}e.target.value?q.set("ctry",e.target.value):q.delete("ctry");go("",q)};
$("#sf").onsubmit=e=>{e.preventDefault();const r=route(),q=new URLSearchParams(r.q),v=$("#q").value.trim();if(r.p.startsWith("c/")){q.set("cat",r.p.slice(2))}v?q.set("q",v):q.delete("q");go("",q)};
addEventListener("hashchange",()=>{S.limit=24;apply();view()});
apply();$("#app").innerHTML=`<div class="empty">${t("loading")}</div>`;
(async()=>{try{const manifest=await (await fetch(DATA+"manifest.json",{cache:"no-cache"})).json();S.data={manifest};await loadMeta();ticker();apply();view()}catch(e){console.error(e);$("#app").innerHTML=`<div class="empty">${t("fail")}</div>`}})();
;(function(){try{if("serviceWorker" in navigator&&location.protocol!=="file:"){const m=document.querySelector('meta[name="yn-root"]');navigator.serviceWorker.register((m?m.content:"./")+"sw.js").catch(()=>{})}}catch(e){}})();
