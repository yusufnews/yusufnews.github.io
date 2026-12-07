const T={ar:{tag:"أخبارك من مصادرها، في مكان واحد.",go:"بحث",search:"ابحث في الأخبار…",latest:"آخر الأخبار",foot:"Yusuf News يجمع العناوين والروابط من مصادرها الأصلية ولا يملك محتواها.",sources:"المصادر",about:"عن الموقع",saved:"المحفوظة",all:"الكل",read:"اقرأ من المصدر",pub:"نُشر",col:"جُمع",min:"د",nodata:"لا توجد أخبار مطابقة.",loading:"جارٍ التحميل…",fail:"تعذر تحميل البيانات.",upd:"آخر تحديث للبيانات",cnt:"خبر",anyCat:"كل الأقسام",anySrc:"كل المصادر",anyLang:"كل اللغات",sort:{new:"الأحدث",old:"الأقدم"},more:"عرض المزيد",srcok:"يعمل",srcbad:"فشل في آخر جلب",blocked:"محظور على الزواحف (لم نتجاوزه)",skipped:"متوقف (شروط الاستخدام)",off:"غير مفعّل",archive:"الأرشيف",stale:"البيانات قديمة: آخر تحديث ناجح منذ أكثر من 3 ساعات",total:"عدد الأخبار",st:"الحالة",site:"الموقع",aboutT:"عن Yusuf News",aboutP:"منصة لتجميع الأخبار من مصادر مفتوحة (RSS) مع الإسناد الكامل. نعرض العنوان وملخصًا قصيرًا ورابط المصدر فقط. التصنيف الحالي آلي مبدئي بالكلمات المفتاحية وقد يخطئ. هذه نسخة المرحلة 2 (واجهة)، والمزامنة الدورية على السيرفر لم تُفعّل بعد.",savedE:"لم تحفظ أي خبر بعد.",top:"أبرز"},
en:{tag:"Your News. Your Sources. One Platform.",go:"Search",search:"Search news…",latest:"Latest",foot:"Yusuf News shows headlines and links from original publishers and does not own their content.",sources:"Sources",about:"About",saved:"Saved",all:"All",read:"Read at source",pub:"Published",col:"Collected",min:"min",nodata:"No matching news.",loading:"Loading…",fail:"Could not load data.",upd:"Data updated",cnt:"items",anyCat:"All sections",anySrc:"All sources",anyLang:"All languages",sort:{new:"Newest",old:"Oldest"},more:"Show more",srcok:"OK",srcbad:"Failed on last fetch",blocked:"Blocks bots (not bypassed)",skipped:"Skipped (terms)",off:"Disabled",archive:"Archive",stale:"Data is stale: last successful update over 3 hours ago",total:"Items",st:"Status",site:"Site",aboutT:"About Yusuf News",aboutP:"A news aggregator built on open sources (RSS) with full attribution. We show the headline, a short snippet and the link to the source only. Classification is currently automatic and keyword-based, so it can be wrong. This is the Phase 2 (frontend) build; scheduled server-side sync is not enabled yet.",savedE:"No saved articles yet.",top:"Top"}};
const COUNTRIES={"":{ar:"كل الدول",en:"All countries"},EG:{ar:"مصر",en:"Egypt"},SA:{ar:"السعودية",en:"Saudi Arabia"},ARAB:{ar:"العالم العربي",en:"Arab World"},INT:{ar:"دولي",en:"International"}};
const CATS={general:{ar:"عام",en:"General"},politics:{ar:"سياسة",en:"Politics"},economy:{ar:"اقتصاد",en:"Economy"},tech:{ar:"تقنية وذكاء اصطناعي",en:"Tech & AI"},health:{ar:"صحة",en:"Health"},education:{ar:"تعليم",en:"Education"},sports:{ar:"رياضة",en:"Sports"},security:{ar:"أمن وحوادث",en:"Security"}};
const GL={ar:"تغطية أخرى للخبر",en:"Also covered by"};
const DATA="data/";
let SAVED=[];try{SAVED=JSON.parse(localStorage.yn_saved_v2||"[]")}catch(e){}
const S={lang:localStorage.yn_lang||"ar",theme:localStorage.yn_theme||(matchMedia("(prefers-color-scheme:dark)").matches?"dark":"light"),data:null,saved:SAVED,limit:24,list:[],err:null};
const cache={};
async function jget(path){const v=S.data&&S.data.manifest.files[path]?"?v="+S.data.manifest.files[path].sha256.slice(0,12):"";
 if(cache[path])return cache[path];const r=await fetch(DATA+path+v,{cache:"no-cache"});if(!r.ok)throw new Error(path+" "+r.status);return cache[path]=await r.json()}
