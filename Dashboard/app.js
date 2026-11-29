'use strict';
const $ = (s, root = document) => root.querySelector(s);
const $$ = (s, root = document) => [...root.querySelectorAll(s)];
const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt = (n, decimals = 0) => Number(n).toLocaleString('en-US', {maximumFractionDigits:decimals, minimumFractionDigits:decimals});
const ICONS = {
 radar:'<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="4"/><path d="M12 12 18 6M12 2v3M2 12h3M12 19v3M19 12h3"/>',
 graph:'<circle cx="5" cy="6" r="2"/><circle cx="18" cy="5" r="2"/><circle cx="12" cy="18" r="2"/><path d="m7 6 9-1M6 8l5 8M17 7l-4 9"/>',
 spark:'<path d="m12 3 2.5 6.5L21 12l-6.5 2.5L12 21l-2.5-6.5L3 12l6.5-2.5L12 3ZM20 2v4M18 4h4"/>',
 chart:'<path d="M4 4v16h17M8 15V9m5 6V5m5 10v-6"/>',
 check:'<path d="m5 12 4 4L19 6"/><path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/>',
 plane:'<path d="m3 15 7-3V4l2-2 2 2v8l7 3v2l-7-1v4l2 1v1l-4-1-4 1v-1l2-1v-4l-7 1v-2Z"/>',
 shield:'<path d="m12 3 8 3v6c0 5-8 9-8 9s-8-4-8-9V6l8-3Z"/><path d="m8 12 3 3 5-6"/>',
 refresh:'<path d="M20 8a8 8 0 0 0-14-3L3 8m0-5v5h5M4 16a8 8 0 0 0 14 3l3-3m0 5v-5h-5"/>',
 help:'<circle cx="12" cy="12" r="9"/><path d="M9.5 8a2.7 2.7 0 0 1 5 1.5c0 2-2.5 2-2.5 4M12 17h.01"/>',
 swap:'<path d="M3 7h17m-4-4 4 4-4 4M21 17H4m4-4-4 4 4 4"/>',
 route:'<circle cx="5" cy="5" r="2"/><circle cx="19" cy="19" r="2"/><path d="M7 5h8a4 4 0 0 1 0 8H9a4 4 0 0 0 0 8h8"/>',
 expand:'<path d="M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5"/>',
 download:'<path d="M12 3v12m-4-4 4 4 4-4M4 15v5h16v-5"/>',
 document:'<path d="M14 2H5v20h14V7l-5-5Zm0 0v5h5M8 12h8M8 16h8"/>',
 clock:'<circle cx="12" cy="12" r="9"/><path d="M12 6v6l4 2"/>',
 globe:'<circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/><path d="M3 12h18M5 6h14M5 18h14"/>'
};
function icon(name, cls = '') {return `<svg class="${cls}" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS[name] || ICONS.graph}</svg>`;}
function icons(root = document) {$$('[data-icon]', root).forEach(el => {el.innerHTML = icon(el.dataset.icon); el.removeAttribute('data-icon');});}
let S, E, routeResult, world, network = false, viewBox = [0, 0, 1000, 480], activeView = 'operations';
const airportByCode = () => Object.fromEntries(S.airports.map(a => [a.code,a]));
let toastTimer;
function toast(message) {$('#toast').textContent = message; $('#toast').classList.remove('hidden'); clearTimeout(toastTimer); toastTimer = setTimeout(() => $('#toast').classList.add('hidden'), 4500);}
async function api(path, body) {
  const options = body === undefined ? {} : {method:'POST',headers:{'Content-Type':'application/json','X-SkyGraph-Token':S?.csrf_token || ''},body:JSON.stringify(body)};
  const response = await fetch(path, options);
  let data;
  try {data = await response.json();} catch {throw new Error('The local server returned an unreadable response.');}
  if (!response.ok) throw new Error(data.error || `Request failed (${response.status})`);
  return data;
}
async function busy(button, work) {
  const old = button.innerHTML;
  button.disabled = true; button.innerHTML = '<span class="busy-spinner"></span>Calculating…';
  try {return await work();} catch(error) {toast(error.message); return null;} finally {button.disabled = false; button.innerHTML = old;}
}
function showView(name, updateHash = true) {
  if (!$(`#view-${name}`)) name = 'operations';
  activeView = name;
  $$('.view').forEach(v => v.classList.toggle('hidden', v.id !== `view-${name}`));
  $$('.nav-item').forEach(b => b.classList.toggle('active', b.dataset.view === name));
  const titles = {operations:'Operations',knowledge:'Knowledge explorer',hybrid:'Hybrid reasoning',evaluation:'Evaluation studio',completion:'Completion center'};
  $('#breadcrumb-title').textContent = titles[name];
  document.title = `${titles[name]} | SkyGraph`;
  if (updateHash) history.replaceState(null, '', `#${name}`);
  if (name === 'evaluation' && S) loadEvaluation();
  if (name === 'completion' && S) loadReadiness();
  window.scrollTo({top:0,behavior:'instant'});
}
function metric(label, value, note, name) {
 return `<div class="metric"><div class="metric-top"><span>${esc(label)}</span>${icon(name)}</div><span class="metric-value">${esc(value)}</span><span class="metric-foot">${esc(note)}</span></div>`;
}
function fillSelect(selector, items, selected) {$(selector).innerHTML = items.map(x => `<option value="${esc(x.id)}"${x.id === selected ? ' selected' : ''}>${esc(x.label)}</option>`).join('');}
function aircraftFacts() {const ac = S.aircraft.find(a => a.id === $('#aircraft').value); $('#aircraft-facts').innerHTML = `<span>${fmt(ac.range)} km range</span><span>${fmt(ac.runway)} m runway</span>`;}
function initializeControls() {
 const airports = S.airports.map(a => ({id:a.code,label:`${a.code} · ${a.name.replace(' International Airport','').replace(' Airport','')}`}));
 const aircraft = S.aircraft.map(a => ({id:a.id,label:a.name}));
 fillSelect('#origin', airports,'KHI');fillSelect('#destination',airports,'DXB');fillSelect('#aircraft',aircraft,'B737-800');
 fillSelect('#link-origin',airports,'ISB');fillSelect('#link-aircraft',aircraft,'ATR72-600');
 fillSelect('#cq-select',S.cqs.map(c => ({id:c.id,label:`${c.id} · ${c.question}`})),'CQ7');
 fillSelect('#query-select',S.queries.map(c => ({id:c.id,label:`${c.id.toUpperCase()} · ${c.name}`})),'q09');
 $('#avoid-options').innerHTML = S.areas.map(a => `<label class="checkbox"><input type="checkbox" value="${esc(a.uri)}">${esc(a.name.replace(' (fictional)','').replace(' (fictional naval exercise area)',''))}</label>`).join('');
 $('#cq-live').disabled = !S.llm_configured;
 $('#llm-note').textContent = S.llm_configured ? `${S.llm_configuration?.provider || 'Model'} · ${S.llm_configuration?.model || ''} configured on the server. The browser never receives your API key.` : 'Offline KG mode is ready. Configure Gemini or Groq in the server terminal for a real model answer.';
 $('#links-button').disabled = !S.model_available;
 if (!S.model_available) $('#links-results').innerHTML = `<div class="banner error">${esc(S.model_error || 'Train embeddings to use this view.')}</div>`;
 aircraftFacts();
}
function renderMetrics() {
 const blocked = S.segments.filter(s => s.blocked).length;
 $('#metrics').innerHTML = metric('Airports in the network', S.airports.length,`${S.airports.filter(a => a.hub).length} inferred hubs`,'globe') + metric('Connected route segments', S.segments.length,'Undirected network','route') + metric('Blocked by active constraints',blocked,'Weather & airspace','shield') + metric('Verified test cases',E?.verification?.tests_count ?? '—',E?.verification?.passed ? 'All checks passed' : 'See evaluation','check');
 $('#triple-summary').textContent = `${fmt(S.explicit_triples)} explicit schema + instance triples · ${fmt(S.inferred_triples)} inferred facts · full rule provenance`;
}
const project = (lon, lat) => [(lon + 15) / 140 * 1000, (65 - lat) / 72 * 480];
function pathRing(points) {return points.map((p,i) => `${i ? 'L' : 'M'}${project(p[0],p[1]).map(v => v.toFixed(2)).join(',')}`).join(' ')+' Z';}
function drawLand() {
 if (!world) return;
 $('#map-land').innerHTML = world.features.map(f => {
  const polys = f.geometry.type === 'MultiPolygon' ? f.geometry.coordinates : [f.geometry.coordinates];
  return `<path d="${polys.map(p => p.map(pathRing).join(' ')).join(' ')}" fill="#25324c" stroke="#3a4863" stroke-width=".55" fill-rule="evenodd"/>`;
 }).join('');
}
function drawMap() {
 if (!S) return;
 const aps = airportByCode();
 const selected = new Set(routeResult?.codes || []);
 const line = (a,b,attrs) => {const p=project(aps[a].lon,aps[a].lat),q=project(aps[b].lon,aps[b].lat);return `<path d="M${p.join(',')} L${q.join(',')}" fill="none" ${attrs}/>`;};
 $('#map-areas').innerHTML = S.areas.filter(a => a.active && a.blocks).map(a => `<path d="${pathRing(a.polygon)}" fill="${a.kind === 'zone' ? '#f18b99' : '#a58aed'}" fill-opacity=".1" stroke="${a.kind === 'zone' ? '#ef8997' : '#ae94ee'}" stroke-opacity=".3" stroke-width=".5" stroke-dasharray="2 2"/>`).join('');
 $('#map-lines').innerHTML = S.segments.map(s => line(s.origin,s.destination,`stroke="${s.blocked ? '#c46f83' : '#7585ad'}" stroke-opacity="${network ? (s.blocked ? '.38' : '.27') : '.07'}" stroke-width=".6" ${s.blocked ? 'stroke-dasharray="2 2"' : ''}`)).join('');
 let path = '';
 if (routeResult?.status === 'ok') {
  const codes = routeResult.codes;
  for (let i=0;i<codes.length-1;i++) path += line(codes[i],codes[i+1],'stroke="#50dfbd" stroke-opacity=".2" stroke-width="6"') + line(codes[i],codes[i+1],'stroke="#72efce" stroke-width="1.7"');
  if (routeResult.direct_rejected?.length && codes.length > 2) path += line(codes[0],codes.at(-1),'stroke="#df7a8e" stroke-width="1" stroke-dasharray="3 2" stroke-opacity=".8"');
 }
 $('#map-route').innerHTML = path;
 const scale = viewBox[2] / 1000;
 $('#map-airports').innerHTML = S.airports.map(a => {
  const [x,y] = project(a.lon,a.lat); const primary = selected.has(a.code), r = (primary ? 3.6 : a.hub ? 2 : 1.6) * scale;
  return `<g class="airport-node" data-code="${a.code}" tabindex="0" role="button" aria-label="${esc(a.code+' '+a.name)}"><circle cx="${x}" cy="${y}" r="${r+4*scale}" fill="transparent"/><circle cx="${x}" cy="${y}" r="${r}" fill="${primary ? '#82f4d5' : a.operational ? '#8192bb' : '#d7788c'}" stroke="${primary ? '#d1ffed' : '#172239'}" stroke-width="${scale}"/>${primary || network || a.hub ? `<text x="${x+6*scale}" y="${y-5*scale}" fill="${primary ? '#e3fff8' : '#7183a9'}" font-size="${(primary ? 11 : 8)*scale}" font-weight="${primary ? 600 : 400}" stroke="#172239" stroke-width="${2*scale}" paint-order="stroke">${a.code}</text>` : ''}</g>`;
 }).join('');
 $('#route-map').setAttribute('viewBox', viewBox.join(' '));
}
function frameRoute() {
 const aps=airportByCode(); const codes=routeResult?.codes || [$('#origin').value,$('#destination').value];
 const p=codes.map(c => project(aps[c].lon,aps[c].lat));
 const left=Math.min(...p.map(v=>v[0])),right=Math.max(...p.map(v=>v[0])),top=Math.min(...p.map(v=>v[1])),bottom=Math.max(...p.map(v=>v[1]));
 const width=Math.max(300,(right-left)*1.65,(bottom-top)*3.1),height=width*.48;
 viewBox=[(left+right-width)/2,(top+bottom-height)/2,width,height];
}
function renderRoute(result) {
 routeResult=result;
 if (!network) frameRoute();
 drawMap();
 const el=$('#route-status');
 el.className='badge '+(result.status==='ok'?'green':result.status==='trivial'?'purple':'red');
 el.textContent=result.status==='ok'?'All legs verified':result.status==='trivial'?'Same airport':'No feasible route';
 if (result.status !== 'ok') {
  $('#route-results').innerHTML=`<section class="card"><div class="briefing-title">${icon('shield')}Dispatch decision</div><h2>${result.status==='trivial'?'No travel required':'Constraints prevent this route'}</h2><p>${esc(result.message)}</p></section><section class="card"><div class="briefing-title">${icon('document')}Constraint evidence</div><p>${esc((result.direct_rejected || result.shortest_unconstrained?.problems || ['The endpoints must be operational and runway-compatible.']).join('; '))}</p></section><section class="card"><div class="briefing-title">${icon('graph')}Reasoning policy</div><p>Infeasible legs are removed before path search. A route is never invented to fill a missing connection.</p></section>`;
  return;
 }
 const reasons=result.direct_rejected || [];
 $('#route-results').innerHTML=`<section class="card"><div class="briefing-title">${icon('route')}Recommended connection</div><div class="route-codes">${result.codes.map(c=>`<span>${esc(c)}</span>`).join('')}</div><div class="route-meta"><span><strong>${fmt(result.total_km,1)}</strong> km total</span><span><strong>${result.legs.length}</strong> legs</span><span><strong>${fmt(result.time_h,1)}</strong> h cruise</span></div></section><section class="card"><div class="briefing-title">${icon('shield')}Why the direct leg changes</div><p class="rejection">${esc(reasons.join('; ') || 'The direct segment is feasible under the current constraints.')}</p><p class="mini-note">${reasons.length?'Constraint evaluation precedes optimization.':'No active blocker or aircraft limit rejects this leg.'}</p></section><section class="card"><div class="briefing-title">${icon('check')}Leg-by-leg verification</div>${result.legs.map(l=>`<div class="leg-row"><span>${esc(l.from)} · ${esc(l.to)}</span><span>${fmt(l.km,1)} km <small>✓ R4</small></span></div>`).join('')}<p class="mini-note">Runway · range · operational status · airspace</p></section>`;
}
async function calculateRoute() {return busy($('#plan-button'),async()=>{
 const result=await api('/api/route',{origin:$('#origin').value,destination:$('#destination').value,aircraft:$('#aircraft').value,avoid:$$('#avoid-options input:checked').map(e=>e.value)});
 renderRoute(result);return result;
});}
function table(columns, rows, cells) {
 return `<table><thead><tr>${columns.map(c=>`<th>${esc(c)}</th>`).join('')}</tr></thead><tbody>${rows.length ? rows.map((row,i)=>`<tr>${row.map((v,j)=>`<td>${cells ? cells(v,j,i) : esc(v)}</td>`).join('')}</tr>`).join('') : `<tr><td colspan="${columns.length}">No matching rows.</td></tr>`}</tbody></table>`;
}
function resultCard(data, source, columns, rows) {
 return `<section class="card"><div class="result-head"><div><h2>${esc(data.question || data.id?.toUpperCase() || 'Query result')}</h2><p>${esc(source)}</p></div><span class="badge green">${rows.length} result rows</span></div><div class="table-wrap">${table(columns,rows)}</div>${data.evidence ? `<details><summary>Retrieved evidence · ${data.evidence.length} identifiers</summary><pre>${esc(JSON.stringify(data.evidence,null,2))}</pre></details>` : ''}<details><summary>SPARQL actually executed</summary><pre>${esc(data.sparql)}</pre></details>${data.llm_call?.status === "success" ? `<div class="callout"><h3>Generated model response · review against evidence</h3><p>${esc(data.llm_validation?.generated_explanation || data.llm_call.text)}</p></div>` : ""}${data.llm_call ? `<details><summary>Model call and validation</summary><pre>${esc(JSON.stringify({call:data.llm_call,validation:data.llm_validation},null,2))}</pre></details>` : ''}</section>`;
}
function renderAirportTable() {
 const search=$('#airport-search').value.toLowerCase();
 const aps=S.airports.filter(a=>`${a.code} ${a.icao} ${a.name} ${a.country}`.toLowerCase().includes(search));
 $('#airport-table').innerHTML=table(['Airport','Name','Country','Longest runway','Snapshot status'],aps.map(a=>[a.code,a.name,a.country,`${fmt(a.runway)} m`,a.operational?'Operational':'Closed']), (v,j)=>j===0 ? `<button class="airport-button" data-airport="${esc(v)}">${esc(v)}</button>` : j===4 ? `<span class="badge ${v==='Operational'?'green':'red'}">${esc(v)}</span>`:esc(v));
}
async function showEntity(code) {
 try {const data=await api(`/api/entity?code=${encodeURIComponent(code)}`); $('#entity-result').innerHTML=`<section class="card"><div class="result-head"><h2>${esc(code)} · RDF facts</h2><span class="badge purple">Explicit and inferred</span></div><p>${esc(data.uri)}</p><div class="table-wrap">${table(['Property','Value','Provenance'],data.facts.map(f=>[f.predicate,typeof f.value==='object'?JSON.stringify(f.value):f.value,f.rule || 'Explicit assertion']))}</div></section>`;$('#entity-result').scrollIntoView({behavior:'smooth',block:'start'});}catch(error){toast(error.message);}
}
function renderLinks(result) {
 $('#links-results').innerHTML=`<div class="results-heading"><div><h2>${esc(result.origin)} · novel link proposals</h2><p>Sorted by learned embedding distance; lower scores rank higher.</p></div><span class="badge purple">Hypotheses only</span></div><div class="hypothesis-note">${esc(result.notice)} ${result.feasible_suggestions.length} feasible candidate${result.feasible_suggestions.length===1?'':'s'} found when reranking the full novel candidate set.</div><div class="candidate-grid">${result.suggestions.map(r=>`<section class="card candidate-card"><div class="candidate-top"><div><div class="candidate-code">${esc(result.origin)} · ${esc(r.airport)}</div><div class="candidate-score">TransE score ${fmt(r.transe_score,3)}</div></div><span class="badge ${r.accepted?'green':'red'}">${r.accepted?'Passes constraints':'Rejected'}</span></div>${r.reasons.length?`<ul>${r.reasons.map(w=>`<li>${esc(w)}</li>`).join('')}</ul>`:'<p class="muted-text">Range, runway, operational status and active airspace checks passed. External route availability is unverified.</p>'}</section>`).join('')}</div>`;
}
async function loadEvaluation() {
 try {
  E=await api('/api/evaluation');renderMetrics();
  const embed=E.embeddings, v=E.verification;
  $('#evaluation-metrics').innerHTML=metric('Automated regression tests',v.tests_count ?? '—',v.passed?'Passed':'Review required','check')+metric('Executed SPARQL queries',E.sparql.queries?.length ?? '—',E.sparql.pass?'Two-engine parity':'Not verified','graph')+metric('Dispatcher benchmark',E.dispatcher.kg_grounded_pass ?? '—','Deterministic KG-only','plane')+metric('Model evaluation splits',embed.runs?.length ?? '—','Independent seeded splits','chart');
  $('#benchmark-bars').innerHTML=Object.entries(embed.summary || {}).map(([name,m])=>`<div class="bar-row"><span>${esc(name)}</span><div class="bar-track" title="Mean ${fmt(m.MRR.mean,3)}; split std ${fmt(m.MRR.std,3)}"><div class="bar-fill ${name.startsWith('TransE')?'purple':''}" style="width:${Math.min(100,m.MRR.mean/.7*100)}%"></div><span class="bar-whisker" style="left:${Math.max(0,(m.MRR.mean-m.MRR.std)/.7*100)}%;width:${2*m.MRR.std/.7*100}%"></span></div><strong>${fmt(m.MRR.mean,3)}</strong></div>`).join('');
  const run=embed.runs?.[0];
  $('#protocol-details').innerHTML=[['Train / validation / test',run?`${run.train_edges} / ${run.validation_edges} / ${run.test_edges}`:'Not run'],['Seeds',(embed.runs || []).map(r=>r.seed).join(', ')],['Parameter selection','Validation MRR'],['Ranking protocol','Filtered · bidirectional'],['Full-graph hub features','Excluded'],['Novel proposals rejected',embed.hybrid_rule_filtering?`${embed.hybrid_rule_filtering.rejected_pct}%`:'Not run']].map(([a,b])=>`<div class="protocol-row"><span>${esc(a)}</span><strong>${esc(b)}</strong></div>`).join('');
  const live=E.comparisons.filter(r=>r.live);const prepared=E.comparisons.find(r=>r.run==='prepared');
  const latest=live[0] || prepared;
  $('#run-comparison').disabled=!E.llm_configured || E.job?.status==='running';
  $('#comparison-status').innerHTML=E.job?.status==='running' ? `<div class="hypothesis-note"><span class="busy-spinner"></span>Live comparison running. ${latest?.pairs || 0} / 10 question pairs saved. Keep the server running.</div>` : live.length ? `<div class="hypothesis-note">Latest live run: ${esc(latest.run)} · ${latest.complete?'All real calls completed':'Partial run or call errors; inspect raw results'}.</div>` : `<div class="hypothesis-note">Prepared, not measured. ${prepared?.pairs || 0} question pairs are ready. ${E.llm_configured?'The selected provider is configured; start the live comparison when ready.':'Use Start_Free_LLM.ps1 or configure LLM_PROVIDER, its API key and LLM_MODEL, then restart the dashboard.'}</div>`;
  $('#comparison-table').innerHTML=table(['Setting','Real responses','Exact correctness','Precision','Recall','Evidence valid'],['llm_only','llm_plus_kg'].map(key=>{
   const s=latest?.summary?.[key] || {};return [key==='llm_only'?'LLM only':'LLM + knowledge graph',s.successful_calls || 0,s.accuracy==null?'Pending':`${fmt(s.accuracy*100,1)}%`,s.macro_precision==null?'Pending':fmt(s.macro_precision,3),s.macro_recall==null?'Pending':fmt(s.macro_recall,3),s.successful_calls ? `${s.evidence_valid} / ${s.successful_calls}`:'Pending'];
  }));
  const audit=E.source_audit.summary || {};
  $('#source-audit').innerHTML=`<div class="card-heading between"><div><h2>Source provenance audit</h2><p>Provider snapshots, comparisons and explicit assumptions.</p></div><a class="button secondary" href="/download?path=Results/source_audit.md">Open full source audit</a></div><div class="protocol-row"><span>Airport records compared</span><strong>${esc(audit.airport_records ?? 'Not audited')}</strong></div><div class="protocol-row"><span>Airport records requiring review</span><strong>${esc(audit.airport_statuses?.review_difference ?? 'Not audited')}</strong></div><div class="protocol-row"><span>Runway designators compared</span><strong>${esc(audit.runway_records ?? 'Not audited')}</strong></div><p>The provider comparison is recorded separately from the curated snapshot. Fictional hazards and simplified aircraft limits are never presented as verified operational data.</p>`;
 }catch(error){toast(error.message);}
}
const STEPS=[
 ['Run the local project','You / any team member','Open PowerShell in the repository. Install the pinned requirements and launch the dashboard.','<code>.\\.venv\\Scripts\\python.exe src/dashboard.py</code><p>Open http://127.0.0.1:8765. Start with KHI to DXB, B737-800; the verified route passes through UET.</p>'],
 ['Configure a free-tier model','You · account access required','Create an API key and choose a model available to your account. Never put the key in a screenshot or commit.','Set <code>LLM_PROVIDER</code>, <code>GEMINI_API_KEY</code> (or <code>GROQ_API_KEY</code>) and <code>LLM_MODEL</code> in the same terminal that starts the server. Restart it, then run 20 calls from Evaluation studio or the CLI. See the full guide for exact commands.'],
 ['Load and demonstrate GraphDB','You · local application required','Create the flightdispatch repository, choose OWL2-RL and import the schema and instance graph.','Import <code>Ontology/flight_dispatch_ontology.ttl</code> and <code>RDF_Knowledge_Graph/flight_dispatch_kg.ttl</code>. Run the actual Update file in SPARQL Update mode. Capture import, q09, inference and Visual Graph screenshots.'],
 ['Inspect the ontology in Protégé','You · local application required','Open the schema, inspect class/property hierarchies, and run the available reasoner.','Capture hierarchy, object-property characteristics and an actual reasoner outcome. Do not substitute local Python validation for a HermiT screenshot. Record any unsupported axiom or inconsistency honestly.'],
 ['Collect and verify evidence','You + partners','Use the filenames below and inspect every screenshot for readable data and correct context.','Dashboard captures, query outputs, model comparison and GUI screenshots have separate evidence entries. Ticking this browser checklist is your own reminder, not automated proof.'],
 ['Review, publish and submit','All three team members','Confirm real contributions, rehearse the demo, publish the branch and prepare the final submission ZIP.','Read <code>DEMO_AND_VIVA.md</code> and <code>COMPLETION_GUIDE.md</code>. Each member must explain their component and commit their own genuine work. Upload to Classroom only after the final review.']
];
function renderSteps() {
 let checked={};try{checked=JSON.parse(localStorage.getItem('skygraph-completion') || '{}');}catch{}
 $('#completion-steps').innerHTML=STEPS.map(([title,owner,body,detail],i)=>`<section class="card step"><span class="step-number">${String(i+1).padStart(2,'0')}</span><div><h3>${esc(title)}</h3><p>${esc(owner)}</p><p>${esc(body)}</p><details><summary>Show instructions</summary><p>${detail}</p></details><label class="checkbox"><input type="checkbox" data-step="${i}" ${checked[i]?'checked':''}>Marked done by me (not independently verified)</label></div></section>`).join('');
}
async function loadReadiness() {try{const data=await api('/api/readiness');$('#evidence-list').innerHTML=table(['Evidence filename','File status','What this proves'],data.evidence.map(e=>[`${e.id}.png`,e.present?'File present':'Not collected',e.verification]),(v,j)=>j===1?`<span class="badge ${v==='File present'?'green':'muted'}">${esc(v)}</span>`:esc(v));}catch(error){toast(error.message);}}
async function boot() {
 try {
  [S,E,world]=await Promise.all([api('/api/snapshot'),api('/api/evaluation'),fetch('/assets/world.geojson').then(r=>r.json()).catch(()=>null)]);
  $('#connection-error').classList.add('hidden');initializeControls();renderMetrics();drawLand();renderAirportTable();renderSteps();
  await calculateRoute();showView(location.hash.slice(1) || 'operations',false);
 }catch(error){$('#connection-error').textContent=`Cannot connect to SkyGraph: ${error.message} Start the Python dashboard server and reload this page.`;$('#connection-error').classList.remove('hidden');}
}
icons();
$('#navigation').addEventListener('click',e=>{const b=e.target.closest('[data-view]');if(b)showView(b.dataset.view);});
document.addEventListener('click',e=>{const b=e.target.closest('[data-go]');if(b)showView(b.dataset.go);});
window.addEventListener('hashchange',()=>showView(location.hash.slice(1),false));
$('#guide-link').addEventListener('click',()=>showView('completion'));
$('#refresh-button').addEventListener('click',()=>busy($('#refresh-button'),boot));
$('#route-form').addEventListener('submit',e=>{e.preventDefault();calculateRoute();});
$('#aircraft').addEventListener('change',aircraftFacts);
$('#swap-airports').addEventListener('click',()=>{[$('#origin').value,$('#destination').value]=[$('#destination').value,$('#origin').value];});
$('#layer-network').addEventListener('click',()=>{network=true;viewBox=[0,0,1000,480];$('#layer-network').classList.add('selected');$('#layer-route').classList.remove('selected');drawMap();});
$('#layer-route').addEventListener('click',()=>{network=false;frameRoute();$('#layer-route').classList.add('selected');$('#layer-network').classList.remove('selected');drawMap();});
function zoom(factor){const w=viewBox[2]*factor,h=viewBox[3]*factor;if(w<120||w>2200)return;viewBox=[viewBox[0]+(viewBox[2]-w)/2,viewBox[1]+(viewBox[3]-h)/2,w,h];drawMap();}
$('#zoom-in').addEventListener('click',()=>zoom(.8));$('#zoom-out').addEventListener('click',()=>zoom(1.25));$('#zoom-reset').addEventListener('click',()=>{network?viewBox=[0,0,1000,480]:frameRoute();drawMap();});
let drag=null;
$('#route-map').addEventListener('pointerdown',e=>{if(e.target.closest('.airport-node'))return;drag={x:e.clientX,y:e.clientY,v:[...viewBox]};$('#route-map').setPointerCapture(e.pointerId);});
$('#route-map').addEventListener('pointerup',()=>drag=null);
$('#route-map').addEventListener('pointermove',e=>{if(drag){const rect=$('#route-map').getBoundingClientRect();viewBox=[drag.v[0]-(e.clientX-drag.x)*drag.v[2]/rect.width,drag.v[1]-(e.clientY-drag.y)*drag.v[3]/rect.height,drag.v[2],drag.v[3]];drawMap();return;}const node=e.target.closest('.airport-node');if(node){const a=airportByCode()[node.dataset.code];$('#map-tooltip').innerHTML=`<strong>${esc(a.code)} · ${esc(a.name)}</strong><small>${esc(a.country)} · ${fmt(a.runway)} m runway</small>`;const rect=$('#map-stage').getBoundingClientRect();$('#map-tooltip').style.left=`${Math.min(e.clientX-rect.left+12,rect.width-210)}px`;$('#map-tooltip').style.top=`${Math.max(0,e.clientY-rect.top-60)}px`;$('#map-tooltip').classList.remove('hidden');}else $('#map-tooltip').classList.add('hidden');});
$('#route-map').addEventListener('pointerleave',()=>$('#map-tooltip').classList.add('hidden'));
$('#route-map').addEventListener('click',e=>{const node=e.target.closest('.airport-node');if(node){$('#destination').value=node.dataset.code;toast(`Arrival set to ${node.dataset.code}. Calculate to apply all constraints.`);}});
$('#route-map').addEventListener('keydown',e=>{const node=e.target.closest('.airport-node');if(node && (e.key==='Enter'||e.key===' ')){e.preventDefault();$('#destination').value=node.dataset.code;toast(`Arrival set to ${node.dataset.code}. Calculate to apply all constraints.`);}});
$('#knowledge-tabs').addEventListener('click',e=>{const b=e.target.closest('[data-panel]');if(!b)return;$$('#knowledge-tabs button').forEach(x=>x.classList.toggle('selected',x===b));$$('.knowledge-panel').forEach(p=>p.classList.toggle('hidden',p.id!==`panel-${b.dataset.panel}`));});
$('#question-form').addEventListener('submit',e=>{e.preventDefault();busy($('#question-form button[type=submit]'),async()=>{const data=await api('/api/question',{cq:$('#unseen-question').value.trim() || $('#cq-select').value,live:$('#cq-live').checked});$('#cq-result').innerHTML=resultCard(data,data.answer_source,data.columns,data.accepted_rows);});});
$('#sparql-form').addEventListener('submit',e=>{e.preventDefault();busy($('#sparql-form button'),async()=>{const data=await api('/api/query',{id:$('#query-select').value});$('#sparql-result').innerHTML=resultCard(data,data.source,data.columns,data.rows);});});
$('#airport-search').addEventListener('input',renderAirportTable);
$('#airport-table').addEventListener('click',e=>{const b=e.target.closest('[data-airport]');if(b)showEntity(b.dataset.airport);});
$('#links-form').addEventListener('submit',e=>{e.preventDefault();busy($('#links-button'),async()=>renderLinks(await api('/api/links',{origin:$('#link-origin').value,aircraft:$('#link-aircraft').value,k:Number($('#link-k').value)})));});
$('#evaluation-refresh').addEventListener('click',()=>busy($('#evaluation-refresh'),loadEvaluation));
$('#run-comparison').addEventListener('click',()=>$('#compare-dialog').showModal());
$('#compare-dialog').addEventListener('close',async()=>{if($('#compare-dialog').returnValue==='run'){try{await api('/api/compare',{});loadEvaluation();}catch(error){toast(error.message);}}});
$('#readiness-refresh').addEventListener('click',()=>busy($('#readiness-refresh'),loadReadiness));
$('#completion-steps').addEventListener('change',e=>{if(e.target.dataset.step===undefined)return;let saved={};try{saved=JSON.parse(localStorage.getItem('skygraph-completion')||'{}');}catch{}saved[e.target.dataset.step]=e.target.checked;localStorage.setItem('skygraph-completion',JSON.stringify(saved));});
setInterval(()=>{if(activeView==='evaluation'&&E?.job?.status==='running')loadEvaluation();},4000);
boot();
