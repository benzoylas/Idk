'use strict';
// Extra weapons, mods, perks, stat cards, abilities and heroes.
let CUR=null; // on-hit effects of whatever is dealing damage right now
const ring=(x,y,r,c,t=.3)=>G.fx.push({ring:r,x,y,c,t});
const aoe=(x,y,r,fn)=>{for(const f of G.foes)if(!f.dead&&Math.hypot(f.x-x,f.y-y)<r+f.r)fn(f)};
const every=(w,s,base,dt)=>{if(w.t>0)return false;w.t=base*s.cd;return true};
const touch=(x,y,r,dmg,key,gap=.35,knock=6)=>aoe(x,y,r,f=>{f.cd=f.cd||{};if(!(f.cd[key]>G.t)){f.cd[key]=G.t+gap;hit(f,dmg,knock)}});

// Each new weapon: run(w,stats,dt,level,evolved) and optionally draw(w)
const NEW={
 blades:{n:'Spirit Blades',d:'Swords orbit around you',evo:'Thousand Edge',need:'edge',
  run(w,s,dt,l,E){w.a=(w.a||0)+dt*3.4*s.dur;w.list=[];const n=(E?8:1+l)+s.n;
    for(let ri=0;ri<(E?2:1);ri++){const rad=(ri?155:88)*s.area;for(let i=0;i<n;i++){const a=(ri?-1:1)*w.a+i*6.2832/n,x=G.x+Math.cos(a)*rad,y=G.y+Math.sin(a)*rad;w.list.push([x,y,a]);touch(x,y,20*s.area,(E?40:12+5*l)*s.dmg,'blade',.28)}}},
  draw(w){for(const[x,y,a]of w.list||[])sprite(SPR.icons.blades,x,y,(w.evo?56:42),false,a+1.57)}},
 frost:{n:'Frost Nova',d:'Freezing shockwave',evo:'Absolute Zero',need:'armor',
  run(w,s,dt,l,E){if(!every(w,s,E?2.2:4.2-.25*l))return;const r=(E?260:110+15*l)*s.area;ring(G.x,G.y,r,'#aef1ff',.4);aoe(G.x,G.y,r,f=>{f.chill=G.t+(E?3:1.5);hit(f,(E?60:12+7*l)*s.dmg,8)});Snd.fx('zap')}},
 meteor:{n:'Meteor Call',d:'Rocks fall from the sky',evo:'Skyfall',need:'luck',
  run(w,s,dt,l,E){if(!every(w,s,E?1.6:3.4-.2*l))return;const n=(E?8:1+(l>>1))+s.n;for(let i=0;i<n;i++){const f=pick(G.foes)||{x:G.x+rand(-150,150),y:G.y+rand(-150,150)};
    G.drops.push({k:'meteor',x:f.x+rand(-20,20),y:f.y+rand(-20,20),t:.7+i*.08,r:(E?85:44+5*l)*s.area,dmg:(E?110:35+14*l)*s.dmg,fx:CUR})}}},
 hole:{n:'Black Hole',d:'Drags zombies into a void',evo:'Event Horizon',need:'knock',
  run(w,s,dt,l,E){if(!every(w,s,E?4:7-.4*l))return;const n=(E?2:1)+(s.n>1);for(let i=0;i<n;i++){const f=pick(G.foes);if(!f)return;G.drops.push({k:'hole',x:f.x,y:f.y,t:(E?4:2.2+.2*l)*s.dur,tick:0,r:(E?170:90+10*l)*s.area,dmg:(E?24:5+3*l)*s.dmg,fx:CUR})}}},
 laser:{n:'Exit Sign Laser',d:'Piercing beam',evo:'Prism Array',need:'crit',
  run(w,s,dt,l,E){if(!every(w,s,E?.9:2.3-.15*l))return;const f=near(G.x,G.y,500);if(!f){w.t=.2;return}const n=(E?6:1+(l>3))+s.n,base=Math.atan2(f.y-G.y,f.x-G.x);
    for(let i=0;i<n;i++){const a=base+i*6.2832/n,cx=Math.cos(a),cy=Math.sin(a),len=420,wd=(E?16:8+l)*s.area;
      for(const o of G.foes){const dx=o.x-G.x,dy=o.y-G.y,al=dx*cx+dy*cy;if(al>0&&al<len&&Math.abs(dx*cy-dy*cx)<o.r+wd)hit(o,(E?70:20+9*l)*s.dmg,3)}
      G.fx.push({beam:[G.x,G.y,G.x+cx*len,G.y+cy*len],w:wd,c:E?`hsl(${i*60},90%,65%)`:'#ff5d8f',t:.2})}Snd.fx('zap')}},
 mines:{n:'Wet Floor Mines',d:'Traps that blow up',evo:'Minefield',need:'thorns',
  run(w,s,dt,l,E){if(!every(w,s,E?.6:1.9-.15*l))return;const n=(E?3:1)+(s.n>>1);for(let i=0;i<n;i++)G.drops.push({k:'mine',x:G.x+rand(-40,40)*(n>1),y:G.y+rand(-40,40)*(n>1),t:9*s.dur,r:(E?95:55+6*l)*s.area,dmg:(E?90:30+12*l)*s.dmg,fx:CUR})}},
 flame:{n:'Heat Gun',d:'Cone of fire ahead',evo:'Dragon Breath',need:'vamp',
  run(w,s,dt,l,E){if(!every(w,s,.14))return;const f=near(G.x,G.y,(E?260:150+10*l)*s.area);if(!f)return;const a=Math.atan2(f.y-G.y,f.x-G.x),n=(E?7:2+(l>3))+s.n;
    for(let i=0;i<n;i++)shoot(G.x,G.y,a+rand(-.35,.35)*(E?1.8:1),rand(260,340),{k:'flame',dmg:(E?14:4+2*l)*s.dmg,pierce:3+s.pierce,r:9*s.area,t:(E?.75:.45)*s.dur,fx:CUR})}},
 star:{n:'Trash Lid Toss',d:'Bouncing lids',evo:'Lid Tempest',need:'amount',
  run(w,s,dt,l,E){if(!every(w,s,E?.55:1.7-.12*l))return;const f=near(G.x,G.y,500);if(!f){w.t=.2;return}const n=(E?5:1+(l>2))+s.n;
    for(let i=0;i<n;i++)shoot(G.x,G.y,Math.atan2(f.y-G.y,f.x-G.x)+(i-(n-1)/2)*.3,360*s.dur,{k:'lid',dmg:(E?44:15+7*l)*s.dmg,pierce:(E?12:2+l)+s.pierce,r:13*s.area,bounce:true,t:3,fx:CUR})}}
};
Object.assign(WEAPONS,NEW);
Object.assign(PASSIVES,{
 edge:{n:'Sharpening Stone',d:'+8% crit damage and +3% damage'},armor:{n:'Padding',d:'-7% damage taken'},
 luck:{n:'Lucky Penny',d:'Better card rarities and drops'},knock:{n:'Heavy Mop',d:'+25% knockback'},
 crit:{n:'Glasses',d:'+6% crit chance'},thorns:{n:'Spiked Belt',d:'Hurts zombies that touch you'},
 vamp:{n:'Blood Bag',d:'Heal 1 HP every 12 kills per level'},amount:{n:'Duct Tape',d:'+1 projectile at levels 2 and 5'}});

