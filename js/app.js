const T={ar:{tag:"أخبارك من مصادرها، في مكان واحد.",go:"بحث",search:"ابحث في الأخبار…",latest:"آخر الأخبار",foot:"Yusuf News يجمع العناوين والروابط من مصادرها الأصلية ولا يملك محتواها.",sources:"المصادر",about:"عن الموقع",saved:"المحفوظة",all:"الكل",read:"اقرأ من المصدر",pub:"نُشر",col:"جُمع",min:"د",nodata:"لا توجد أخبار مطابقة.",loading:"جارٍ التحميل…",fail:"تعذر تحميل البيانات.",upd:"آخر تحديث للبيانات",cnt:"خبر",anyCat:"كل الأقسام",anySrc:"كل المصادر",anyLang:"كل اللغات",sort:{new:"الأحدث",old:"الأقدم"},more:"عرض المزيد",srcok:"يعمل",srcbad:"فشل في آخر جلب",total:"عدد الأخبار",st:"الحالة",site:"الموقع",aboutT:"عن Yusuf News",aboutP:"منصة لتجميع الأخبار من مصادر مفتوحة (RSS) مع الإسناد الكامل. نعرض العنوان وملخصًا قصيرًا ورابط المصدر فقط. التصنيف الحالي آلي مبدئي بالكلمات المفتاحية وقد يخطئ. هذه نسخة المرحلة 2 (واجهة)، والمزامنة الدورية على السيرفر لم تُفعّل بعد.",savedE:"لم تحفظ أي خبر بعد.",top:"أبرز"},
en:{tag:"Your News. Your Sources. One Platform.",go:"Search",search:"Search news…",latest:"Latest",foot:"Yusuf News shows headlines and links from original publishers and does not own their content.",sources:"Sources",about:"About",saved:"Saved",all:"All",read:"Read at source",pub:"Published",col:"Collected",min:"min",nodata:"No matching news.",loading:"Loading…",fail:"Could not load data.",upd:"Data updated",cnt:"items",anyCat:"All sections",anySrc:"All sources",anyLang:"All languages",sort:{new:"Newest",old:"Oldest"},more:"Show more",srcok:"OK",srcbad:"Failed on last fetch",total:"Items",st:"Status",site:"Site",aboutT:"About Yusuf News",aboutP:"A news aggregator built on open sources (RSS) with full attribution. We show the headline, a short snippet and the link to the source only. Classification is currently automatic and keyword-based, so it can be wrong. This is the Phase 2 (frontend) build; scheduled server-side sync is not enabled yet.",savedE:"No saved articles yet.",top:"Top"}};
const COUNTRIES={"":{ar:"كل الدول",en:"All countries"},EG:{ar:"مصر",en:"Egypt"},SA:{ar:"السعودية",en:"Saudi Arabia"},ARAB:{ar:"العالم العربي",en:"Arab World"},INT:{ar:"دولي",en:"International"}};
const CATS={general:{ar:"عام",en:"General"},politics:{ar:"سياسة",en:"Politics"},economy:{ar:"اقتصاد",en:"Economy"},tech:{ar:"تقنية وذكاء اصطناعي",en:"Tech & AI"},health:{ar:"صحة",en:"Health"},education:{ar:"تعليم",en:"Education"},sports:{ar:"رياضة",en:"Sports"},security:{ar:"أمن وحوادث",en:"Security"}};
const GL={ar:"تغطية أخرى للخبر",en:"Also covered by"};
const S={lang:localStorage.yn_lang||"ar",theme:localStorage.yn_theme||(matchMedia("(prefers-color-scheme:dark)").matches?"dark":"light"),data:null,saved:JSON.parse(localStorage.yn_saved||"[]"),limit:24};
const $=s=>document.querySelector(s),t=k=>T[S.lang][k];
const norm=s=>(s||"").toLowerCase().replace(/[\u064B-\u065F\u0670\u0640]/g,"").replace(/[أإآ]/g,"ا").replace(/ى/g,"ي").replace(/ة/g,"ه");
const esc=s=>(s||"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
function ago(iso){const m=Math.max(0,(Date.now()-new Date(iso))/6e4);const f=new Intl.RelativeTimeFormat(S.lang,{numeric:"auto"});
 return m<60?f.format(-Math.round(m),"minute"):m<1440?f.format(-Math.round(m/60),"hour"):f.format(-Math.round(m/1440),"day")}
const full=iso=>new Date(iso).toLocaleString(S.lang==="ar"?"ar-EG":"en-GB",{dateStyle:"medium",timeStyle:"short",timeZone:"Asia/Riyadh"});
const sname=id=>S.data.sources[id][S.lang];
function route(){const h=location.hash.replace(/^#\/?/,"");const [p,qs]=h.split("?");return{p:p||"",q:new URLSearchParams(qs||"")}}
function apply(){document.documentElement.lang=S.lang;document.documentElement.dir=S.lang==="ar"?"rtl":"ltr";document.documentElement.dataset.theme=S.theme;
 document.querySelectorAll("[data-i]").forEach(e=>e.textContent=t(e.dataset.i));
 document.querySelectorAll("[data-iph]").forEach(e=>e.placeholder=t(e.dataset.iph));
 $("#lang").textContent=S.lang==="ar"?"EN":"عربي";
 $("#country").innerHTML=Object.entries(COUNTRIES).map(([k,v])=>`<option value="${k}">${v[S.lang]}</option>`).join("");$("#country").value=localStorage.yn_country||"";
 const r=route();$("#nav").innerHTML=[["", t("all")],...Object.entries(CATS).map(([k,v])=>[k,v[S.lang]])].map(([k,l])=>`<a href="#/${k?"c/"+k:""}" class="${(r.p==="c/"+k||(!k&&(r.p===""||r.p==="search")))?"on":""}">${l}</a>`).join("")}
function card(a,big){const sv=S.saved.includes(a.id);const rt=Math.max(1,Math.round((a.title+" "+a.summary).split(/\s+/).length/200));
 const rel=a.group?S.data.articles.filter(x=>x.group===a.group&&x.id!==a.id):[];
 const relH=rel.length?`<details class="rel"><summary>${GL[S.lang]} (${rel.length})</summary>${rel.map(x=>`<div><a href="${esc(x.url)}" target="_blank" rel="noopener nofollow">${esc(sname(x.source))}</a> · ${full(x.published)}</div>`).join("")}</details>`:"";
 return `<article class="card ${big?"big":""}">${a.image?`<img class="im" loading="lazy" src="${esc(a.image)}" alt="" referrerpolicy="no-referrer" onerror="this.remove()">`:""}<div class="b">
 <div class="meta"><span class="tag">${CATS[a.category][S.lang]}</span><span class="tag">${COUNTRIES[a.country][S.lang]}</span></div>
 <h3><a href="${esc(a.url)}" target="_blank" rel="noopener nofollow">${esc(a.title)}</a></h3>${a.summary&&a.summary!==a.title?`<p>${esc(a.summary.slice(0,150))}</p>`:""}
 ${relH}<div class="ft"><span title="${t("pub")}: ${full(a.published)} | ${t("col")}: ${full(a.collected)}"><b>${esc(sname(a.source))}</b> · ${ago(a.published)}</span>
 <button class="save ${sv?"on":""}" data-id="${a.id}" aria-label="save" aria-pressed="${sv}">${sv?"★":"☆"}</button></div></div></article>`}
function view(){if(!S.data)return;const r=route(),app=$("#app");let list=S.data.articles.slice();
 const ctry=localStorage.yn_country||"";
 if(r.p==="sources")return srcPage(app);if(r.p==="about")return app.innerHTML=`<div class="page"><h1>${t("aboutT")}</h1><p>${t("aboutP")}</p></div>`;
 let title=t("latest");
 if(r.p.startsWith("c/")){const c=r.p.slice(2);list=list.filter(a=>a.category===c);title=CATS[c]?CATS[c][S.lang]:""}
 if(r.p==="saved"){list=list.filter(a=>S.saved.includes(a.id));title=t("saved")}
 if(ctry)list=list.filter(a=>a.country===ctry);
 const q=r.q.get("q");if(q){const n=norm(q).split(/\s+/).filter(Boolean);list=list.filter(a=>{const h=norm(a.title+" "+a.summary);return n.every(w=>h.includes(w))});title=`"${esc(q)}"`}
 const src=r.q.get("src")||"",lang=r.q.get("lang")||"",sort=r.q.get("sort")||"new";
 if(src)list=list.filter(a=>a.source===src);if(lang)list=list.filter(a=>a.lang===lang);
 if(sort==="old")list.reverse();
 const base=(r.p?"#/"+r.p+"?":"#/?"),mk=(k,v)=>{const p=new URLSearchParams(r.q);v?p.set(k,v):p.delete(k);return "#/"+r.p+"?"+p};
 const opts=(arr,cur)=>arr.map(([v,l])=>`<option value="${v}" ${v===cur?"selected":""}>${l}</option>`).join("");
 const f=`<div class="filters"><select data-k="src" aria-label="source">${opts([["",t("anySrc")],...Object.keys(S.data.sources).map(k=>[k,sname(k)])],src)}</select>
 <select data-k="lang" aria-label="language">${opts([["",t("anyLang")],["ar","العربية"],["en","English"]],lang)}</select>
 <select data-k="sort" aria-label="sort">${opts([["new",t("sort").new],["old",t("sort").old]],sort)}</select></div>`;
 const st=`<div class="status">${t("upd")}: ${full(S.data.generated)} · ${list.length} ${t("cnt")}</div>`;
 let html=f+st;
 if(!list.length)html+=`<div class="empty">${r.p==="saved"?t("savedE"):t("nodata")}</div>`;
 else{const showHero=!q&&!src&&!lang&&sort==="new"&&r.p==="";const withImg=list.filter(a=>a.image);
  let rest=list;
  if(showHero&&withImg.length>=3){const h=withImg.slice(0,3);rest=list.filter(a=>!h.includes(a));html+=`<h2 class="sec">${t("top")}</h2><div class="hero">${card(h[0],true)}<div style="display:grid;gap:14px">${card(h[1])}${card(h[2])}</div></div>`}
  html+=`<h2 class="sec">${title}</h2><div class="grid">${rest.slice(0,S.limit).map(a=>card(a)).join("")}</div>`;
  if(rest.length>S.limit)html+=`<div class="pager"><button class="btn" id="more">${t("more")}</button></div>`}
 app.innerHTML=html;
 app.querySelectorAll(".filters select").forEach(s=>s.onchange=()=>{location.hash=mk(s.dataset.k,s.value)});
 const m=$("#more");if(m)m.onclick=()=>{S.limit+=24;view()}}
function srcPage(app){const st=Object.fromEntries(S.data.status.map(x=>[x.source,x]));
 app.innerHTML=`<h2 class="sec">${t("sources")}</h2><table class="src"><tr><th>${t("sources")}</th><th>${t("site")}</th><th>${t("st")}</th><th>${t("total")}</th></tr>${Object.entries(S.data.sources).map(([k,v])=>`<tr><td>${esc(v[S.lang])}</td><td>${esc(v.site)}</td><td class="${st[k]&&st[k].ok?"ok":"bad"}">${st[k]&&st[k].ok?t("srcok"):t("srcbad")}</td><td>${st[k]?st[k].count:0}</td></tr>`).join("")}</table>`}
function ticker(){const items=S.data.articles.slice(0,15);$("#ticker").hidden=!items.length;$("#track").innerHTML=items.map(a=>`<a href="${esc(a.url)}" target="_blank" rel="noopener nofollow">${esc(a.title)} <small>(${esc(sname(a.source))})</small></a>`).join("")}
document.addEventListener("click",e=>{const b=e.target.closest(".save");if(!b)return;const id=b.dataset.id;S.saved=S.saved.includes(id)?S.saved.filter(x=>x!==id):[...S.saved,id];localStorage.yn_saved=JSON.stringify(S.saved);view()});
$("#lang").onclick=()=>{S.lang=S.lang==="ar"?"en":"ar";localStorage.yn_lang=S.lang;apply();if(S.data){ticker();view()}};
$("#theme").onclick=()=>{S.theme=S.theme==="dark"?"light":"dark";localStorage.yn_theme=S.theme;apply()};
$("#country").onchange=e=>{localStorage.yn_country=e.target.value;S.limit=24;view()};
$("#sf").onsubmit=e=>{e.preventDefault();const q=$("#q").value.trim();location.hash=q?"#/search?q="+encodeURIComponent(q):"#/"};
addEventListener("hashchange",()=>{S.limit=24;apply();view()});
apply();$("#app").innerHTML=`<div class="empty">${t("loading")}</div>`;
fetch("data/articles.json",{cache:"no-cache"}).then(r=>{if(!r.ok)throw 0;return r.json()}).then(d=>{S.data=d;ticker();apply();view()}).catch(()=>{$("#app").innerHTML=`<div class="empty">${t("fail")}</div>`});
