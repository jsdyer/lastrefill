import {places,mapLink} from './places.mjs';
const $=id=>document.getElementById(id);
const km=m=>(m/1000).toFixed(2);
const node=(tag,text,css)=>{const e=document.createElement(tag); if(text!=null)e.textContent=text; if(css)e.className=css; return e;};
let data,tracks,title,worker,last,fileSelection=0;
const cities = {};
let city = 'vancouver';
const toronto = () => city === 'toronto';
function selectCity(name) {
  const example = !tracks || tracks[0] === data.route;
  city = name;
  data = cities[city];
  $('city').value = city;
  const place=places[city];
  $('example').textContent='Use the '+place.name+' example';
  $('rider-title').textContent='Next fountain on the example';
  document.querySelector('label[for="from-metres"]').textContent='Position in metres from the start';
  $('wash-options').hidden=!data.facilities.some(f=>f.kind==='Washroom');
  $('city-note').textContent=place.note+(city==='vancouver'?'':' The example line illustrates distance only and provides no directions.');
  if (city==='vancouver' && data.washroomNote) $('city-note').textContent+=' '+data.washroomNote;
  $('browse').textContent='Browse '+place.name+' facilities';
  $('browse').href='./cities/'+city+'/';
  $('filter').replaceChildren(...place.filters.map(([value,label])=>new Option(label,value)));
  if (example) reset();
  else calculate();
}
let openLinkedReading = location.hash === '#stops' && new URLSearchParams(location.search).has('from');
function reset(){fileSelection++;tracks=[data.route];title=places[city].example;$('file').value='';$('error').textContent='';calculate();}
function calculate(){
  if(!data || !tracks)return;
  worker?.terminate();
  $('stops').replaceChildren();
  $('gap-list').hidden=true;
  $('diagram').replaceChildren();
  $('coverage').textContent='';
  $('routeName').textContent=title;
  last = null;
  $('example-reading').hidden = true;
  worker=new Worker('./worker.mjs',{type:'module'});
  $('summary').textContent='Measuring route…';
  worker.onmessage=({data:result})=>{last=result;draw();};
  worker.onerror=()=>{$('error').textContent='The route could not be measured. Try the example or a smaller GPX.';};
  worker.postMessage({tracks,records:data,radius:Number($('radius').value),filter:$('filter').value});
}
function cityFountain(id) {
  const url = new URL('https://opendata.vancouver.ca/api/explore/v2.1/catalog/datasets/drinking-fountains/records');
  url.searchParams.set('where', 'mapid="' + id + '"');
  url.searchParams.set('limit', '1');
  return url.href;
}