// 10 mods x every weapon
const MODS={
 power:{n:'Power',d:'+20% damage',max:5},haste:{n:'Haste',d:'-8% cooldown',max:4},size:{n:'Size',d:'+15% area',max:4},
 multi:{n:'Multishot',d:'+1 projectile or strike',max:3},pierce:{n:'Pierce',d:'+2 pierce',max:3},speed:{n:'Velocity',d:'+20% speed and duration',max:3},
 burn:{n:'Ignite',d:'Sets targets on fire',max:3},chill:{n:'Frostbite',d:'Chance to slow targets',max:3},crit:{n:'Deadeye',d:'+10% crit chance',max:3},
 leech:{n:'Siphon',d:'Small chance to heal on hit',max:3}};

// one-off and stacking perks
const PERKS={
 phoenix:['Phoenix','Revive once with half HP',3],boomkill:['Pop!','Kills can explode',5],double:['Double Dip','8% chance of double XP',5],
 greed:['Greed','+20% coins this run',5],giant:['Giant Slayer','+25% damage to bosses and brutes',4],exec:['Finisher','Instantly kill foes under 6% HP',3],
 first:['First Strike','+30% damage to full-HP foes',3],berserk:['Berserk','Up to +40% damage when hurt',3],still:['Stand Ground','+25% damage while still',3],
 run:['Hit and Run','+15% damage while moving',4],glass:['Glass Cannon','+35% damage, -15% max HP',3],tank:['Iron Gut','+30% max HP',5],
 regen:['Second Wind','+1.5 HP per second',5],dodge:['Slippery','7% chance to dodge',5],shield:['Hard Hat Shield','Block one hit every 20s (faster per rank)',4],
 nova:['Panic Button','Getting hit blasts nearby foes',3],gemheal:['Snacking','Gems sometimes heal 1 HP',3],magnetp:['Static Cling','Pull every gem every 45s (faster per rank)',3],
 bosshunt:['Bounty','Bosses drop an extra chest',2],chestluck:['Jackpot','Chests give more often 3 or 5 upgrades',4],cool:['Adrenaline','Abilities recharge 12% faster',5],
 ablpow:['Focus','Abilities hit 30% harder',5],slowaura:['Cold Shoulder','Foes near you are slowed',3],killrush:['Momentum','Kill streaks give move speed',3],
 midas:['Midas','Kills can drop coins',4],bombard:['Demolition','+20% explosion radius',4],reroll:['Second Opinion','+2 rerolls now',9],
 banker:['Interest','+100 coins now',9],overtime:['Overtime','+10% XP',5],frenzy:['Frenzy','-5% all cooldowns',5]};

