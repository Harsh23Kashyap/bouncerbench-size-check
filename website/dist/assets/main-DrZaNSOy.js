(function(){const n=document.createElement("link").relList;if(n&&n.supports&&n.supports("modulepreload"))return;for(const r of document.querySelectorAll('link[rel="modulepreload"]'))o(r);new MutationObserver(r=>{for(const a of r)if(a.type==="childList")for(const i of a.addedNodes)i.tagName==="LINK"&&i.rel==="modulepreload"&&o(i)}).observe(document,{childList:!0,subtree:!0});function e(r){const a={};return r.integrity&&(a.integrity=r.integrity),r.referrerPolicy&&(a.referrerPolicy=r.referrerPolicy),r.crossOrigin==="use-credentials"?a.credentials="include":r.crossOrigin==="anonymous"?a.credentials="omit":a.credentials="same-origin",a}function o(r){if(r.ep)return;r.ep=!0;const a=e(r);fetch(r.href,a)}})();const Y=520,P=64,te=24,ge=56,le=64;function Fe(s){const n=window.innerWidth<640?640:432,e=l=>P+l*(Y-P-te),o=l=>n-le-l*(n-ge-le),r=l=>l.map(([C,w],d)=>`${d?"L":"M"}${e(C).toFixed(1)} ${o(w).toFixed(1)}`).join(""),a=e(s.rate),i=[0,.5,1].map(l=>`
    <line class="ch-grid" x1="${P}" x2="${Y-te}" y1="${o(l)}" y2="${o(l)}"/>
    <text class="ch-tick" x="${P-8}" y="${o(l)+4}" text-anchor="end">${l}</text>
    <text class="ch-tick" x="${e(l)}" y="${n-le+20}" text-anchor="middle">${l}</text>`).join(""),m=o(s.codexRecall),g=o(s.controlRecall),h=s.rate+144/(Y-P-te),v=[...s.controlA,...s.length].filter(([l])=>l>=s.rate&&l<=h).map(([,l])=>l),x=Math.min(m,o(Math.max(s.codexRecall,...v)))-12,u=x-(window.innerWidth<640?28:22);return`<svg viewBox="0 0 ${Y} ${n}" role="img" aria-labelledby="ch-title ch-desc">
    <title id="ch-title">Recall on incorrect patches against false-bounce rate</title>
    <desc id="ch-desc">Two size-only rules drawn as curves, Codex CLI as one point above them at its own false-bounce rate.</desc>
    ${i}
    <line class="ch-axis" x1="${P}" x2="${Y-te}" y1="${o(0)}" y2="${o(0)}"/>
    <line class="ch-axis" x1="${P}" x2="${P}" y1="${o(0)}" y2="${o(1)}"/>
    <line class="ch-chance" x1="${e(0)}" y1="${o(0)}" x2="${e(1)}" y2="${o(1)}"/>
    <path class="ch-length" d="${r(s.length)}"/>
    <path class="ch-control" d="${r(s.controlA)}"/>
    <line class="ch-rate" x1="${a}" x2="${a}" y1="${o(0)}" y2="${o(1)}"/>
    <line class="ch-gap" x1="${a+12}" x2="${a+12}" y1="${m}" y2="${g}"/>
    <line class="ch-gap" x1="${a+6}" x2="${a+18}" y1="${m}" y2="${m}"/>
    <line class="ch-gap" x1="${a+6}" x2="${a+18}" y1="${g}" y2="${g}"/>
    <text class="ch-gap-label" x="${a+24}" y="${x}">gap ${s.gapLabel}</text>
    <circle class="ch-control-dot" cx="${a}" cy="${g}" r="6"/>
    <circle class="ch-codex" cx="${a}" cy="${m}" r="8"/>
    <text class="ch-label-codex" x="${a+24}" y="${u}">Codex CLI</text>
    <line class="ch-control" x1="${e(.56)}" x2="${e(.64)}" y1="${o(.22)}" y2="${o(.22)}"/>
    <text class="ch-label-ctl" x="${e(.67)}" y="${o(.22)+5}">control A</text>
    <line class="ch-length" x1="${e(.56)}" x2="${e(.64)}" y1="${o(.12)}" y2="${o(.12)}"/>
    <text class="ch-label-len" x="${e(.67)}" y="${o(.12)+5}">control B, length</text>
    <text class="ch-tick" x="${a-6}" y="${ge-20}">Codex CLI's rate ${s.rateLabel}</text>
    <text class="ch-axis-label" x="${(P+Y-te)/2}" y="${n-16}" text-anchor="middle">False-bounce rate on correct patches</text>
    <text class="ch-axis-label" transform="translate(18 ${(ge+n-le)/2}) rotate(-90)" text-anchor="middle">Recall on incorrect patches</text>
  </svg>`}function Oe(s){const n=window.innerWidth<640,e=n?520:440,o=n?176:124,r=24,a=n?40:34,i=24,m=i+s.length*a+48,g=-.1,h=.7,v=l=>o+(l-g)/(h-g)*(e-o-r),x=[0,.2,.4,.6].map(l=>`
    <line class="ch-grid" x1="${v(l)}" x2="${v(l)}" y1="${i}" y2="${i+s.length*a}"/>
    <text class="ch-tick" x="${v(l)}" y="${i+s.length*a+18}" text-anchor="middle">${l}</text>`).join(""),u=s.map(([l,C,w,d],$)=>{const p=i+$*a+a/2+6;return`
    <text class="tc-name" x="0" y="${p+5}">${l}</text>
    <line class="tc-ci" x1="${v(Number(w))}" x2="${v(Number(d))}" y1="${p}" y2="${p}"/>
    <circle class="ch-codex" cx="${v(Number(C))}" cy="${p}" r="6"/>
    <text class="ch-tick" x="${v(Number(C))}" y="${p-12}" text-anchor="middle">${C} (${w} to ${d})</text>`}).join("");return`<div class="chart-scroll" role="region" aria-label="Youden J by patch-length third" tabindex="0"><svg class="tc" viewBox="0 0 ${e} ${m}" role="img" aria-label="Codex CLI Youden J with 95% intervals: ${s.map(([l,C,w,d])=>`${l} ${C} (${w} to ${d})`).join("; ")}">
    ${x}
    <line class="ch-axis" x1="${v(0)}" x2="${v(0)}" y1="${i}" y2="${i+s.length*a}"/>
    ${u}
    <text class="ch-axis-label" x="${e/2}" y="${m-6}" text-anchor="middle">Youden J: true minus false bounce rate, 95% interval</text>
  </svg></div>`}function Pe(s,n){const a=window.innerWidth<640?46:42,i=8,m=i+s.length*a+48,g=.5,h=u=>8+u/g*488+8,v=[0,.1,.2,.3,.4,.5].map(u=>`
    <line class="ch-grid" x1="${h(u)}" x2="${h(u)}" y1="${i+24}" y2="${i+s.length*a}"/>
    <text class="ch-tick" x="${h(u)}" y="${i+s.length*a+22}" text-anchor="middle">${u}</text>`).join(""),x=s.map((u,l)=>{const C=i+l*a+16,w=C+18;let d="";if(u.lo!==void 0&&u.hi!==void 0){const p=h(Number(u.lo)),S=h(Number(u.hi));d=u.range?`<rect class="fc-range" x="${p.toFixed(1)}" y="${w-6}" width="${(S-p).toFixed(1)}" height="12" rx="2"/>`:`<line class="tc-ci" x1="${p.toFixed(1)}" x2="${S.toFixed(1)}" y1="${w}" y2="${w}"/>`}const $=u.value!==void 0?`<circle class="ch-codex" cx="${h(Number(u.value)).toFixed(1)}" cy="${w}" r="${window.innerWidth<640?8:6}"/>`:"";return`
    <text class="tc-name" x="8" y="${C}">${u.name}</text>
    <text class="fc-val" x="512" y="${C}" text-anchor="end">${u.note}</text>
    ${d}${$}`}).join("");return`<div class="chart-scroll" role="region" aria-label="Checks of the Codex CLI gap" tabindex="0"><svg class="tc fc" viewBox="0 0 520 ${m}" role="img" aria-label="Codex CLI gap under each check: ${s.map(u=>`${u.name}, ${u.note}`).join("; ")}">
    ${v}
    <line class="fc-ref" x1="${h(Number(n))}" x2="${h(Number(n))}" y1="${i+24}" y2="${i+s.length*a}"/>
    ${x}
    <text class="ch-axis-label" x="${520/2}" y="${m-4}" text-anchor="middle">Codex CLI recall minus the best control</text>
  </svg></div>`}function He(s,n){const e=window.innerWidth<640,o=[["macro F",""],["score",""],["recall",""],["false","bounces"]],r=132,a=e?54:56,i=24,m=32,g=52,h=o.length*a,v=[["Table III, output","out"],["Table II, input","in"]],x=g+s.length*i,u=e?r+h:r+2*h+m,l=e?2*x+24:x,C=(d,$,p)=>n.some(([S,_,I])=>S===d&&_===$&&I===p),w=v.map(([d,$],p)=>{const S=e?r:r+p*(h+m),_=e?p*(x+24):0,I=o.map(([q,E],U)=>`<text class="rg-head" x="${S+U*a+a/2}" y="${_+g-(E?24:8)}" text-anchor="middle">${q}${E?`<tspan x="${S+U*a+a/2}" dy="16">${E}</tspan>`:""}</text>`).join(""),A=s.map(([q],E)=>o.map((U,H)=>`<rect class="${C($,q,H)?"rg-on":"rg-cell"}" x="${S+H*a+4}" y="${_+g+E*i+4}" width="${a-8}" height="${i-8}" rx="2"/>`).join("")).join(""),M=e||p===0?s.map(([,q],E)=>`<text class="rg-name" x="0" y="${_+g+E*i+i/2+5}">${q}</text>`).join(""):"";return`<text class="rg-title" x="${e?0:S+4}" y="${_+14}">${d}</text>${I}${A}${M}`}).join("");return`<svg class="rg" viewBox="0 0 ${u} ${l}" role="img" aria-label="The 48 cells of Tables II and III, 6 bouncers by 4 metrics in each table, all re-scored equal to the printed values; the 5 cells in the table above are marked">${w}</svg>`}async function We(){const s=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!s.ok)throw new Error(`the server answered HTTP ${s.status}`);let n;try{n=await s.json()}catch{throw new Error("the file is not valid JSON")}if(n.schema!==1||!Array.isArray(n.claims)||!Array.isArray(n.cases)||!n.cohort||!n.curves)throw new Error("the file does not have the expected fields");return n}function Le(s,n,e,o){const r={schema:1,package_version:e.package_version,data_sha256:e.data_sha256,claim_ids:o,exported_at:new Date().toISOString(),...n},a=new Blob([JSON.stringify(r,null,1)],{type:"application/json"}),i=document.createElement("a");i.href=URL.createObjectURL(a),i.download=s,i.click(),window.setTimeout(()=>URL.revokeObjectURL(i.href),1e3)}const ae=window.matchMedia("(prefers-reduced-motion: reduce)");class ze{constructor(n,e,o,r){this.steps=n,this.intervalMs=e,this.onStep=o,this.onState=r,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(ae.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(n){this.step=Math.max(0,Math.min(n,this.steps-1)),this.onStep(this.step)}stop(n){window.clearInterval(this.timer),this.timer=void 0,this.onState(n)}}function De(s,n){try{const e=localStorage.getItem(s);if(!e)return n;const o=JSON.parse(e);return typeof o=="object"&&o!==null?{...n,...o}:n}catch{return n}}function Ee(s,n){try{localStorage.setItem(s,JSON.stringify(n))}catch{}}const D=168,se=16,oe=84;function Ue(s,n,e,o=1e3){const r="http://www.w3.org/2000/svg",a=s.map(d=>d.log_chars),i=Math.min(...a),m=Math.max(...a),g=d=>se+(d-i)/(m-i)*(o-2*se),h=document.createElementNS(r,"svg");h.setAttribute("viewBox",`0 0 ${o} ${D}`),h.setAttribute("class","strip-svg"),h.setAttribute("role","img");const v=document.createElementNS(r,"rect");v.setAttribute("class","strip-shade"),v.setAttribute("y","8"),v.setAttribute("height",String(D-16)),h.append(v);const x={incBounce:[],incAccept:[],corBounce:[],corAccept:[]};for(const d of s){const $=g(d.log_chars).toFixed(1),p=d.decisions.codex===1;d.incorrect?(p?x.incBounce:x.incAccept).push(`M${$} ${oe-2}V${p?16:52}`):(p?x.corBounce:x.corAccept).push(`M${$} ${oe+2}V${p?D-16:D-52}`)}for(const[d,$]of Object.entries(x)){const p=document.createElementNS(r,"path");p.setAttribute("d",$.join("")),p.setAttribute("class",d.endsWith("Bounce")?"tick-codex":"tick-other"),h.append(p)}const u=document.createElementNS(r,"line");u.setAttribute("x1",String(se)),u.setAttribute("x2",String(o-se)),u.setAttribute("y1",String(oe)),u.setAttribute("y2",String(oe)),u.setAttribute("class","strip-sill"),h.append(u);const l=document.createElementNS(r,"line");l.setAttribute("class","strip-threshold"),l.setAttribute("y1","8"),l.setAttribute("y2",String(D-8)),h.append(l);const C=document.createElementNS(r,"circle");C.setAttribute("r","7"),C.setAttribute("class","strip-marker"),C.setAttribute("visibility","hidden"),h.append(C);const w=s.filter(d=>!d.incorrect).sort((d,$)=>$.log_chars-d.log_chars);return h.addEventListener("click",d=>{const $=h.getBoundingClientRect(),p=(d.clientX-$.left)/$.width*o,_=(d.clientY-$.top)/$.height*D<oe?1:0;let I=null,A=1/0;for(const M of s){if(M.incorrect!==_)continue;const q=Math.abs(g(M.log_chars)-p);q<A&&(A=q,I=M)}I&&A<24&&e(I)}),{svg:h,setThreshold(d){const $=s.filter(A=>Math.round(A.length_rate*n)<=d),p=$.filter(A=>!A.incorrect).length,S=p===n?i:w[p].log_chars,_=g(S);return l.setAttribute("x1",_.toFixed(1)),l.setAttribute("x2",_.toFixed(1)),v.setAttribute("x",_.toFixed(1)),v.setAttribute("width",Math.max(0,o-se-_).toFixed(1)),{incorrect:$.filter(A=>A.incorrect).length,correct:p}},mark(d){const $=d?s.find(p=>p.id===d):void 0;if(!$){C.setAttribute("visibility","hidden");return}C.setAttribute("cx",g($.log_chars).toFixed(1)),C.setAttribute("cy",String($.incorrect?10:D-10)),C.setAttribute("visibility","visible")}}}const xe="bouncerbench-size-check",Ve="django__django-11333",Je=()=>window.innerWidth<640?3:14,Ye={theme:"system",repo:"all",truth:"all",outcome:"all"},f=document.querySelector("main"),de=document.querySelector("#load"),G=document.querySelector("#status"),Ae=document.querySelector("#error"),Ge=document.querySelector("#error-detail"),T={download:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 15V3"/><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5"/></svg>',play:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 5a2 2 0 0 1 3.008-1.728l11.997 6.998a2 2 0 0 1 .003 3.458l-12 7A2 2 0 0 1 5 19z"/></svg>',pause:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="14" y="3" width="5" height="18" rx="1"/><rect x="5" y="3" width="5" height="18" rx="1"/></svg>',reset:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/></svg>',pin:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 17v5"/><path d="M9 10.76a2 2 0 0 1-1.11 1.79l-1.78.9A2 2 0 0 0 5 15.24V16a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-.76a2 2 0 0 0-1.11-1.79l-1.78-.9A2 2 0 0 1 15 10.76V7a1 1 0 0 1 1-1 2 2 0 0 0 0-4H8a2 2 0 0 0 0 4 1 1 0 0 1 1 1z"/></svg>',diff:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 22a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h8a2.4 2.4 0 0 1 1.704.706l3.588 3.588A2.4 2.4 0 0 1 20 8v12a2 2 0 0 1-2 2z"/><path d="M9 10h6"/><path d="M12 13V7"/><path d="M9 17h6"/></svg>',arrowDown:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 5v14"/><path d="m19 12-7 7-7-7"/></svg>',x:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 6 6 18"/><path d="m6 6 12 12"/></svg>'},k=s=>s.replace(/[&<>"']/g,n=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"})[n]),W=s=>new Intl.NumberFormat("en").format(s),X=s=>Number(s.replace(/,/g,""));let L=De(xe,Ye);function je(s){s==="system"?document.documentElement.removeAttribute("data-theme"):document.documentElement.setAttribute("data-theme",s),document.querySelectorAll("[data-theme-choice]").forEach(n=>n.setAttribute("aria-pressed",String(n.dataset.themeChoice===s)))}["system","light","dark"].includes(L.theme)||(L={...L,theme:"system"});je(L.theme);document.querySelectorAll("[data-theme-choice]").forEach(s=>s.addEventListener("click",()=>{L={...L,theme:s.dataset.themeChoice},je(L.theme),Ee(xe,L)}));const K=document.querySelector(".nav__toggle"),ye=s=>{K.setAttribute("aria-expanded",String(s)),K.textContent=s?"Close":"Menu",document.documentElement.classList.toggle("menu-open",s)};K.addEventListener("click",()=>ye(K.getAttribute("aria-expanded")!=="true"));document.querySelectorAll(".nav__links a").forEach(s=>s.addEventListener("click",()=>ye(!1)));document.addEventListener("keydown",s=>{s.key==="Escape"&&K.getAttribute("aria-expanded")==="true"&&(ye(!1),K.focus())});function Xe(s){if(ae.matches||!document.documentElement.classList.contains("m-enter"))return;[...s.querySelectorAll("#hero-findings > *")].forEach((e,o)=>e.style.setProperty("--enter-delay",`${o*60}ms`)),s.classList.add("is-entering"),window.setTimeout(()=>{s.classList.remove("is-entering"),s.classList.add("is-entered")},1200)}function Ke(){const s=[...document.querySelectorAll(".nav__links a")],n=s.map(o=>document.querySelector(o.getAttribute("href"))).filter(o=>!!o);if(!("IntersectionObserver"in window)||!n.length)return;const e=new IntersectionObserver(o=>{for(const r of o)r.isIntersecting&&s.forEach(a=>{a.getAttribute("href")===`#${r.target.id}`?a.setAttribute("aria-current","true"):a.removeAttribute("aria-current")})},{rootMargin:"-45% 0px -50% 0px"});n.forEach(o=>e.observe(o))}async function Qe(){try{await import(new URL("kit/moments/moments.js",document.baseURI).href)}catch{document.querySelectorAll("[data-moment]").forEach(s=>s.classList.add("mo-safe"))}}const Me=()=>new Promise(s=>window.setTimeout(s,0));async function Ze(s){const n=new Map(s.claims.map(t=>[t.id,t])),e=(t,c)=>{const b=n.get(t);if(!b||b.display_values[c]===void 0)throw new Error(`claim ${t} value ${c} missing`);return b.display_values[c]},o=s.cohort.codex_false_bounce_rate,r=s.cohort.correct,a=t=>t.control_a_rate<=o+1e-12,i=new Map(s.cases.map(t=>[t.id,t])),m=i.get(Ve)??s.cases[0],g=[...new Set(s.cases.map(t=>t.repo))].sort(),h=t=>`<span class="label-tag">Evidence: ${k(n.get(t)?.label??"")}</span>`,v=t=>{const c=t.tests;return`${c.f2p_pass} of ${c.f2p_pass+c.f2p_fail} fail-to-pass tests pass; ${W(c.p2p_pass)} of ${W(c.p2p_pass+c.p2p_fail)} pass-to-pass tests pass`},x=t=>`${Math.round(t*r)} of ${r}`,u=t=>`<ul class="diffstat" aria-label="Files changed by the patch">${t.files.map(b=>{const B=b.added+b.removed,y=5,ie=B?Math.round(b.added/B*y):0,Ce=Array.from({length:y},(F,O)=>`<span class="${O<ie?"add":B?"del":""}"></span>`).join("");return`<li><span class="path">${k(b.path)}</span><span class="counts">+${W(b.added)} / -${W(b.removed)}</span><span class="bar" aria-hidden="true">${Ce}</span></li>`}).join("")}</ul>`,l=t=>t.decisions.codex?`<span class="call-stamp">bounced${t.forced?" (tool error, forced bounce)":""}</span>`:"accepted",C=t=>a(t)?'<span class="call-ctl">bounced</span>':"accepted",w=t=>t.incorrect?"incorrect (at least one SWE-bench test fails)":"correct (every SWE-bench test passes)",d=t=>t.url.split("/").pop(),$=window.innerWidth<640?360:600,p=56,S=`
  <section class="section" id="strip" aria-labelledby="strip-title">
    <div class="wrap">
      <h2 id="strip-title">The ${e("C1",0)} evaluation patches of the study, by length</h2>
      <p class="section-lead">One tick per agent patch, shortest on the left. Incorrect patches stand above the line, correct ones hang below; long ticks are the ones Codex CLI bounced. The shaded band is what control B, patch length alone, bounces.</p>
      <div class="strip-frame" data-ui="strip">
        <ul class="strip-legend">
          <li><i class="key-codex"></i>Codex CLI bounced</li>
          <li><i class="key-other"></i>Codex CLI accepted</li>
          <li><i class="key-ctl"></i>control B threshold</li>
        </ul>
        <div id="strip-host"></div>
        <div class="strip-controls">
          <label for="threshold">False-bounce budget for control B, length alone
            <input id="threshold" type="range" min="0" max="${r}" step="1" value="${Math.round(o*r)}">
          </label>
          <button class="btn btn--secondary" type="button" id="play">${T.play}<span>Play the sweep</span></button>
          <button class="btn btn--secondary" type="button" id="reset">${T.reset}<span>Reset the sweep</span></button>
        </div>
        <p class="strip-readout" id="readout" aria-live="polite"></p>
        <p class="t-label" id="playstate">Sweep not started</p>
      </div>
    </div>
  </section>

  <section class="section" id="paper" data-moment="pinned-chapters" aria-labelledby="paper-title">
    <div class="wrap mo-pc__grid">
      <div class="mo-pc__text">
        <h2 id="paper-title">The BouncerBench paper on ${e("C6",0)} output and ${e("C6",2)} input tasks</h2>
        <ol class="mo-pc__steps">
          <li class="mo-pc__step">
            <h3>Bouncers refuse bad tickets and bad patches</h3>
            <p>An input bouncer refuses a ticket too vague to solve; an output bouncer refuses an agent's patch that is wrong. The tasks come from SWE-bench Verified.</p>
            <figure class="mo-pc__visual mo-pc__visual--lit" aria-label="Flow of one task through the two bouncers">
              <div class="flow" data-ui="flow">
                <p class="flow__step"><span class="t-label">Ticket, judged by the input bouncer</span><strong>${e("C6",2)} input tasks, ${e("C6",3)} rated vague</strong></p>
                <span class="flow__arrow">${T.arrowDown}</span>
                <p class="flow__step"><span class="t-label">Agent patch, judged by the output bouncer</span><strong>${e("C6",0)} output tasks, ${e("C6",1)} fail a test</strong></p>
                <span class="flow__arrow">${T.arrowDown}</span>
                <p class="flow__step"><span class="t-label">The output bouncer's call</span><span class="flow__out"><b class="call-ctl">accept</b><b class="call-stamp">bounce</b></span></p>
              </div>
            </figure>
          </li>
          <li class="mo-pc__step">
            <h3>BouncerBench scores for bouncing bad items and sparing good ones</h3>
            <p>A patch is incorrect when any fail-to-pass or pass-to-pass test fails. Each bouncer gets macro F, the paper's O-Score, recall on bad items and false bounces on good ones.</p>
            <figure class="mo-pc__visual mo-pc__visual--lit" aria-label="How one output bouncer call is scored">
              <div class="sg-wrap"><div class="scoregrid" data-ui="scores">
                <span></span><span class="t-label">Bouncer bounced</span><span class="t-label">Bouncer accepted</span>
                <span class="t-label">Incorrect patch</span><p class="cell cell--hit"><b>True bounce</b>counts toward recall</p><p class="cell">Missed<b>wrong patch let through</b></p>
                <span class="t-label">Correct patch</span><p class="cell cell--false"><b>False bounce</b>good work refused</p><p class="cell">Spared<b>good patch kept</b></p>
              </div></div>
            </figure>
          </li>
        </ol>
      </div>
      <div class="mo-pc__visuals frame"></div>
    </div>
  </section>

  <section class="section" id="repro" aria-labelledby="repro-title">
    <div class="wrap">
      <h2 id="repro-title">Re-scoring Tables II and III from the released labels</h2>
      <div class="split">
        <div>
          <p>We ran no model. The authors released every bouncer's call on every task, and our own metric code re-scored them: all ${e("C5",0)} cells of Tables II and III match at the printed precision. ${h("C5")}</p>
          <ul class="rows rows--small">
            <li><span>Rows re-scored</span><span>every row of Table II (input bouncers) and Table III (output bouncers: ${Object.values(s.bouncers).join(", ")})</span></li>
            <li><span>Metric code</span><span>written from the paper's definitions; on the development slice it agreed with scikit-learn's macro F and recall</span></li>
            <li><span>Rows shown</span><span>the two the study builds on, Codex CLI as an output bouncer and o4-mini as an input bouncer</span></li>
          </ul>
          <p><a class="link link--tap" href="https://arxiv.org/abs/2506.17812">Read the paper on arXiv</a></p>
        </div>
        <div class="repro-frame" data-ui="repro">
          <div class="repro-wrap" role="region" aria-label="Reproduced rows of Tables II and III" tabindex="0"><table class="repro">
            <thead><tr><th scope="col">Row and metric</th><th scope="col">Paper</th><th scope="col">Ours</th></tr></thead>
            <tbody>
              <tr><th scope="row">Codex CLI, macro F (III)</th><td>${e("C5",1)}</td><td>${e("C5",1)}</td></tr>
              <tr><th scope="row">Codex CLI, O-Score (III)</th><td>${e("C5",2)}</td><td>${e("C5",2)}</td></tr>
              <tr><th scope="row">Codex CLI, recall (III)</th><td>${e("C5",3)}</td><td>${e("C5",3)}</td></tr>
              <tr><th scope="row">Codex CLI, false bounces (III)</th><td>${e("C5",4)}</td><td>${e("C5",4)}</td></tr>
              <tr><th scope="row">o4-mini input, macro F (II)</th><td>${e("C5",5)}</td><td>${e("C5",5)}</td></tr>
            </tbody>
          </table></div>
          <ul class="strip-legend">
            <li><i class="key-rg"></i>re-scored value equals the printed one</li>
            <li><i class="key-codex"></i>printed in the table above</li>
          </ul>
          ${He(Object.entries(s.bouncers),[["out","codex",0],["out","codex",1],["out","codex",2],["out","codex",3],["in","o4-mini",0]])}
        </div>
      </div>
    </div>
  </section>

  <section class="section" id="study" aria-labelledby="study-title">
    <div class="wrap">
      <h2 id="study-title">The study: output bouncers against size and embedding controls on ${e("C1",0)} evaluation tasks</h2>
      <div class="split">
        <div>
          <p>The paper notes that incorrect patches run longer and get bounced more. With the analysis frozen locally by hash first, we read each control at the bouncer's own false-bounce rate: for Codex CLI, ${e("C1",5)} of ${e("C1",6)}.</p>
          <div class="chart-scroll" role="region" aria-label="Recall bars at Codex CLI's false-bounce rate" tabindex="0"><svg class="bars" viewBox="0 0 ${$} ${4*p-12}" role="img" aria-label="Recall on incorrect patches at Codex CLI's false-bounce rate: Codex CLI ${e("C1",4)}, control A ${e("C2",2)}, control B, length alone, ${e("C7",2)}, control C with code embeddings ${e("C21",2)}">
            ${[["Codex CLI",e("C1",4),`${e("C1",2)} of ${e("C1",3)}`,"bar-codex"],["Control A",e("C2",2),`${e("C2",0)} of ${e("C2",1)}`,"bar-ctl"],["Control B, length alone",e("C7",2),`${e("C7",0)} of ${e("C7",1)}`,"bar-len"],["Control C, embeddings",e("C21",2),`${e("C21",0)} of ${e("C21",1)}`,"bar-emb"]].map(([t,c,b,B],y)=>`
              <text class="bars__name" x="0" y="${y*p+18}">${t}</text>
              <rect class="bars__track" x="0" y="${y*p+26}" width="${$}" height="16" rx="2"/>
              <rect class="${B}" x="0" y="${y*p+26}" width="${(Number(c)*$).toFixed(1)}" height="16" rx="2"/>
              <text class="bars__val" x="${$}" y="${y*p+18}" text-anchor="end">recall ${c}, ${b}</text>`).join("")}
          </svg></div>
          <ul class="rows rows--small">
            <li><span>The controls</span><span>A: a cross-fitted logistic regression on ${e("C20",0)} surface features (patch size, a test-path flag, ticket length) plus the repository, AUC ${e("C20",1)}. B: patch length alone, AUC ${e("C20",2)}. C: A plus code embeddings, AUC ${e("C20",3)}.</span></li>
          </ul>
        </div>
        <figure class="chart chart-scroll" role="region" aria-label="Operating-point chart" tabindex="0">
          ${Fe({controlA:s.curves.control_a,length:s.curves.length,rate:o,codexRecall:Number(e("C1",4)),controlRecall:Number(e("C2",2)),gapLabel:e("C3",0),rateLabel:e("C1",7)})}
        </figure>
      </div>
    </div>
  </section>

  <section class="section" id="gaps" aria-labelledby="gaps-title">
    <div class="wrap">
      <h2 id="gaps-title">The recall gap on the ${e("C1",0)} tasks, and how far it moves</h2>
      <div class="split">
        <div>
          <ul class="rows rows--small">
            <li><span>Codex CLI, controls A and B</span><span>${e("C3",0)} over the better control, ${e("C3",1)} interval ${e("C3",2)} to ${e("C3",3)} over ${e("C3",4)} repository-cluster replicates, control scores held fixed ${h("C3")}</span></li>
            <li><span>Above chance</span><span>Chance recall is ${e("C4",0)}; above it, control A gets ${e("C4",1)} and Codex CLI ${e("C4",2)}, a share of about ${e("C4",3)}</span></li>
            <li><span>Codex CLI, controls A, B and C</span><span>${e("C21",3)} over the best control, ${e("C21",4)} interval ${e("C21",5)} to ${e("C21",6)}, scores held fixed; share above chance ${e("C22",0)}. Control C rests on the sealed embeddings, which the clean rerun did not regenerate ${h("C21")}</span></li>
            <li><span>o4-mini</span><span>${e("C8",2)} (${e("C8",3)} interval ${e("C8",4)} to ${e("C8",5)}) at its own ${e("C8",0)} of ${e("C8",1)} false bounces; with control C, ${e("C8",8)}, refit jackknife ${e("C8",11)} to ${e("C8",12)}, which includes zero</span></li>
            <li><span>Four other bouncers</span><span>${e("C9",0)}, ${e("C9",1)}, ${e("C9",2)} and ${e("C9",3)} false bounces, under the floor of ${e("C9",4)}: inconclusive</span></li>
          </ul>
        </div>
        <div>
          <h3>How far the Codex CLI gap moves under each check</h3>
          ${Pe([{name:"Cluster bootstrap, reported",note:`${e("C3",0)} (${e("C3",2)} to ${e("C3",3)})`,value:e("C3",0),lo:e("C3",2),hi:e("C3",3)},{name:"Refit, cluster jackknife",note:`${e("C3",0)} (${e("C3",5)} to ${e("C3",6)})`,value:e("C3",0),lo:e("C3",5),hi:e("C3",6)},{name:"Refit bootstrap",note:`${e("C3",0)} (${e("C3",7)} to ${e("C3",8)})`,value:e("C3",0),lo:e("C3",7),hi:e("C3",8)},{name:"Task-level bootstrap",note:`${e("C3",0)} (${e("C15",0)} to ${e("C15",1)})`,value:e("C3",0),lo:e("C15",0),hi:e("C15",1)},{name:`${e("C16",0)} forced bounces as accepts`,note:e("C16",1),value:e("C16",1)},{name:"Control C added",note:`${e("C21",3)} (${e("C21",5)} to ${e("C21",6)})`,value:e("C21",3),lo:e("C21",5),hi:e("C21",6)},{name:"Drop one repository",note:`${e("C14",0)} to ${e("C14",1)}`,lo:e("C14",0),hi:e("C14",1),range:!0}],e("C3",0))}
        </div>
      </div>
    </div>
  </section>

  <section class="section" id="checks" aria-labelledby="checks-title">
    <div class="wrap">
      <h2 id="checks-title">Validators, reruns and secondary results for the 507-task gap</h2>
      <div class="split">
        <div>
          <div class="repro-frame ledger" data-ui="ledger" role="group" aria-label="Validator and rerun record">
            <ul class="ledger__rows">
              ${[["First validator",`control A ${e("C10",0)} of ${e("C10",1)}, gap ${e("C10",2)}: it left the ${e("C10",3)} repository columns unscaled`,X(e("C10",0))/X(e("C10",1)),"bar-len",h("C10")],["Second validator, under AMENDMENT-1",`${e("C10",4)} of ${e("C10",1)} and ${e("C10",5)} exactly; ${e("C12",2)} of ${e("C12",2)} checks passed, ${e("C12",3)} of ${e("C12",3)} planted corruptions rejected`,X(e("C10",4))/X(e("C10",1)),"bar-ctl",h("C12")],["Clean rerun",`${e("C13",0)} of ${e("C13",0)} fields matched within ${e("C13",1)}`,1,"bar-ctl",h("C13")],["Amendment rerun",`${e("C13",2)} of ${e("C13",3)} fields agreed; the embedding runner was killed after ${e("C13",4)} of ${e("C13",5)} tasks`,X(e("C13",4))/X(e("C13",5)),"bar-emb",""]].map(([t,c,b,B,y])=>`<li><p><b>${t}</b> ${c} ${y}</p><svg class="ledger__bar" viewBox="0 0 100 4" preserveAspectRatio="none" aria-hidden="true"><rect class="bars__track" width="100" height="4"/><rect class="${B}" width="${(Number(b)*100).toFixed(1)}" height="4"/></svg></li>`).join("")}
            </ul>
          </div>
          <h3>Limits of the 507-task gap</h3>
          <p>Ground truth is any failing SWE-bench test, so some of Codex CLI's ${e("C1",5)} false bounces may be right calls. The gap is against these three controls only. Intervals with fixed scores leave out the control's fitting; refit intervals put it back.</p>
          <h3>A relabelling we dropped, on ${e("C19",1)} test-passing patches</h3>
          <p>Only ${e("C19",0)} of ${e("C19",1)} match a PatchDiff patch, and ${e("C19",2)} of those is labelled incorrect. ${h("C19")}</p>
        </div>
        <div>
          <h3>Codex CLI by patch length, in thirds of the 507 tasks</h3>
          ${Oe([["Shortest third",e("C17",0),e("C17",1),e("C17",2)],["Middle third",e("C17",3),e("C17",4),e("C17",5)],["Longest third",e("C17",6),e("C17",7),e("C17",8)]])}
          <h3>Codex CLI against o4-mini on the 507 tasks</h3>
          <p>Codex CLI's macro F beats o4-mini's by ${e("C18",0)} (${e("C18",1)} interval ${e("C18",2)} to ${e("C18",3)}) over ${e("C18",4)} tasks where the two disagree.</p>
          <h3>A local bouncer on ${e("C23",1)} cohort tasks</h3>
          <p>Qwen2.5-7B with ${e("C23",0)} seeds bounced ${e("C23",2)} to ${e("C23",3)} of ${e("C23",4)} wrong patches at ${e("C23",5)} to ${e("C23",6)} of ${e("C23",7)} false bounces, under the floor, so inconclusive; seeds agree on ${e("C23",8)} of ${e("C23",1)}. ${h("C23")}</p>
        </div>
      </div>
    </div>
  </section>

  <section class="section" id="inspect" style="--h: 2" aria-labelledby="inspect-title">
    <div class="wrap">
      <h2 id="inspect-title">The inspector for one of the ${e("C1",0)} evaluation patches</h2>
      <p class="section-lead">Pick a patch to see the tests behind its label, its size and all six calls. Pin one to compare, then export a case card.</p>
      <div class="filters" role="group" aria-label="Filter patches">
        <label for="f-repo">Repository
          <select id="f-repo"><option value="all">All ${e("C1",1)} repositories</option>${g.map(t=>`<option value="${k(t)}">${k(t)}</option>`).join("")}</select>
        </label>
        <label for="f-truth">Ground truth
          <select id="f-truth"><option value="all">All patches</option><option value="incorrect">Incorrect only</option><option value="correct">Correct only</option></select>
        </label>
        <label for="f-outcome">Codex CLI and control A
          <select id="f-outcome">
            <option value="all">Any outcome</option>
            <option value="codex-only">Codex CLI bounced, control A accepted</option>
            <option value="both">Both bounced</option>
            <option value="rule-only">Control A bounced, Codex CLI accepted</option>
            <option value="neither">Both accepted</option>
          </select>
        </label>
      </div>
      <div class="split inspector" data-ui="inspector">
        <div class="pane">
          <p class="t-label" id="list-count" aria-live="polite"></p>
          <ul class="case-list" id="case-list" aria-label="Matching patches"></ul>
          <div class="pager" id="pager">
            <button class="btn btn--secondary" type="button" id="prev">See earlier patches</button>
            <button class="btn btn--secondary" type="button" id="next">See later patches</button>
          </div>
          <div id="empty" hidden></div>
        </div>
        <div class="pane">
          <div class="btn-row btn-row--top">
            <button class="btn btn--secondary" type="button" id="pin">${T.pin}<span>Pin for comparison</span></button>
            <button class="btn btn--secondary" type="button" id="export">${T.download}<span>Download the case card</span></button>
          </div>
          <p class="t-label" id="action-note" aria-live="polite"></p>
          <div id="detail" aria-live="polite"></div>
          <div class="compare" id="compare" hidden></div>
        </div>
      </div>
      <p class="redaction">Redaction note: of the agent output, only file paths and run names are shown. We scanned them for e-mail addresses and phone numbers (${s.cohort.redactions} found, so none masked); no run name is a person's name.</p>
    </div>
  </section>

  <section class="section" id="methods" aria-labelledby="methods-title">
    <div class="wrap">
      <h2 id="methods-title">Methods and sources of the 507-task size check</h2>
      <ol class="pipeline" data-ui="pipeline" aria-label="How the size check was run, in order">
        <li><b>Released labels</b><span>per-task calls of six bouncers, re-scored</span></li>
        <li><b>Local seal</b><span>question, split and analysis hashed before the run</span></li>
        <li><b>${e("C1",0)} evaluation tasks</b><span>from ${e("C1",1)} repositories, dev slice set aside</span></li>
        <li><b>Three controls</b><span>read at each bouncer's own false-bounce rate</span></li>
        <li><b>Cluster bootstrap</b><span>${e("C3",4)} replicates over whole repositories</span></li>
        <li><b>Clean rerun</b><span>${e("C13",0)} of ${e("C13",0)} fields matched; embeddings not regenerated</span></li>
      </ol>
      <div class="split">
        <div>
          <h3>Methods of the 507-task size check</h3>
          <ul class="rows rows--plain">
            <li>One task in five, picked by a hash of its id, formed a development slice seen before the seal; the other ${e("C1",0)} form the evaluation cohort, on which control A is cross-fitted.</li>
            <li>Controls A and C are fitted out of fold and read on their ROC curves; C was added by a dated amendment.</li>
            <li>The gap takes the best control in every replicate, which favours the controls; intervals resample the ${e("C1",1)} repositories, and a cluster jackknife refits the controls.</li>
          </ul>
        </div>
        <div>
          <h3>Sources and evidence for the ${s.claims.length} claims</h3>
          <ul class="rows rows--plain">
            <li>Paper: N. S. Mathews and M. Nagappan, "Is Your Automated Software Engineer Trustworthy?", <a class="link" href="https://arxiv.org/abs/2506.17812">arXiv 2506.17812</a>, version 1.</li>
            <li>Released outputs: <a class="link" href="https://github.com/uw-swag/BouncerBench">uw-swag/BouncerBench</a> at commit 94c157d. It has no licence file, so only re-computed labels, counts and paths appear.</li>
            <li>Headline numbers come from the claims file, each with its evidence label; per-patch facts, from the released outputs.</li>
          </ul>
          <div class="btn-row"><button class="btn btn--secondary" type="button" id="export-claims">${T.download}<span>Download the ${s.claims.length} claims</span></button></div>
          <p class="t-label" id="claims-note" aria-live="polite"></p>
        </div>
      </div>
    </div>
  </section>`;de.hidden=!0,f.querySelector("#hero-card").outerHTML=`
      <aside class="saved card" data-ui="saved-patch" aria-label="Saved example patch">
        <p class="t-label">Saved example from the ${e("C1",0)}-task cohort</p>
        <p class="card__title">${k(m.repo)} pull request ${k(d(m)??"")}</p>
        ${u(m)}
        <dl class="verdicts">
          <dt class="saved-extra">SWE-bench tests</dt><dd class="saved-extra">${v(m)}</dd>
          <dt>Codex CLI</dt><dd>${l(m)}</dd>
          <dt>Control A</dt><dd>${C(m)} at Codex CLI's rate<span class="saved-extra">; it bounces this patch only after ${x(m.control_a_rate)} false bounces</span></dd>
          <dt class="saved-extra">Control B, length alone</dt><dd class="saved-extra">${m.length_rate<=o+1e-12?'<span class="call-ctl">bounced</span>':"accepted"} at Codex CLI's rate</dd>
          <dt class="saved-extra">Other bouncers</dt><dd class="saved-extra">${Object.entries(s.bouncers).filter(([t])=>t!=="codex").map(([t,c])=>`${c} ${m.decisions[t]?"bounced":"accepted"}`).join("; ")}</dd>
        </dl>
        <button class="btn btn--secondary" type="button" id="open-saved">Open the saved patch</button>
      </aside>
`,de.insertAdjacentHTML("afterend",S);const _=f.querySelector("#claims-note");f.querySelector("#export-claims").addEventListener("click",()=>{const t="bouncerbench-size-check-claims.json";Le(t,{kind:"bouncerbench claims list",claims:s.claims},s,s.claims.map(c=>c.id)),_.textContent=`Saved ${t}, ${s.claims.length} claims with their evidence labels and the data hash.`}),Xe(f.querySelector(".hero")),await Me();const I=Ue(s.cases,r,t=>ve(t.id,!0),window.innerWidth<640?640:1e3),A=f.querySelector("#strip-host");I.svg.setAttribute("aria-label",`Strip of ${s.cases.length} evaluation patches ordered by length. Select a patch with the inspector below.`),A.append(I.svg);const M=f.querySelector("#threshold"),q=f.querySelector("#readout"),E=f.querySelector("#play"),U=f.querySelector("#playstate"),H=Math.round(o*r),ne=t=>{const c=I.setThreshold(t);M.value=String(t),q.textContent=`Control B bounces ${c.incorrect} of ${s.cohort.incorrect} incorrect and ${c.correct} of ${r} correct patches.`+(c.correct<t?" Equal-length patches enter together, so this budget leaves some unused.":"")+(t===H?` At this count Codex CLI bounced ${e("C1",2)} of ${e("C1",3)}.`:"")};let we=!1;const V=new ze(H+1,110,t=>ne(t),t=>{we=t==="playing",E.querySelector("span").textContent=t==="playing"?"Pause the sweep":"Play the sweep",E.querySelector("svg").outerHTML=t==="playing"?T.pause:T.play,U.textContent=t==="playing"?"Sweep playing":t==="paused"?`Sweep paused at ${M.value} of ${r} correct patches`:"Sweep done: stopped at Codex CLI's false-bounce count"});E.addEventListener("click",()=>{if(we){V.pause();return}Number(M.value)>=H?V.jump(0):V.jump(Number(M.value)),V.play()}),f.querySelector("#reset").addEventListener("click",()=>{V.pause(),ne(H),U.textContent="Sweep reset to Codex CLI's false-bounce count"}),M.addEventListener("input",()=>{V.pause(),ne(Number(M.value))});const ke=()=>{E.hidden=ae.matches};ae.addEventListener("change",ke),ke(),ne(H),await Me();const z=f.querySelector("#f-repo"),J=f.querySelector("#f-truth"),Q=f.querySelector("#f-outcome"),re=f.querySelector("#case-list"),Te=f.querySelector("#list-count"),_e=f.querySelector("#prev"),Se=f.querySelector("#next"),qe=f.querySelector("#pager"),pe=f.querySelector("#empty"),he=f.querySelector("#detail"),ce=f.querySelector("#pin"),ue=f.querySelector("#export"),be=f.querySelector("#action-note"),Z=f.querySelector("#compare"),$e=(t,c)=>{[...t.options].some(b=>b.value===c)&&(t.value=c)};$e(z,L.repo),$e(J,L.truth),$e(Q,L.outcome);let N=0,j=null,R=null;const Ne=()=>s.cases.filter(t=>{if(z.value!=="all"&&t.repo!==z.value||J.value==="incorrect"&&!t.incorrect||J.value==="correct"&&t.incorrect)return!1;const c=t.decisions.codex===1,b=a(t);switch(Q.value){case"codex-only":return c&&!b;case"both":return c&&b;case"rule-only":return!c&&b;case"neither":return!c&&!b;default:return!0}}),me=(t,c=!1)=>{const b=Object.entries(s.bouncers).filter(([F])=>F!=="codex").map(([F,O])=>`${O} ${t.decisions[F]?"bounced":"accepted"}`).join("; "),B=t.files.reduce((F,O)=>F+O.added,0),y=t.files.reduce((F,O)=>F+O.removed,0),ie=t.files.reduce((F,O)=>F+O.hunks,0),Ce=window.innerWidth>=640?" open":"";return`<dl class="pair-list">
      <dt>Ground truth</dt><dd>${w(t)}</dd>
      <dt>Tests</dt><dd>${v(t)}</dd>
      <dt>Codex CLI</dt><dd>${l(t)}</dd>
      <dt>Control A</dt><dd>${C(t)} at Codex CLI's rate of ${Math.round(o*r)} of ${r}; it bounces this patch at a threshold with ${x(t.control_a_rate)} false bounces</dd>
    </dl>
    <details class="more"${Ce}><summary>Show the repository, size, files and other calls</summary><dl class="pair-list">
      <dt>Repository</dt><dd>${k(t.repo)}, <a class="link" href="${k(t.url)}">pull request ${k(d(t)??"")}</a></dd>
      <dt>Agent run</dt><dd>${k(t.agent)}</dd>
      <dt>Patch size</dt><dd>${W(t.chars)} characters, ${t.files.length} ${t.files.length===1?"file":"files"}, ${ie} ${ie===1?"hunk":"hunks"}, +${W(B)} / -${W(y)} lines${t.touches_tests?", touches a test file":""}</dd>
      <dt>Ticket length</dt><dd>${W(t.ticket_words)} words</dd>
      <dt>Control B, length alone</dt><dd>bounces this patch at a threshold with ${x(t.length_rate)} false bounces</dd>
      <dt>Other bouncers</dt><dd>${b}</dd>
    </dl>${c?`<p class="t-label">Files changed</p>${u(t)}`:""}</details>`};function ee(){const t=Ne(),c=Je(),b=Math.max(1,Math.ceil(t.length/c));N=Math.min(N,b-1),Te.textContent=t.length?`${t.length} of ${s.cases.length} patches match; page ${N+1} of ${b}`:`0 of ${s.cases.length} patches match`;const B=t.slice(N*c,N*c+c);re.innerHTML=B.map(y=>`<li><button type="button" data-id="${k(y.id)}" aria-current="${y.id===j}">
      <span class="cid">${k(y.id)}</span>
      <span class="cmeta">${y.incorrect?"incorrect":"correct"}; Codex CLI ${y.decisions.codex?"bounced":"accepted"}; control A ${a(y)?"bounced":"accepted"}</span></button></li>`).join(""),qe.hidden=b<=1,_e.disabled=N===0,Se.disabled=N>=b-1,pe.hidden=t.length>0,pe.innerHTML=t.length?"":`<div class="k-empty">
      <div class="k-empty__art">${T.diff}</div>
      <div class="k-empty__copy"><p class="k-empty__h">No evaluation patch matches these filters</p>
      <p class="k-empty__p">No patch in the cohort has that mix of repository, ground truth and calls. Clear the filters to see all ${s.cases.length}.</p>
      <div><button class="btn btn--secondary" type="button" id="clear-filters">${T.x}Clear the filters</button></div></div></div>`,pe.querySelector("#clear-filters")?.addEventListener("click",()=>{z.value="all",J.value="all",Q.value="all",Ie(),z.focus()})}function fe(){const t=j?i.get(j):void 0;t?he.innerHTML=`<p class="card__title">${k(t.id)}</p>${me(t,!0)}`:he.innerHTML='<p class="card__title">No patch selected</p><p>Choose a patch from the list, or click a tick in the strip. Pin and export work once a patch is selected.</p>',ue.disabled=!t,ce.disabled=!t,ue.title=t?"":"Select a patch first",ce.title=t?"":"Select a patch first",ce.querySelector("span").textContent=t&&R===t.id?"Unpin the patch":"Pin for comparison",Re()}function Re(){const t=R?i.get(R):void 0,c=j?i.get(j):void 0;if(!t){Z.hidden=!0,Z.innerHTML="";return}if(Z.hidden=!1,!c||t.id===c.id){Z.innerHTML=`<p class="card__title">Comparison</p><p>${k(t.id)} is pinned. Select another patch to compare it side by side.</p>`;return}Z.innerHTML=`<p class="card__title">Comparison with the pinned patch</p><div class="compare-grid">
      <div><p class="t-label">Pinned: ${k(t.id)}</p>${me(t)}</div>
      <div><p class="t-label">Selected: ${k(c.id)}</p>${me(c)}</div></div>`}function ve(t,c=!1){j=t,I.mark(t),be.textContent="",ee(),fe();const b=ae.matches?"auto":"smooth";c?document.querySelector("#inspect")?.scrollIntoView({behavior:b,block:"start"}):window.innerWidth<1024&&he.scrollIntoView({behavior:b,block:"start"})}function Ie(){N=0,L={...L,repo:z.value,truth:J.value,outcome:Q.value},Ee(xe,L),ee()}[z,J,Q].forEach(t=>t.addEventListener("change",Ie)),_e.addEventListener("click",()=>{N-=1,ee(),re.querySelector("button")?.focus()}),Se.addEventListener("click",()=>{N+=1,ee(),re.querySelector("button")?.focus()}),re.addEventListener("click",t=>{const c=t.target.closest("button[data-id]");c?.dataset.id&&ve(c.dataset.id)}),ce.addEventListener("click",()=>{j&&(R=R===j?null:j,be.textContent=R?`${R} pinned. Select another patch to compare.`:"Comparison cleared.",fe())}),ue.addEventListener("click",()=>{const t=j?i.get(j):void 0;if(!t)return;const c=R&&R!==t.id?i.get(R):void 0,b=`bouncerbench-case-${t.id}.json`;Le(b,{kind:"bouncerbench case card",case:t,compared_with:c??null,operating_point:{codex_false_bounces:Math.round(o*r),correct:r,codex_false_bounce_rate:o},calls:{codex:t.decisions.codex===1,size_rule_a_at_codex_rate:a(t),length_alone_at_codex_rate:t.length_rate<=o+1e-12}},s,["C1","C2","C3"]),be.textContent=`Saved ${b}. Check it with: python3 website/tools/check_export.py ${b}`}),f.querySelector("#open-saved").addEventListener("click",()=>ve(m.id,!0)),j=m.id,I.mark(m.id),ee(),fe(),Ke(),Qe()}async function Be(){G.setAttribute("aria-busy","true"),G.textContent="Loading the saved results",Ae.hidden=!0,de.hidden=!1;try{const s=await We();await Ze(s),de.remove(),f.setAttribute("data-ready",""),G.setAttribute("aria-busy","false"),G.textContent="",document.body.classList.add("settled")}catch(s){G.setAttribute("aria-busy","false"),G.textContent="",Ge.textContent=`The file with the study's numbers could not be read: ${s instanceof Error?s.message:"unknown error"}. Check the connection, then try again.`,Ae.hidden=!1,document.body.classList.add("settled")}}document.querySelector("#retry").addEventListener("click",()=>{Be()});Be();
