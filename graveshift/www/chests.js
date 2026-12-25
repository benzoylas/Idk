'use strict';
// More chests: in the shop, lying around the map, and an opening animation.
const gearBox=(n,cost,r,o,extra)=>Object.assign({n,cost,r,o},extra);
BOXES.length=0;BOXES.push(
 gearBox('Cardboard Box',100,0,[90,10]),gearBox('Crate',300,0,[70,25,5]),gearBox('Toolbox',600,1,[45,40,13,2]),gearBox('Locker',1200,2,[20,40,30,9,1]),
 gearBox('Gun Safe',2500,3,[0,30,45,20,5]),gearBox('Vault',4000,4,[0,15,45,30,9,1]),gearBox('Golden Vault',10000,4,[0,0,25,45,24,6]),
 gearBox('Mythic Cache',30000,5,[0,0,0,30,40,25,5]),gearBox('Ancient Relic',90000,6,[0,0,0,0,35,40,22,3]),gearBox('Celestial Chest',300000,7,[0,0,0,0,0,35,45,20]),
 gearBox('Mystery Box',2000,3,[40,25,15,8,6,3,2,1]),...Object.keys(SLOTS).map(s=>gearBox(`${SLOTS[s]} Box`,1500,2,[10,40,32,14,4],{slot:s})));
// chests found during a run: [name, sprite, upgrades]
const CHESTS={wood:{n:'Wooden Chest',c:0,up:1,w:40},silver:{n:'Silver Chest',c:2,up:2,w:24},gold:{n:'Golden Chest',c:4,up:3,w:12},diamond:{n:'Diamond Chest',c:6,up:5,w:3},
 weapon:{n:'Weapon Crate',c:5,up:2,w:8,only:['w','evo','mod']},perk:{n:'Lucky Locker',c:3,up:3,w:6,only:['perk']},stat:{n:'Gym Bag',c:1,up:4,w:6,only:['stat']},
 coin:{n:'Cash Box',c:4,up:0,w:6,coins:400},heal:{n:'First Aid Box',c:1,up:1,w:5,heal:true},cursed:{n:'Cursed Chest',c:5,up:6,w:4,cursed:true},celestial:{n:'Celestial Chest',c:7,up:10,w:1}};
const rollChest=()=>{const luck=G?pk('keymaster'):0,list=Object.entries(CHESTS).map(([k,c])=>[k,c.w*(c.up>=3?1+.5*luck:1)]);let x=Math.random()*list.reduce((a,b)=>a+b[1],0);for(const[k,w]of list)if((x-=w)<0)return k;return'wood'};
const dropChest=(tier,x=G.x+60,y=G.y)=>G.items.push({k:'chest',tier,x,y,v:1});

runChest=function(){
  state='pause';Snd.fx('lvl');G.chests++;const tier=G.chestTier||rollChest(),C=CHESTS[tier],got=[];
  let n=C.up;if(n&&Math.random()<.12*pk('bonus'))n++;if(Math.random()<.08*pk('chestluck'))n+=2;
  for(let i=0;i<n;i++){const pool=C.only&&allCards().filter(o=>C.only.includes(o.t)&&canTake(o));let o=pool&&pool.length?pick(pool):options(1)[0];if(o.t==='stat'&&o.r==null)o={t:'stat',k:o.k,r:rollRar()};got.push(o);apply(o)}
  if(C.coins)G.coins+=C.coins;if(C.heal)G.hp=stat().max;if(C.cursed){addElite();addElite();addWave()}
  if(cheats.autochest){num(G.x,G.y-40,C.n,'#ffd75e');state='play';return}
  const box=icon(SPR.chest[C.c]);box.className='opening';
  screen(el('h2','',C.n),box,C.coins&&el('h2','',`+${C.coins} coins`),C.heal&&el('p','','Health restored'),C.cursed&&el('p','','Something heard that...'),
    ...got.map((o,i)=>{const c=cardFor(o);c.style.animationDelay=(.55+i*.12)+'s';return c}),el('button','big','Grab it',resume));
};
const updateChest=update;
update=function(dt){
  // remember which chest was touched, then scatter new ones around the map
  for(const i of G.items)if(i.k==='chest'){i.tier=i.tier||rollChest();if(Math.hypot(i.x-G.x,i.y-G.y)<34)G.chestTier=i.tier}
  updateChest(dt);if(!G||state==='over'||cheats.nospawn||cheats.noevents)return;
  G.nextChest=G.nextChest??25;if(G.t>G.nextChest){G.nextChest=G.t+34-5*pk('hoarder');const a=rand(0,6.283),tier=rollChest();dropChest(tier,G.x+Math.cos(a)*230,G.y+Math.sin(a)*230);FX.say(CHESTS[tier].n.toUpperCase(),'A chest landed nearby','#ffd75e')}
};
function drawChestArrows(){
  for(const i of G.items){if(i.k!=='chest')continue;const dx=i.x-G.x,dy=i.y-G.y;if(Math.abs(dx)<W/2/Z-20&&Math.abs(dy)<H/2/Z-20)continue;
    const k=Math.min((W/2-24)/Math.abs(dx||1),(H/2-90)/Math.abs(dy||1)),x=W/2+dx*k,y=H/2+dy*k;ctx.drawImage(SPR.chest[CHESTS[i.tier||'wood'].c],x-15,y-15,30,30)}
}