const $=s=>document.querySelector(s),t=k=>T[S.lang][k];
const norm=s=>(s||"").toLowerCase().replace(/[\u064B-\u065F\u0670\u0640]/g,"").replace(/[أإآ]/g,"ا").replace(/ى/g,"ي").replace(/ة/g,"ه");
const esc=s=>(s||"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
function ago(iso){const m=Math.max(0,(Date.now()-new Date(iso))/6e4);const f=new Intl.RelativeTimeFormat(S.lang,{numeric:"auto"});
 return m<60?f.format(-Math.round(m),"minute"):m<1440?f.format(-Math.round(m/60),"hour"):f.format(-Math.round(m/1440),"day")}
const full=iso=>new Date(iso).toLocaleString(S.lang==="ar"?"ar-EG":"en-GB",{dateStyle:"medium",timeStyle:"short",timeZone:"Asia/Riyadh"});
const sname=id=>{const s=S.data.sources[id];return s?(S.lang==="ar"?s.name_ar:s.name_en):id};
function route(){const h=location.hash.replace(/^#\/?/,"");const [p,qs]=h.split("?");return{p:p||"",q:new URLSearchParams(qs||"")}}
function apply(){document.documentElement.lang=S.lang;document.documentElement.dir=S.lang==="ar"?"rtl":"ltr";document.documentElement.dataset.theme=S.theme;
 document.querySelectorAll("[data-i]").forEach(e=>e.textContent=t(e.dataset.i));
 document.querySelectorAll("[data-iph]").forEach(e=>e.placeholder=t(e.dataset.iph));
 $("#lang").textContent=S.lang==="ar"?"EN":"عربي";
 $("#country").innerHTML=Object.entries(COUNTRIES).map(([k,v])=>`<option value="${k}">${v[S.lang]}</option>`).join("");$("#country").value=localStorage.yn_country||"";
 const r=route();$("#nav").innerHTML=[["", t("all")],...Object.entries(CATS).map(([k,v])=>[k,v[S.lang]])].map(([k,l])=>`<a href="#/${k?"c/"+k:""}" class="${(r.p==="c/"+k||(!k&&(r.p===""||r.p==="search")))?"on":""}">${l}</a>`).join("")}
function card(a,big){const sv=S.saved.some(x=>x.id===a.id);
 const rel=a.group?S.list.filter(x=>x.group===a.group&&x.id!==a.id):[];
 const relH=rel.length?`<details class="rel"><summary>${GL[S.lang]} (${rel.length})</summary>${rel.map(x=>`<div><a href="${esc(x.url)}" target="_blank" rel="noopener nofollow">${esc(sname(x.source))}</a> · ${full(x.published)}</div>`).join("")}</details>`:"";
 const cat=CATS[a.category]?CATS[a.category][S.lang]:"",cn=COUNTRIES[a.country]?COUNTRIES[a.country][S.lang]:"";
 return `<article class="card ${big?"big":""}">${a.image?`<img class="im" loading="lazy" src="${esc(a.image)}" alt="" referrerpolicy="no-referrer" onerror="this.remove()">`:""}<div class="b">
 <div class="meta"><span class="tag">${cat}</span><span class="tag">${cn}</span></div>
 <h3><a href="${esc(a.url)}" target="_blank" rel="noopener nofollow">${esc(a.title)}</a></h3>${a.summary&&a.summary!==a.title?`<p>${esc(a.summary.slice(0,150))}</p>`:""}${relH}
 <div class="ft"><span title="${t("pub")}: ${full(a.published)}${a.collected?" | "+t("col")+": "+full(a.collected):""}"><b>${esc(sname(a.source))}</b> · ${ago(a.published)}</span>
 <button class="save ${sv?"on":""}" data-id="${a.id}" aria-label="save" aria-pressed="${sv}">${sv?"★":"☆"}</button></div></div></article>`}
async function loadList(r){const ctry=localStorage.yn_country||"";
 if(r.p==="saved")return S.saved.slice().reverse();
 if(r.p==="search"||r.q.get("q"))return (await jget("search/recent.json")).articles;
 if(r.p.startsWith("day/"))return (await jget("days/"+r.p.slice(4)+".json")).articles;
 if(r.p.startsWith("c/"))return (await jget("feeds/category-"+r.p.slice(2)+".json")).articles;
 if(ctry)return (await jget("feeds/country-"+ctry+".json")).articles;
 return (await jget("latest.json")).articles}
async function view(){if(!S.data)return;const r=route(),app=$("#app");
 if(r.p==="sources")return srcPage(app);
 if(r.p==="about")return app.innerHTML=`<div class="page"><h1>${t("aboutT")}</h1><p>${t("aboutP")}</p></div>`;
 let list;try{list=(await loadList(r)).slice()}catch(e){return app.innerHTML=`<div class="empty">${r.p.startsWith("day/")?t("nodata"):t("fail")}</div>`}
 S.list=list;const ctry=localStorage.yn_country||"";let title=t("latest");
 if(r.p.startsWith("c/")){const c=r.p.slice(2);title=CATS[c]?CATS[c][S.lang]:"";if(ctry)list=list.filter(a=>a.country===ctry)}
 if(r.p.startsWith("day/"))title=r.p.slice(4);
 if(r.p==="saved"){title=t("saved")}
 if((r.p==="search"||r.q.get("q"))&&ctry)list=list.filter(a=>a.country===ctry);
 const q=r.q.get("q");if(q){const n=norm(q).split(/\s+/).filter(Boolean);list=list.filter(a=>{const h=norm(a.title+" "+(a.summary||""));return n.every(w=>h.includes(w))});title=`"${esc(q)}"`}
 const src=r.q.get("src")||"",lang=r.q.get("lang")||"",sort=r.q.get("sort")||"new";
 if(src)list=list.filter(a=>a.source===src);if(lang)list=list.filter(a=>a.lang===lang);
 list.sort((x,y)=>sort==="old"?x.published.localeCompare(y.published):y.published.localeCompare(x.published));
 const mk=(k,v)=>{const p=new URLSearchParams(r.q);v?p.set(k,v):p.delete(k);return "#/"+r.p+"?"+p};
 const opts=(arr,cur)=>arr.map(([v,l])=>`<option value="${v}" ${v===cur?"selected":""}>${l}</option>`).join("");
 const days=Object.keys(S.data.manifest.files).filter(k=>k.startsWith("days/")).map(k=>k.slice(5,15)).sort().reverse();
 const f=`<div class="filters"><select data-k="src" aria-label="source">${opts([["",t("anySrc")],...Object.keys(S.data.sources).filter(k=>S.data.sources[k].enabled).map(k=>[k,sname(k)])],src)}</select>
 <select data-k="lang" aria-label="language">${opts([["",t("anyLang")],["ar","العربية"],["en","English"]],lang)}</select>
 <select data-k="sort" aria-label="sort">${opts([["new",t("sort").new],["old",t("sort").old]],sort)}</select>
 <select id="dayp" aria-label="archive">${opts([["",t("archive")],...days.map(d=>[d,d])],r.p.startsWith("day/")?r.p.slice(4):"")}</select></div>`;
 const age=(Date.now()-new Date(S.data.manifest.generated))/36e5;
 const st=`<div class="status">${t("upd")}: ${full(S.data.manifest.generated)} · ${list.length} ${t("cnt")}${age>3?` · <b class="bad">${t("stale")}</b>`:""}</div>`;
 let html=f+st;
 if(!list.length)html+=`<div class="empty">${r.p==="saved"?t("savedE"):t("nodata")}</div>`;
 else{const showHero=!q&&!src&&!lang&&sort==="new"&&r.p===""&&!ctry;const withImg=list.filter(a=>a.image);let rest=list;
  if(showHero&&withImg.length>=3){const h=withImg.slice(0,3);rest=list.filter(a=>!h.includes(a));html+=`<h2 class="sec">${t("top")}</h2><div class="hero">${card(h[0],true)}<div style="display:grid;gap:14px">${card(h[1])}${card(h[2])}</div></div>`}
  html+=`<h2 class="sec">${title}</h2><div class="grid">${rest.slice(0,S.limit).map(a=>card(a)).join("")}</div>`;
  if(rest.length>S.limit)html+=`<div class="pager"><button class="btn" id="more">${t("more")}</button></div>`}
 app.innerHTML=html;
 app.querySelectorAll(".filters select[data-k]").forEach(s=>s.onchange=()=>{location.hash=mk(s.dataset.k,s.value)});
 $("#dayp").onchange=e=>{location.hash=e.target.value?"#/day/"+e.target.value:"#/"};
 const m=$("#more");if(m)m.onclick=()=>{S.limit+=24;view()}}
async function srcPage(app){let st;try{st=await jget("status.json")}catch(e){st={sources:{}}}
 app.innerHTML=`<h2 class="sec">${t("sources")}</h2><table class="src"><tr><th>${t("sources")}</th><th>${t("site")}</th><th>${t("st")}</th><th>${t("total")}</th></tr>${Object.entries(S.data.sources).map(([k,v])=>{const x=st.sources[k];
  const state=v.status==="blocked"?t("blocked"):v.status==="skipped_terms"?t("skipped"):!v.enabled?t("off"):x&&x.ok?t("srcok"):t("srcbad");
  return `<tr><td>${esc(sname(k))}</td><td>${esc(v.site)}</td><td class="${x&&x.ok&&v.enabled?"ok":"bad"}">${state}</td><td>${x?x.items:0}</td></tr>`}).join("")}</table>`}
async function ticker(){try{const items=(await jget("latest.json")).articles.slice(0,15);$("#ticker").hidden=!items.length;$("#track").innerHTML=items.map(a=>`<a href="${esc(a.url)}" target="_blank" rel="noopener nofollow">${esc(a.title)} <small>(${esc(sname(a.source))})</small></a>`).join("")}catch(e){}}
document.addEventListener("click",e=>{const b=e.target.closest(".save");if(!b)return;const id=b.dataset.id;
 if(S.saved.some(x=>x.id===id))S.saved=S.saved.filter(x=>x.id!==id);else{const a=S.list.find(x=>x.id===id);if(a)S.saved=[...S.saved,a]}
 localStorage.yn_saved_v2=JSON.stringify(S.saved);view()});
$("#lang").onclick=()=>{S.lang=S.lang==="ar"?"en":"ar";localStorage.yn_lang=S.lang;apply();if(S.data){ticker();view()}};
$("#theme").onclick=()=>{S.theme=S.theme==="dark"?"light":"dark";localStorage.yn_theme=S.theme;apply()};
$("#country").onchange=e=>{localStorage.yn_country=e.target.value;S.limit=24;view()};
$("#sf").onsubmit=e=>{e.preventDefault();const q=$("#q").value.trim();location.hash=q?"#/search?q="+encodeURIComponent(q):"#/"};
addEventListener("hashchange",()=>{S.limit=24;apply();view()});
apply();$("#app").innerHTML=`<div class="empty">${t("loading")}</div>`;
(async()=>{try{const manifest=await (await fetch(DATA+"manifest.json",{cache:"no-cache"})).json();S.data={manifest,sources:null};
 S.data.sources=(await jget("sources.json")).sources;ticker();apply();view()}catch(e){$("#app").innerHTML=`<div class="empty">${t("fail")}</div>`}})();
