const $=s=>document.querySelector(s),esc=t=>String(t??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
let prevUrl=null,last=null;
$('#photo').onchange=e=>{const f=e.target.files[0];if(prevUrl)URL.revokeObjectURL(prevUrl);if(f){prevUrl=URL.createObjectURL(f);$('#prev').src=prevUrl;$('#prev').hidden=false}};
const li=(a)=>(a||[]).map(x=>`<li>${esc(x)}</li>`).join('');
const bar=v=>v==null?'':`<span class="bar" style="width:${v*.6}px"></span>${v}`;
function apply(a){if(!a)return'';return`<dl class="ap"><dt>Where</dt><dd>${esc(a.where)}</dd><dt>How much</dt><dd>${esc(a.amount)}</dd><dt>How</dt><dd>${esc(a.how)}</dd><dt>Wait</dt><dd>${esc(a.wait)}</dd><dt>Avoid</dt><dd>${esc(a.avoid)}</dd></dl>${a.focus?`<span class="focus">${esc(a.focus)}</span>`:''}${a.patch_test?`<p class="hint">${esc(a.patch_test)}</p>`:''}`}
function prod(p){return p?`<a href="${esc(p.url)}" target="_blank" rel="noopener">${esc(p.brand)} ${esc(p.name)}</a> <span class="pill">${esc(p.price)}${p.verified?'':', unverified'}</span>${p.fragrance_free===null||p.fragrance_free===undefined?'':''}`:''}
function step(s){const o=Object.values(s.options||{}).filter(x=>!s.product||x.id!==s.product.id);
return`<div class="step"><h3>${esc(s.step)} <span class="pill">${esc(s.when)}</span></h3>${s.product?`<p>${prod(s.product)}</p>`:`<p class="hint">${esc(s.note||'No product found.')}</p>`}
<small>${esc(s.why)}</small>${apply(s.apply)}${s.note&&s.product?`<small>${esc(s.note)}</small>`:''}
${o.length?`<details><summary>Other options</summary>${o.map(x=>`<p>${esc(x.tier)}: ${prod(x)}</p>`).join('')}</details>`:''}</div>`}
function render(d){const a=d.analysis,p=d.plan,pr=p.profile;let h='';
if(p.see_doctor)h+=`<p class="warn">You reported painful, severe or persistent skin problems. Please see a dermatologist or doctor. This tool cannot assess them.</p>`;
h+=`<div class="box"><h2>Skin overview</h2><p>Estimated skin type: <b>${esc(pr.type)}</b> (confidence: ${esc(pr.type_confidence)}).</p><ul>${li(pr.evidence)}</ul>
<h3>Recommendation priorities</h3><ol>${li(pr.priorities)}</ol><h3>Limitations</h3><ul>${li(pr.limitations)}</ul></div>`;
if(a){h+=`<div class="box"><h2>Facial analysis</h2><p class="hint">${esc(a.method)}. Analysis confidence ${a.confidence}. Photo findings are rough indicators, not a diagnosis.</p>${a.quality_notes.length?`<p class="warn">${a.quality_notes.map(esc).join('<br>')}</p>`:''}
<div class="tabs"><button type="button" aria-pressed="true" data-i="ov">Zones and spots</button><button type="button" aria-pressed="false" data-i="hm">Heatmap</button></div>
<img id="ov" src="${a.overlay}" alt="Photo with analysed zones outlined" data-ov="${a.overlay}" data-hm="${a.heatmap}">`;
const ks=[...new Set(Object.values(a.zones).flatMap(Object.keys))];
h+=`<table><tr><th>Zone</th>${ks.map(k=>`<th>${esc(k.replace('_',' '))}</th>`).join('')}</tr>${Object.entries(a.zones).map(([z,v])=>`<tr><td>${esc(z)}</td>${ks.map(k=>`<td>${bar(v[k])}</td>`).join('')}</tr>`).join('')}</table>`;
if(a.acne_model)h+=`<p class="hint">${a.acne_model.error?esc(a.acne_model.error):`Acne severity estimate (research baseline): ${esc(a.acne_model.level)}, confidence ${a.acne_model.confidence}`}</p>`;h+='</div>'}
const cs=Object.entries(pr.concerns);
if(cs.length)h+=`<div class="box"><h2>Concern report</h2><table><tr><th>Concern</th><th>Observation</th><th>Priority</th></tr>${cs.sort((x,y)=>y[1].score-x[1].score).map(([k,v])=>`<tr><td>${esc(k.replace('_',' '))}</td><td>${esc(v.observation)}</td><td>${esc(v.priority)}</td></tr>`).join('')}</table></div>`;
h+=`<div class="box"><h2>Ingredients to look for</h2>${p.ingredients.map(i=>`<div class="step"><h3>${esc(i.name)}${i.active?' <span class="pill">active</span>':''}</h3><small>${esc(i.benefit)}</small><small>Why: ${esc((i.why||[]).join(', ')||'general support')}. Typical strength: ${esc(i.conc)}. Frequency: ${esc(i.frequency)}. Evidence: ${esc(i.evidence)}.</small><small>${esc(i.caution)}</small></div>`).join('')}</div>`;
if(p.issues.length)h+=`<div class="box"><h2>Compatibility checks</h2>${p.issues.map(i=>`<div class="step lvl-${esc(i.level)}"><h3>${esc(i.level==='avoid'?'Avoid':'Be careful')}: ${esc(i.items.join(' + '))}</h3><small>${esc(i.msg)}</small></div>`).join('')}</div>`;
h+=`<div class="box"><h2>Weekly evening schedule</h2><table><tr>${Object.keys(p.weekly).map(d=>`<th>${d}</th>`).join('')}</tr><tr>${Object.values(p.weekly).map(v=>`<td>${v.length?esc(v.join(', ')):'Rest night'}</td>`).join('')}</tr></table><p class="hint">Rest nights: cleanse and moisturize only.</p></div>`;
h+=`<div class="two"><div class="box"><h2>Morning</h2><p class="hint">${esc(p.layering.am)}</p>${p.routine.am.map(step).join('')}</div><div class="box"><h2>Evening</h2><p class="hint">${esc(p.layering.pm)}</p>${p.routine.pm.map(step).join('')}</div></div>`;
h+=`<div class="box"><h2>Budget</h2><p>Estimated monthly cost: <b>${esc(p.budget.currency)} ${p.budget.monthly_est}</b>. ${esc(p.budget.msg)}</p><p class="hint">${esc(p.budget.assumption)}</p></div>`;
if(p.climate)h+=`<div class="box"><h2>Local weather tips${p.climate.city?`: ${esc(p.climate.city)}`:''}</h2><ul>${li(p.climate.notes)}</ul></div>`;
h+=`<div class="box"><h2>Good to know</h2><ul>${li(p.notes)}</ul><p class="hint">Exchange rates: ${p.rates_live?'live':'offline estimate'}.</p></div>`;
if(a)h+=`<div class="box"><h2>Track progress</h2><label class="check"><input type="checkbox" id="sc"> Save my scores (no photos are stored)</label><button type="button" id="sv">Save this analysis</button> <button type="button" id="dl" class="tabs" style="background:var(--beige);color:var(--forest)">Delete my history</button><div id="hist"></div></div>`;
$('#out').innerHTML=h;$('#out').hidden=false;$('#out').scrollIntoView();
document.querySelectorAll('.tabs [data-i]').forEach(b=>b.onclick=()=>{const im=$('#ov');im.src=b.dataset.i==='ov'?im.dataset.ov:im.dataset.hm;document.querySelectorAll('.tabs [data-i]').forEach(x=>x.setAttribute('aria-pressed',x===b))});
if($('#sv')){$('#sv').onclick=save;$('#dl').onclick=async()=>{await fetch('/api/history',{method:'DELETE'});$('#hist').textContent='History deleted.'};loadHist()}}
async function save(){const r=await fetch('/api/save',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({consent:$('#sc').checked,overall:last.analysis.overall,brightness:last.analysis.brightness,quality:last.analysis.quality_notes,routine:last.plan.weekly})});const d=await r.json();if(!r.ok)$('#hist').textContent=d.error;else showHist(d.history)}
async function loadHist(){try{showHist(await (await fetch('/api/history')).json())}catch(e){}}
function showHist(h){if(!h.length){$('#hist').textContent='';return}const ks=Object.keys(h[h.length-1].overall);
let t=`<table><tr><th>Date</th>${ks.map(k=>`<th>${esc(k.replace('_',' '))}</th>`).join('')}<th>Comparable?</th></tr>`+h.map(r=>`<tr><td>${esc(r.date)}</td>${ks.map(k=>`<td>${r.overall[k]}${r.delta?` (${r.delta[k]>0?'+':''}${r.delta[k]})`:''}</td>`).join('')}<td>${r.delta?(r.comparable?'Yes':'Lighting differs'):''}</td></tr>`).join('')+'</table>';
$('#hist').innerHTML=t+'<p class="hint">Changes between photos can come from lighting and camera angle. They do not prove a product works.</p>'}
$('#f').onsubmit=async e=>{e.preventDefault();const b=$('#go'),m=$('#msg');b.disabled=true;m.textContent='Analysing. This takes a few seconds.';
 try{const r=await fetch('/api/analyze',{method:'POST',body:new FormData(e.target)});const d=await r.json();if(!r.ok){m.textContent=d.error||'Something went wrong. Try another photo.';return}
  m.textContent='';last=d;render(d)}catch(err){m.textContent='Could not reach the local server. Is app.py running?'}finally{b.disabled=false}};
$('#lf').onsubmit=async e=>{e.preventDefault();const d=await(await fetch('/api/label',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:$('#lt').value})})).json();
 $('#lo').innerHTML=(d.ingredients.length?d.ingredients.map(i=>`<div class="step"><h3>${esc(i.name)}</h3><small>${esc(i.benefit)} ${esc(i.caution)}</small></div>`).join(''):'<p class="hint">No known ingredients recognised.</p>')+d.issues.map(i=>`<div class="step lvl-${esc(i.level)}"><h3>${esc(i.items.join(' + '))}</h3><small>${esc(i.msg)}</small></div>`).join('')+`<p class="hint">${esc(d.unrecognised_note)}</p>`};
