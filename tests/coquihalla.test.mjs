import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {plan,km} from '../web/coquihalla/route.mjs';

const {NB,SB}=JSON.parse(readFileSync(new URL('../web/coquihalla/stops.json',import.meta.url)));
test('each direction has its own exits and approach distances',()=>{
  assert.deepEqual(NB.stops.map(s=>s.code),['R0179','R0181','R0096','R0091','R0212']);
  assert.deepEqual(SB.stops.map(s=>s.code),['R0200','R0096','R0180','R0097']);
  assert.equal(NB.length,18561);
  assert.equal(SB.length,18599);
  const north=plan(NB,0,{flush:true});
  assert.equal(north.next.code,'R0181');
  assert.equal(north.after.at,5049);
  assert.equal(km(north.extra),'2.55 km');
  const south=plan(SB,0,{flush:true});
  assert.equal(south.next.at,13376);
  assert.equal(south.after.code,'R0180');
  assert.equal(km(south.extra),'3.15 km');
});
test('exact exit, just passed, final stop and route boundary',()=>{
  assert.equal(plan(NB,3280).next.ahead,0);
  assert.equal(plan(NB,3281).next.ahead,1513);
  assert.equal(plan(NB,11860).extra,null);
  assert.equal(plan(NB,17026).next,undefined);
  assert.equal(plan(SB,SB.length).remaining,0);
  assert.throws(()=>plan(SB,SB.length+1));
  assert.throws(()=>plan(NB,-1));
});
test('combined requirements do not invent a match',()=>{
  assert.equal(plan(NB,0,{trucks:true,flush:true,direct:true}).count,0);
  assert.equal(plan(SB,0,{trucks:true,flush:true,direct:true}).next.code,'R0097');
  assert.equal(plan(NB,0,{ordinary:true}).count,2);
  assert.equal(plan(NB,0,{tables:true}).next.code,'R0096');
  const uncertain=structuredClone(NB);
  uncertain.stops[0].wheelchair=null;
  assert.equal(plan(uncertain,0,{wheelchair:true}).next.code,'R0181');
});
