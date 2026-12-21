// Distance is measured in 10 m units throughout, including near an exit.
export const km = n => (n/100).toFixed(2)+' km';

export const requirements = {
  flush: 'Flush toilets', wheelchair: 'Wheelchair access to toilets', trucks: 'Commercial truck space',
  direct: 'Direct highway access', tables: 'Picnic tables', ordinary:'Exclude chain-up and brake-check sites'
};

export function exclusions(stop, selected) {
  const reasons = [];
  if (selected.flush && stop.kind!=='Flush') reasons.push(stop.kind ? stop.kind+' toilets' : 'Toilet type unknown');
  if (selected.wheelchair && !stop.wheelchair) reasons.push('Wheelchair access unconfirmed');
  if (selected.trucks && !stop.trucks) reasons.push('No confirmed truck space');
  if (selected.direct && !stop.direct) reasons.push('Interchange access');
  if (selected.tables && !(stop.tables>0)) reasons.push('No confirmed tables');
  if (selected.ordinary && stop.special) reasons.push(stop.special);
  return reasons;
}

export function plan(route, from, selected={}) {
  if (!Number.isInteger(from) || from<0 || from>route.length) throw RangeError('Outside the reviewed route.');
  const stops = route.stops.map(stop=>({...stop, ahead:stop.at-from, excluded:exclusions(stop,selected)}));
  const candidates=stops.filter(s=>s.ahead>=0 && !s.excluded.length);
  const [next,after]=candidates;
  return {stops,next,after,extra:after?after.at-next.at:null, remaining:route.length-from,
    end:route.landmarks.at(-1).name,count:candidates.length};
}