// stat cards in five rarities
const STATS={dmg:['Muscle',.05,'damage'],cd:['Tempo',.025,'attack speed'],area:['Reach',.05,'area'],spd:['Hustle',.03,'move speed'],
 hp:['Grit',.06,'max HP'],crit:['Aim',.02,'crit chance'],critdmg:['Impact',.08,'crit damage'],mag:['Pull',.1,'pickup range'],xp:['Smarts',.04,'XP'],armor:['Hide',.015,'damage reduction']};
const RMULT=[1,1.6,2.4,3.5,5];

const ABIL={
 dash:{n:'Dash',d:'Burst forward, briefly untouchable',cd:5,use(l,p){G.invuln=.5;const x0=G.x,y0=G.y,dx=G.dir[0],dy=G.dir[1];G.x+=dx*(110+15*l);G.y+=dy*(110+15*l);G.fx.push({beam:[x0,y0,G.x,G.y],w:14,c:'#8ff0ff',t:.25});for(let i=1;i<6;i++)aoe(x0+(G.x-x0)*i/5,y0+(G.y-y0)*i/5,30,f=>hit(f,(20+15*l)*p,10))}},
 bomb:{n:'Mop Bomb',d:'Huge blast around you',cd:22,use(l,p){const r=190+25*l;ring(G.x,G.y,r,'#ffd75e',.45);G.shake=.4;aoe(G.x,G.y,r,f=>hit(f,(80+60*l)*p,30));Snd.fx('boom')}},
 freeze:{n:'Time Stop',d:'Freeze every zombie',cd:35,use(l){G.freeze=2+l*.6;ring(G.x,G.y,400,'#bfe8ff',.5)}},
 rage:{n:'Espresso Rush',d:'Faster attacks and movement',cd:40,use(l){G.rage=4+l}}};

const HEROES=[{n:'Sam',c:'#e8872b',hat:'#3f9e8f',w:'nail',b:'Balanced'},{n:'Robin',c:'#3f7fd0',hat:'#e8404f',w:'blades',b:'Starts with Spirit Blades'},
 {n:'Ash',c:'#7b36b8',hat:'#ffd43b',w:'frost',b:'Starts with Frost Nova'},{n:'Quinn',c:'#3f9e4a',hat:'#444c66',w:'meteor',b:'Starts with Meteor Call'}];

const rk=(o,k)=>o[k]||0;
const pk=k=>rk(G.perks,k);
const st=k=>rk(G.stats,k);
const mod=(w,k)=>rk(G.mods[w]||{},k);
const wname=k=>G.w[k]&&G.w[k].evo?WEAPONS[k].evo:WEAPONS[k].n;

// every card in the game as {t,k,...}
function allCards(){const a=[];for(const k in WEAPONS){a.push({t:'w',k},{t:'evo',k});for(const m in MODS)a.push({t:'mod',k,m})}
  for(const k in PASSIVES)a.push({t:'p',k});for(const k in PERKS)a.push({t:'perk',k});for(const k in ABIL)a.push({t:'abil',k});
  for(const k in STATS)for(let r=0;r<5;r++)a.push({t:'stat',k,r});return a}