function readExample() {
  const isExample = tracks[0] === data.route;
  $('example-reading').hidden = !isExample;
  if (!isExample || !last) return;
  const input = $('from-metres');
  const furthest = Math.round(last.total);
  input.max = String(furthest);
  const from = Math.min(furthest, Math.max(0, Math.round(input.valueAsNumber || 0)));
  input.value = String(from);
  const next = last.visits.find(v => v.facility.kind === 'Fountain' && Math.round(v.at) >= from);
  const reading = $('next-reading');
  if (next) {
    const at = Math.round(next.at);
    reading.textContent = next.facility.name + ' is ' + (at - from).toLocaleString('en-CA') +
      ' m ahead (' + at.toLocaleString('en-CA') + ' m along the route minus ' + from.toLocaleString('en-CA') +
      ' m). Its mapped position is ' + Math.round(next.offset) + ' m off the route.';
  } else {
    reading.textContent = 'No matching fountain ahead of this position on the example route.';
  }
  const link = new URL(location.pathname, location.origin);
  link.search = new URLSearchParams({radius:$('radius').value, filter:$('filter').value, from:String(from)});
  if (city!=='vancouver') link.searchParams.set('city',city);
  link.hash = 'stops';
  $('example-link').href = link.href;
}
function draw(){
  const {total,visits,sections,longest}=last;
  $('routeName').textContent=title;
  const summary=$('summary'); summary.replaceChildren(node('span','Longest covered gap','eyebrow'),node('strong',longest ? km(longest.to-longest.from)+' km' : 'Outside coverage'),node('p',longest ? longest.start+' → '+longest.end : 'This track does not enter the City of '+places[city].name+'.'));
  if (toronto()) {
    const warning = $('filter').value==='all'
      ? 'Inventory only. Closed stops count in this gap.'
      : $('filter').value==='year' ? 'Toronto lists no year-round fountains. The gap spans the covered section.'
      : 'Only records marked open count. Check the posting date. Winter shutdowns may apply.';
    summary.append(node('p',warning));
  }
  if(city==='hamilton')summary.append(node('p','Operating seasons are unknown. Confirm service before relying on this gap.'));
  if(city==='ottawa')summary.append(node('p','The latest fountain record edit is '+data.dates.latest_fountain_edit+'. Check current hours.'));
  const gaps=$('gaps');
  gaps.replaceChildren();
  const ranked=last.gaps.filter(g=>g.to>g.from).sort((a,b)=>(b.to-b.from)-(a.to-a.from));
  $('gap-list').hidden=!ranked.length;
  $('gap-label').textContent='Compare '+ranked.length+' refill gap'+(ranked.length===1?'':'s')+' · longest first';
  for(const g of ranked.slice(0,20)){
    const li=node('li');
    li.append(node('strong',km(g.to-g.from)+' km'),document.createTextNode(' · '+g.start+' → '+g.end+' ('+km(g.from)+'–'+km(g.to)+' km along the track)'));
    gaps.append(li);
  }
  const visible=visits.filter(v=>$('wash').checked || v.facility.kind==='Fountain');
  const diagram=$('diagram'); diagram.replaceChildren(); diagram.setAttribute('aria-hidden','true');
  for(const s of sections){const el=node('div',null,s.covered?'line':'line outside');el.style.left=(100*s.from/total)+'%';el.style.width=(100*(s.to-s.from)/total)+'%';diagram.append(el);}
  for(const v of visible){const el=node('i',null,v.facility.kind==='Fountain'?'dot':'dot wash');el.style.left=(100*v.at/total)+'%';diagram.append(el);}
  const outside=sections.filter(s=>!s.covered);
  $('coverage').textContent=km(total)+' km of recorded track · '+tracks.length+' track section'+(tracks.length===1?'':'s')+'. '+(outside.length ? 'Outside city coverage at '+outside.map(s=>km(s.from)+'–'+km(s.to)+' km').join(', ')+'.':'Entire track within '+places[city].name+' coverage.')+' Gaps include the ends of each covered section. Separate GPX segments are measured independently.';
  const list=$('stops');list.replaceChildren();
  if(!visible.length)list.append(node('p','No matching facilities. Try increasing the search distance or changing the season filter.'));
  for(const {facility:f,at,offset,gap} of visible){
    const row=node('article'),pos=node('div',null,'position');pos.append(node('b',km(at)),node('small','km along'));row.append(pos);
    const body=node('div');body.append(node('small',f.kind+' · '+Math.round(offset)+' m off route'),node('h4',f.name));
    if(f.location && f.location!==f.name)body.append(node('p',f.location));
    if(f.kind==='Fountain')body.append(node('p',(f.season || 'Operating season unknown')+' · '+km(gap || 0)+' km since preceding refill or section start'));
    else if(city==='vancouver')body.append(node('p','Winter: '+(f.winter || 'unknown')+' · Summer: '+(f.summer || 'unknown')+' · Wheelchair access: '+(f.accessible || 'unknown')));
    if(city==='vancouver' && f.kind === 'Fountain' && f.id) {
      const source = node('a','City fountain record · '+f.id);
      source.href = cityFountain(f.id);
      body.append(node('p',Math.round(at).toLocaleString('en-CA')+' m along the route'),source);
    }
    if(city!=='vancouver'){
      const source=node('a',places[city].name+' inventory · '+f.id);
      source.href=places[city][f.kind];
      body.append(source);
    }
    const map=node('a','View facility on OpenStreetMap');
    map.href=mapLink(f);
    map.rel='noreferrer';
    map.target='_blank';
    const mapRow=node('p');
    mapRow.append(map);
    body.append(mapRow);
    if(f.note)body.append(node('p',f.note));
    row.append(body);list.append(row);
  }
  readExample();
  if (openLinkedReading) {
    openLinkedReading = false;
    $('example-reading').scrollIntoView();
  }
}
function readGPX(xml){
  const doc=new DOMParser().parseFromString(xml,'application/xml');
  if(doc.querySelector('parsererror') || doc.documentElement.localName!=='gpx')throw Error('Choose a valid GPX track or route.');
  const by=(parent,key)=>Array.from(parent.children).filter(e=>e.localName===key);
  const make=(group,tag)=>by(group,tag).map(e=>{
    const x=e.getAttribute('lon'),y=e.getAttribute('lat'),lon=Number(x),lat=Number(y);
    if(!x?.trim()||!y?.trim()||!Number.isFinite(lon)||!Number.isFinite(lat)||Math.abs(lat)>90||Math.abs(lon)>180)throw Error('A GPX point has invalid coordinates.');
    return [lon,lat];
  });
  let groups=by(doc.documentElement,'trk').flatMap(t=>by(t,'trkseg').map(s=>make(s,'trkpt'))).filter(t=>t.length>=2);
  if(!groups.length)groups=by(doc.documentElement,'rte').map(s=>make(s,'rtept')).filter(t=>t.length>=2);
  if(!groups.length || !groups.some(g=>g.some(p=>p[0]!==g[0][0] || p[1]!==g[0][1])))throw Error('The GPX needs a track or route with distinct points.');
  if(groups.reduce((n,g)=>n+g.length,0)>50000)throw Error('Choose a GPX with at most 50,000 points.');
  return groups;
}
$('file').onchange=async()=>{try{const selection=++fileSelection;const f=$('file').files[0];if(!f)return;if(f.size>12*1024*1024)throw Error('Choose a GPX smaller than 12 MB.');const xml=await f.text();if(selection!==fileSelection)return;tracks=readGPX(xml);title=f.name;$('error').textContent='';calculate();}catch(e){$('error').textContent=e.message;$('file').value='';}};
$('from-metres').onchange=()=>{if(last)readExample();};
$('city').onchange=()=>{ $('from-metres').value='0'; selectCity($('city').value); };
$('example').onclick=()=>{if(data)reset();}; for(const id of ['radius','filter'])$(id).onchange=calculate;
$('wash').onchange=()=>{if(last)draw();};
async function load(name) {
  const response=await fetch('./'+name+'.json');
  if (!response.ok) throw Error(name);
  return response.json();
}
const options = new URLSearchParams(location.search);
const wanted=Object.hasOwn(places,options.get('city'))?options.get('city'):'vancouver';
async function loadCity(name) {
  if (name==='toronto') {
    const records=await load('toronto');
    const d=records.dates;
    $('toronto-dates').textContent='Retrieved '+records.retrieved+'. '+records.count+' seasonal water points (export '+d.fountains+'). Ward export '+d.boundary+'.';
    try{
      const wash=await load('toronto-washrooms');
      records.facilities.push(...wash.facilities);
      $('toronto-dates').textContent+=' '+wash.washrooms+' washrooms (export '+wash.dates.washrooms+', retrieved '+wash.retrieved+').';
    }catch{$('toronto-dates').textContent+=' Toronto washrooms could not load.';}
    cities.toronto=records;
  } else if(name==='hamilton'||name==='ottawa'){
    const records=await load(name),d=records.dates;
    cities[name]=records;
    $(name+'-dates').textContent='Retrieved '+records.retrieved+'. '+records.fountains+' fountains. '+
      (name==='hamilton'?records.washrooms+' park washrooms. Layer edits · fountains '+d.fountains+', washrooms '+d.washrooms+'. ':
      'Latest fountain row edit '+d.latest_fountain_edit+'. ' )+'Boundary source '+d.boundary+'.';
  } else {
    const [records,meta]=await Promise.all([load('data'),load('status')]);
    const coverage=meta.washroom_coverage;
    if (coverage) records.washroomNote='Of '+meta.washrooms+' washrooms, the City lists winter hours for '+coverage.winter+
      ', summer hours for '+coverage.summer+' and wheelchair access information for '+coverage.accessible+'.';
    $('dates').textContent='Retrieved '+meta.retrieved+'. '+meta.fountains+' fountain records (city release '+meta.dates.fountains+', '+meta.unknown+' unknown seasons) and '+meta.washrooms+' washrooms (city release '+meta.dates.washrooms+').';
    cities.vancouver=records;
  }
}
await Promise.all(Object.keys(places).map(async name=>{
  try { await loadCity(name); }
  catch {
    $('city').querySelector('[value="'+name+'"]').disabled=true;
    $(name==='vancouver'?'dates':name+'-dates').textContent='City data unavailable. Reload to retry.';
  }
}));
if (Object.keys(cities).length) {
  $('city').disabled=$('file').disabled=false;
  const available=Boolean(cities[wanted]);
  if (!available) openLinkedReading=false;
  selectCity(available ? wanted : Object.keys(cities)[0]);
  if (!available) $('error').textContent='The requested city could not load. Showing another city’s example.';
  else {
    for (const id of ['radius','filter']) {
      if (Array.from($(id).options).some(item => item.value === options.get(id))) $(id).value = options.get(id);
    }
    const start=options.get('from');
    if (start!==null && /^\d{1,7}$/.test(start)) $('from-metres').value=start;
    calculate();
  }
} else $('summary').textContent='City data could not be loaded. Reload this page to retry.';
