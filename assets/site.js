(()=>{
const OFFERS=[{"start": "2026-11-23T00:00:00Z", "end": "2026-12-02T05:00:00Z", "scope": "no-aero", "pct": 25, "en": "Cyber Week: 25% off every map except the Ærø prints, until 1 December.", "de": "Cyber Week: 25 % Rabatt auf alle Karten außer den Ærø-Drucken, bis 1. Dezember."}, {"start": "2026-12-02T05:00:00Z", "end": "2026-12-09T22:59:00Z", "scope": "all", "pct": 20, "en": "Christmas sale: 20% off the whole shop until 9 December. Order by 9 December for delivery before Christmas.", "de": "Weihnachtsaktion: 20 % auf den ganzen Shop bis 9. Dezember. Bis 9. Dezember bestellen, damit es vor Weihnachten ankommt."}, {"start": "2026-12-31T23:00:00Z", "end": "2027-01-10T22:59:00Z", "scope": "all", "pct": 20, "en": "New Year sale: 20% off the whole shop until 10 January.", "de": "Neujahrsaktion: 20 % auf den ganzen Shop bis 10. Januar."}];
const lang=document.documentElement.lang==='de'?'de':'en';
const now=Date.now();
const offer=OFFERS.find(o=>now>=Date.parse(o.start)&&now<Date.parse(o.end));
if(offer){
  const bar=document.querySelector('.offer');
  if(bar){bar.querySelector('a').textContent=offer[lang];bar.hidden=false}
  document.querySelectorAll('.card').forEach(c=>{if(offer.scope==='all'||c.dataset.scope!=='aero'){c.querySelector('.sale').textContent='−'+offer.pct+'% '+(lang==='de'?'im Angebot':'on sale')}});
  const n=document.querySelector('.sale-note');
  if(n&&(offer.scope==='all'||n.dataset.scope!=='aero')){n.textContent=offer[lang];n.classList.add('on')}
}
/* region: which edition ships close to the visitor */
let region=null;
try{region=localStorage.getItem('gf-region')}catch(e){}
if(!region){const tz=(Intl.DateTimeFormat().resolvedOptions().timeZone||'');region=tz.startsWith('America/')?'us':tz.startsWith('Europe/')?'eu':null}
function apply(r){
  region=r;document.documentElement.dataset.region=r||'';
  document.querySelectorAll('.region button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.r===r)));
  const buy=document.querySelector('.buy');
  if(buy){
    const rows=[...buy.children];
    rows.forEach(li=>li.classList.toggle('is-mine',li.dataset.ed===r));
    rows.forEach(li=>li.classList.toggle('is-away',!!r&&(li.dataset.ed==='eu'||li.dataset.ed==='us')&&li.dataset.ed!==r&&rows.some(x=>x.dataset.ed===r)));
    rows.forEach(li=>li.classList.toggle('is-only',!!r&&(li.dataset.ed==='eu'||li.dataset.ed==='us')&&li.dataset.ed!==r&&!rows.some(x=>x.dataset.ed===r)));
    const mine=rows.find(li=>li.dataset.ed===r); if(mine)buy.prepend(mine);
  }
}
document.querySelectorAll('.region button').forEach(b=>b.addEventListener('click',()=>{try{localStorage.setItem('gf-region',b.dataset.r)}catch(e){};apply(b.dataset.r)}));
apply(region);
/* wish form: opens the visitor's mail app; the address is assembled here, not written in the page */
const f=document.getElementById('wish');
if(f){
  const sync=()=>{const w=f.kind.value==='wish';f.querySelectorAll('[data-for=wish]').forEach(e=>e.hidden=!w)};
  f.querySelectorAll('input[name=kind]').forEach(r=>r.addEventListener('change',sync));sync();
  if(region){const r=f.querySelector('input[name=ship][value='+region+']');if(r)r.checked=true}
  f.addEventListener('submit',e=>{e.preventDefault();
    const val=n=>{const el=f.querySelector('input[name='+n+']:checked');return el?el.parentNode.textContent.trim():''};
    const w=f.kind.value==='wish', place=f.place.value.trim();
    const lines=[w?(place?f.querySelector('[name=place]').closest('label').firstChild.textContent.trim()+': '+place:''):'',w&&val('style')?val('style'):'',val('ship'),'',f.msg.value.trim(),'',f.name.value.trim()].filter((x,i,a)=>x!==''||(i>0&&a[i-1]!==''));
    const subj=(w?f.dataset.subj:f.dataset.subjq)+(w&&place?': '+place:'');
    const to=['info','gaiasfootprint.com'].join(String.fromCharCode(64));
    f.querySelector('.done pre').textContent=subj+'\n\n'+lines.join('\n');f.querySelector('.done').hidden=false;
    location.href='mailto:'+to+'?subject='+encodeURIComponent(subj)+'&body='+encodeURIComponent(lines.join('\n'));
  });
}
/* locator map tooltips */
const box=document.querySelector('.index');
if(box){const tip=box.querySelector('.tip');
 const show=a=>{const r=a.querySelector('circle').getBoundingClientRect(),o=box.getBoundingClientRect();tip.innerHTML=a.dataset.t+'<small>'+a.dataset.c+'</small>';tip.style.left=(r.left+r.width/2-o.left)+'px';tip.style.top=(r.top-o.top)+'px';tip.classList.add('show');a.classList.add('on')};
 const hide=a=>{tip.classList.remove('show');a.classList.remove('on')};
 box.querySelectorAll('.pt').forEach(a=>{a.addEventListener('mouseenter',()=>show(a));a.addEventListener('mouseleave',()=>hide(a));a.addEventListener('focus',()=>show(a));a.addEventListener('blur',()=>hide(a))});}
})();
