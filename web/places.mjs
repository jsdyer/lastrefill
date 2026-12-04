const item=id=>'https://www.arcgis.com/home/item.html?id='+id;
export const places={
 vancouver:{name:'Vancouver',example:'English Bay to Second Beach',note:'City facilities only. Compare posted year-round fountains with all seasons. Check local closures separately.',
   filters:[['year','Posted year-round only'],['all','All mapped seasons']],
   Fountain:'https://opendata.vancouver.ca/explore/dataset/drinking-fountains/',Washroom:'https://opendata.vancouver.ca/explore/dataset/public-washrooms/'},
 toronto:{name:'Toronto',example:'The Esplanade · straight-line example',note:'Park water is seasonal, usually May to October. Check posting dates. Washrooms include indoor facilities with separate hours.',
   filters:[['open','City marked open (check date)'],['all','All mapped, including closures'],['year','Year-round only (none listed)']],
   Fountain:'https://open.toronto.ca/dataset/parks-drinking-fountains/',Washroom:'https://open.toronto.ca/dataset/washroom-facilities/'},
 hamilton:{name:'Hamilton',example:'Bayfront Park and Pier 4 · straight-line example',note:'The inventory includes indoor and outdoor units. The city supplies no operating season or live availability in this layer. Compare all fountains with those explicitly listing a bottle filler.',
   filters:[['all','All mapped fountains'],['bottle','Reported bottle fillers only']],
   Fountain:item('a7b5655b5d6145de936a20a841e99cb1'),Washroom:item('a587bf2faa4b4e91bf193022ca118f3e')},
 ottawa:{name:'Ottawa',example:'Jack Purcell Park and City Hall · straight-line example',note:'Many year-round fountains are inside buildings. Check facility hours and listed closures. This layer has no washrooms.',
   filters:[['year','Posted year-round only'],['all','All mapped seasons'],['outdoor','Outdoor only, all seasons']],
   Fountain:item('44ae281b5c6e4b5ab883b82d43bf00e9')}
};
export const mapLink=f=>'https://www.openstreetmap.org/?mlat='+f.xy[1]+'&mlon='+f.xy[0]+'#map=18/'+f.xy[1]+'/'+f.xy[0];
