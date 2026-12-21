import {km, plan, requirements} from './route.mjs';
const id = key => document.getElementById(key);
const direction = id('direction'), input=id('from'), landmark=id('landmark');
const keys = Object.keys(requirements);
const el = (tag,text,cls) => {
  const n=document.createElement(tag);
  if(text) n.textContent=text;
  if(cls) n.className=cls;
  return n;
};
let inventory, route;
function showStop(stop, next, after) {
  const past=stop.ahead<0, excluded=stop.excluded.length>0;
  const state=past?'Passed':excluded?'Excluded':stop===next?'Next':stop===after?'If missed':'Later';
  const item=el('li',null,past||excluded?'muted':stop===next?'next':stop===after?'after':'');
  const location=el('div',null,'location');
  location.append(el('strong',km(stop.at)),el('small',state));
  const details=el('div',null,'place');
  details.append(el('h3',stop.name));
  const approach=stop.direct ? 'Direct access' : 'Exit 228 · Via interchange';
  details.append(el('p',[stop.special,approach].filter(Boolean).join(' · '),'access'));
  const facilities=[
    stop.toilets+' '+(stop.kind?.toLowerCase()||'unspecified')+' toilet'+(stop.toilets>1?'s':''),
    stop.wheelchair?'Wheelchair toilet listed':'Wheelchair access unconfirmed',
    stop.year?'Year-round':'Season unconfirmed',
    stop.trucks?'Truck space listed':stop.trucks===false?'No truck space listed':'Truck space unconfirmed',
    stop.tables===null?'Tables unconfirmed':stop.tables+' picnic tables'
  ];
  details.append(el('p',facilities.join(' · ')));
  if (excluded) details.append(el('p','Skipped by filter · '+stop.excluded.join(' · '),'reason'));
  const foot=el('div',null,'source');
  const link=el('a',stop.code+' · Road log p. '+stop.page+' (PDF)');
  link.href=inventory.lki+'#page='+stop.page;
  link.target='_blank';
  link.rel='noopener noreferrer';
  link.title='Segment '+stop.segment+' at '+km(stop.local)+' · PDF';
  foot.append(link);
  if (!past) {
    const button=el('button','Passed this exit →');
    button.setAttribute('aria-label','Mark '+stop.name+' exit passed');
    button.onclick=()=>{
      setFrom(stop.at+1);
      id('trip').scrollIntoView({block:'start'});
      id('ahead').focus({preventScroll:true});
    };
    foot.append(button);
  }
  details.append(foot);
  item.append(location,details);
  return item;
}

function update() {
  const from=Math.round(input.valueAsNumber*100);
  const valid=input.validity.valid && Number.isInteger(from) && from>=0 && from<=route.length;
  id('error').textContent=valid?'':'Enter a distance from 0 to '+km(route.length)+' with up to two decimal places.';
  id('results').hidden=id('link').hidden=id('print').disabled=!valid;
  if (!valid) return;
  const selected=Object.fromEntries(keys.map(k=>[k,id(k).checked]));
  const active=keys.filter(k=>selected[k]);
  const query=new URLSearchParams({direction:direction.value,km:(from/100).toFixed(2)});
  for(const key of active) query.set(key,'1');
  id('link').href='#'+query;
  const match=[...landmark.options].find(o=>o.value===String(from));
  landmark.value=match?.value??'custom';
  const {stops,next,after,extra,remaining,end,count}=plan(route,from,selected);
  const text=(k,v)=>{id(k).textContent=v};
  const start=route.landmarks[0].name;
  text('trip',(direction.value==='NB'?'Northbound':'Southbound')+' · '+km(from)+' from '+start+' · '+(active.map(k=>requirements[k]).join(', ')||'All listed washrooms'));
  text('now',next?'Next washroom exit':'No further match');
  text('ahead',next?next.ahead===0?'At exit':km(next.ahead):km(remaining));
  text('next',next?[next.name,next.special,!next.direct?'Exit 228':null].filter(Boolean).join(' · '):'to the end of this strip');
  text('then',next?'If you miss it':'End of strip');
  text('extra',after?'+'+km(extra):next?'Last match':end.split(' · ')[1]);
  text('after',after?[after.name,after.special,!after.direct?'Exit 228':null,km(after.ahead)+' from your start'].filter(Boolean).join(' · '):next?'No further match before '+end:'Coverage ends at '+end);
  text('end','End of strip · '+end+' at '+km(route.length)+' · '+km(remaining)+' left from your start. No listings are checked beyond this point.');
  text('count',count+' matching ahead');
  id('stops').replaceChildren(...stops.map(s=>showStop(s,next,after)));
}

function setFrom(n) {
  input.value=(n/100).toFixed(2);
  update();
}
function selectRoute(from=0) {
  route=inventory[direction.value];
  const places=[...route.landmarks,...route.stops].sort((a,b)=>a.at-b.at);
  landmark.replaceChildren(...places.map(s=>new Option(s.name+' · '+km(s.at),s.at)),new Option('Custom distance','custom'));
  id('prompt').textContent='Or km from '+route.landmarks[0].name;
  id('origin').textContent='0 to '+km(route.length)+' along this strip. Distances differ from highway signs.';
  input.max=(route.length/100).toFixed(2);
  setFrom(from);
}
function readLink(){
  const p=new URLSearchParams(location.hash.slice(1));
  direction.value=p.get('direction')==='SB'?'SB':'NB';
  for(const k of keys) id(k).checked=p.get(k)==='1';
  const km=Number(p.get('km'));
  selectRoute(Number.isFinite(km)?Math.round(km*100):0);
}
async function start() {
  const response=await fetch('./stops.json');
  if(!response.ok) throw Error('Inventory unavailable');
  inventory=await response.json();
  id('lki').href=inventory.lki;
  id('edition').textContent='BC Highway 5 · Rest area records retrieved '+inventory.retrieved+' · Highway distances from the July 2026 BC road log. Manually reviewed snapshot.';
  for (const key of keys){
    const field=el('input'), label=el('label');
    field.type='checkbox'; field.id=key;
    field.onchange=update;
    label.append(field,requirements[key]);
    id('filters').append(label);
  }
  id('ahead').tabIndex=-1;
  direction.onchange=()=>selectRoute();
  input.oninput=update;
  landmark.onchange=()=>{
    if (landmark.value==='custom'){input.focus();input.select()}
    else setFrom(Number(landmark.value));
  };
  id('reset').onclick=()=>{for(const key of keys) id(key).checked=false;setFrom(0)};
  id('print').onclick=()=>window.print();
  window.addEventListener('hashchange',readLink);
  readLink();
  id('status').hidden=true;
  id('planner').hidden=false;
}
start().catch(()=>{id('status').textContent='The BC inventory did not load. Reload or check the provincial sources below.'});