function canTake(o){
  const w=G.w[o.k];
  if(o.t==='w')return w?w.l<5:Object.keys(G.w).length<G.slots;
  if(o.t==='evo')return w&&w.l>=5&&!w.evo&&!!G.p[WEAPONS[o.k].need];
  if(o.t==='mod')return w&&mod(o.k,o.m)<MODS[o.m].max;
  if(o.t==='p')return G.p[o.k]?G.p[o.k]<5:Object.keys(G.p).length<G.slots;
  if(o.t==='perk')return pk(o.k)<PERKS[o.k][2];
  if(o.t==='abil')return rk(G.abil,o.k)<5;
  return true;
}
function rollRar(){const luck=1+.25*lv('luck')+st('luck')+.03*(save.talents.luck||0)+.4*pk('cardshark');let x=Math.random();return x<.015*luck?4:x<.06*luck?3:x<.16*luck?2:x<.42*luck?1:0}
function options(n=G.choices){
  const all=allCards().filter(canTake),res=all.filter(o=>o.t==='evo');
  const pool={w:[],p:[],mod:[],perk:[],abil:[],stat:[]};for(const o of all)if(pool[o.t])pool[o.t].push(o);
  const weight={w:26,mod:28,p:16,perk:14,stat:12,abil:7};
  for(let guard=0;res.length<n&&guard<200;guard++){
    let x=Math.random()*103,t='w';for(const k in weight){if((x-=weight[k])<0){t=k;break}}
    let o=pick(pool[t]);if(!o)continue;if(t==='stat')o={t,k:o.k,r:rollRar()};
    if(!res.some(q=>q.t===o.t&&q.k===o.k&&q.m===o.m))res.push(o)}
  return res.slice(0,Math.max(n,1));
}
function apply(o){
  const k=o.k;
  if(o.t==='w'){if(G.w[k])G.w[k].l=Math.min(5,G.w[k].l+1);else G.w[k]={l:1,evo:false,t:0}}
  else if(o.t==='p'){G.p[k]=Math.min(5,lv(k)+1);if(k==='lunchbox')G.hp+=20*G.m.hp}
  else if(o.t==='evo'){G.w[k]=G.w[k]||{l:5,t:0};G.w[k].l=5;G.w[k].evo=true}
  else if(o.t==='mod'){G.mods[k]=G.mods[k]||{};G.mods[k][o.m]=Math.min(MODS[o.m].max,mod(k,o.m)+1)}
  else if(o.t==='perk'){G.perks[k]=pk(k)+1;if(k==='reroll')G.rerolls+=2;if(k==='banker')G.coins+=100;if(k==='shield')G.shieldT=0}
  else if(o.t==='abil')G.abil[k]=Math.min(5,rk(G.abil,k)+1);
  else if(o.t==='stat')G.stats[k]=st(k)+STATS[k][1]*RMULT[o.r];
}
function info(o){
  const NEWTAG='<b style="color:#b6f35a">NEW</b>',up=(n,l)=>`${n} ${l?'Lv '+(l+1):NEWTAG}`;
  if(o.t==='w'){const w=WEAPONS[o.k];return{i:o.k,c:'#4fc36b',t:up(w.n,G.w[o.k]&&G.w[o.k].l),d:`${w.d} · evolves with ${PASSIVES[w.need].n}`}}
  if(o.t==='p'){const p=PASSIVES[o.k];return{i:o.k,c:'#3f9bf0',t:up(p.n,lv(o.k)),d:p.d}}
  if(o.t==='evo')return{i:o.k,c:'#ffd75e',t:'★ '+WEAPONS[o.k].evo,d:'Evolve your '+WEAPONS[o.k].n};
  if(o.t==='mod')return{i:o.k,c:'#b35cf0',t:`${WEAPONS[o.k].n}: ${MODS[o.m].n} ${mod(o.k,o.m)+1}`,d:MODS[o.m].d};
  if(o.t==='perk')return{i:'perk',c:'#f5a623',t:`${PERKS[o.k][0]} ${pk(o.k)?pk(o.k)+1:''}`,d:PERKS[o.k][1]};
  if(o.t==='abil')return{i:'abil_'+o.k,c:'#ff4f6d',t:up(ABIL[o.k].n,G.abil[o.k]),d:'Ability button · '+ABIL[o.k].d};
  const S=STATS[o.k];return{i:'stat',c:RCOL[o.r+(o.r>0?1:0)],t:`${RAR[o.r+(o.r>0?1:0)]} ${S[0]}`,d:o.k==='regen'?`+${Math.round(S[1]*RMULT[o.r]*10)/10} ${S[2]}`:`+${Math.round(S[1]*RMULT[o.r]*1000)/10}% ${S[2]}`};
}
