(()=>{'use strict';
 const $=id=>document.getElementById(id);
 const dateKey=d=>[d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-');
 const fmt=new Intl.DateTimeFormat('de-DE',{weekday:'short',day:'2-digit',month:'2-digit'});
 const routes={stock:['mpBlsTab','mpStockMode'],shopping:['mpBlsTab','mpShoppingMode'],recipes:['srTab'],agenda:['srTab','srAgendaToggle']};
 function init(){
  const calendar=$('weekCalendar'), stock=window.mpBlsPlanner, recipes=window.mpRecipePlanner;
  if(!calendar||!stock||!recipes||$('mpHomeOverview'))return;
  const style=document.createElement('style');style.textContent=`#mpHomeOverview{margin:12px 0 0;padding-top:12px;border-top:1px solid var(--line,#e8e8df);color:var(--ink,#19352e)}#mpHomeOverview h3{margin:0 0 3px;font-size:15px}#mpHomeOverview p{font-size:11px;margin:5px 0;color:#52675b}#mpHomeOverview .mph-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:7px;margin:9px 0}#mpHomeOverview button{min-width:0;min-height:44px;border:1px solid #dce5d2;border-radius:12px;background:#f4f5ef;color:#19352e;font:inherit;cursor:pointer;overflow-wrap:anywhere}#mpHomeOverview .mph-tile{text-align:left;padding:9px;display:grid;gap:2px}#mpHomeOverview .mph-tile span{font-size:11px;font-weight:700}#mpHomeOverview .mph-tile strong{font-size:21px;line-height:1.15}#mpHomeOverview .mph-tile small{font-size:10px;color:#52675b}#mpHomeOverview .mph-filters{display:flex;gap:6px;flex-wrap:wrap}#mpHomeOverview .mph-filters button{flex:1;padding:5px 8px;font-size:12px;font-weight:700}#mpHomeOverview button[aria-pressed=true]{background:var(--lime,#d7f36b);border-color:#c9e457}#mpHomeOverview ul{margin:8px 0;padding-left:20px;font-size:12px;overflow-wrap:anywhere}#mpHomeOverview button:disabled{opacity:.55;cursor:default}@media print{#mpHomeOverview{display:none!important}}`;document.head.append(style);
  const el=document.createElement('section');el.id='mpHomeOverview';el.setAttribute('aria-labelledby','mpHomeTitle');
  el.innerHTML='<h3 id="mpHomeTitle">Auf einen Blick</h3><p>Vorräte, Einkauf und Kochtermine</p><div class="mph-grid"><button type="button" class="mph-tile" data-route="stock"><span>Kühlschrank</span><strong data-value="stock">—</strong><small>Vorratspositionen ›</small></button><button type="button" class="mph-tile" data-route="shopping"><span>Einkaufsliste</span><strong data-value="shopping">—</strong><small>Offene Einträge ›</small></button><button type="button" class="mph-tile" data-route="recipes"><span>Rezepte</span><strong data-value="recipes">—</strong><small>Gespeichert ›</small></button><button type="button" class="mph-tile" data-route="agenda"><span>Kochplan</span><strong data-value="agenda">—</strong><small>Termine im Zeitraum ›</small></button></div><div class="mph-filters" role="group" aria-label="Kochtermine im Zeitraum"><button type="button" data-days="1" aria-pressed="false">Heute</button><button type="button" data-days="7" aria-pressed="true">7 Tage</button><button type="button" data-days="28" aria-pressed="false">28 Tage</button></div><p data-status role="status" aria-live="polite"></p><ul data-list hidden></ul>';
  calendar.append(el);
  let days=7,stale=false;
  const value=(key,n)=>{el.querySelector('[data-value="'+key+'"]').textContent=String(n);};
  const status=el.querySelector('[data-status]'),list=el.querySelector('[data-list]');
  function refresh(){
   try{
    if(stale)throw Error('external');
    const today=new Date(),end=new Date(today);end.setDate(end.getDate()+days-1);
    const from=dateKey(today),to=dateKey(end),all=recipes.recipes(),names=new Map(all.map(r=>[r.id,r.name]));
    const entries=recipes.agenda().filter(a=>a.date>=from&&a.date<=to).sort((a,b)=>a.date.localeCompare(b.date));
    value('stock',stock.stock().length);value('shopping',stock.shopping().filter(x=>!x.done).length);value('recipes',all.length);value('agenda',entries.length);
    list.replaceChildren();for(const a of entries.slice(0,5)){const li=document.createElement('li');li.textContent=fmt.format(new Date(a.date+'T12:00:00'))+' · '+(names.get(a.recipeId)||'Rezept');list.append(li);}list.hidden=!entries.length;
    status.textContent=entries.length?`${entries.length} Kochtermin(e) im Zeitraum${entries.length>5?' · erste 5 angezeigt':''}.`:'Keine Kochtermine im gewählten Zeitraum.';
   }catch(_){for(const k of Object.keys(routes))value(k,'—');list.replaceChildren();list.hidden=true;status.textContent='Übersicht nicht aktuell. Bitte App neu öffnen.';}
   for(const b of el.querySelectorAll('[data-route]'))b.disabled=!routes[b.dataset.route].every(id=>$(id)&&!$(id).disabled);
  }
  el.addEventListener('click',e=>{const b=e.target.closest('button');if(!b||b.disabled)return;if(b.dataset.days){days=Number(b.dataset.days);for(const x of el.querySelectorAll('[data-days]'))x.setAttribute('aria-pressed',String(x===b));refresh();}else if(b.dataset.route){for(const id of routes[b.dataset.route]){const x=$(id);if(!x||x.disabled||x.closest('[hidden]'))break;x.click();}}});
  window.addEventListener('mp:state-saved',refresh);window.addEventListener('pageshow',refresh);document.addEventListener('visibilitychange',()=>{if(!document.hidden)refresh();});
  window.addEventListener('storage',e=>{if(e.key==='makroplan_state_v1'||e.key===null){stale=true;refresh();}});
  new MutationObserver(refresh).observe($('tabPlan'),{attributes:true,attributeFilter:['aria-current']});
  refresh();
 }
 window.addEventListener('mp-boot-ready',init,{once:true});if($('mp20Boot')?.hidden)init();
})();
