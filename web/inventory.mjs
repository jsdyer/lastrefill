const byId=id=>document.getElementById(id);
const fold=value=>value.normalize('NFD').replace(/\p{M}/gu,'').toLowerCase();
const records=Array.from(document.querySelectorAll('#records article'),row=>({
  row,tags:row.dataset.tags.split(' '),text:fold(row.innerText)
}));
const more=byId('more'), query=byId('query'), type=byId('type');
let limit=15;
function show(expand=false){
  limit=expand?limit+15:15;
  const terms=fold(query.value).trim().split(/\s+/);
  let matches=0,firstNew;
  for(const {row,tags,text} of records){
    const match=(!type.value||tags.includes(type.value))&&terms.every(word=>text.includes(word));
    if(match)matches++;
    const visible=match&&matches<=limit;
    if(expand&&visible&&row.hidden&&!firstNew)firstNew=row;
    row.hidden=!visible;
  }
  byId('count').textContent=matches?'Showing '+Math.min(matches,limit)+' of '+matches+' matching records.':'No matches. Try another term or select all facilities.';
  more.hidden=matches<=limit;
  if(firstNew){firstNew.tabIndex=-1;firstNew.focus();}
}
query.oninput=type.onchange=()=>show();
more.onclick=()=>show(true);
byId('controls').hidden=false;
show();
