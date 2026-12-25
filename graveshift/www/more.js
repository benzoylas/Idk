'use strict';
// Second wave of content: weapons, passives, mods, perks, abilities, gear and rarities.
const icn=(k,d)=>SPR.icons[k]=art(72,d);
icn('roller',g=>{R(g,-22,-24,40,18,'#ff5aa8',8);L(g,'#aab3c8',5,[18,-15,26,-15,26,2,2,6,2,14]);R(g,-4,12,12,18,'#8a5a32',3)});
icn('stapler',g=>{R(g,-25,6,50,13,'#2b3550',5);R(g,-23,-13,48,16,'#e8404f',8);E(g,-18,3,6,6,'#aab3c8')});
icn('vac',g=>{E(g,8,8,19,19,'#5ab0e8');E(g,8,8,8,8,'#fff');L(g,'#444c66',9,[-4,-4,-14,-18,-24,-12]);R(g,-31,-14,14,20,'#2b3550',3)});
icn('duck',g=>{E(g,3,9,23,17,'#ffd43b');E(g,-8,-12,15,15,'#ffd43b');P(g,'#ff8a2b',[-20,-12,-32,-7,-19,-3]);E(g,-11,-16,3,4,INK);P(g,'#ffd43b',[20,2,31,-10,27,14])});
icn('plunger',g=>{R(g,-5,-30,10,40,'#b07a48',3);P(g,'#e8404f',[-8,6,8,6,24,26,-24,26]);R(g,-26,22,52,8,'#a82f44',3)});
icn('sprinkler',g=>{R(g,-6,-2,12,28,'#8b93a0',3);E(g,0,26,20,6,'#555e7c');E(g,0,-8,13,9,'#3f9e4a');for(const d of[-1,1]){L(g,'#7fd8ff',5,[d*14,-12,d*24,-22]);E(g,d*28,-26,4,5,'#7fd8ff')}});
icn('bulb',g=>{E(g,0,-7,19,20,'#fff6a8');R(g,-10,9,20,8,'#aab3c8',2);R(g,-8,17,16,9,'#8b93a0',4);L(g,'#e8872b',3,[-7,-4,-2,-12,2,-4,7,-12])});
icn('broom',g=>{g.rotate(-.7);R(g,-4,-32,8,40,'#b07a48',3);P(g,'#e0b12a',[-9,6,9,6,20,30,-20,30]);R(g,-11,4,22,7,'#e8404f',2)});
icn('toes',g=>{P(g,'#8a5a32',[-18,-24,2,-24,4,2,24,8,26,22,-18,22]);R(g,6,6,20,16,'#cfd6e6',7);R(g,-20,20,48,8,'#2b2230',3)});
icn('torch',g=>{g.rotate(.7);R(g,-9,-4,18,34,'#3f7fd0',5);P(g,'#aab3c8',[-9,-4,-16,-18,16,-18,9,-4]);E(g,0,-19,15,6,'#fff6a8')});
icn('belt',g=>{R(g,-29,-8,58,14,'#6b4326',4);R(g,-9,-11,18,20,'#ffd75e',4);R(g,-25,4,14,19,'#8a5a32',4);R(g,11,4,14,19,'#8a5a32',4)});
icn('rubber',g=>{P(g,'#3f9e4a',[-16,-25,6,-25,6,6,24,10,25,24,-16,24]);R(g,-18,-27,26,8,'#2f7a6e',3);R(g,-18,21,45,7,'#22462c',3)});
icn('thermos',g=>{R(g,-13,-18,26,45,'#c94a52',8);R(g,-9,-30,18,13,'#dfe5f2',3);R(g,-13,-2,26,9,'#dfe5f2',1)});
icn('tape',g=>{E(g,0,0,26,26,'#ffd43b');for(let i=0;i<8;i++){g.rotate(.785);P(g,INK,[-4,-25,5,-25,2,-13,-3,-13])}E(g,0,0,11,11,'#8a5a32')});
icn('timecard',g=>{R(g,-18,-27,36,54,'#f4eeda',4);R(g,-18,-27,36,13,'#3f7fd0',3);for(let y=-6;y<22;y+=8)L(g,'#8b93a0',3,[-11,y,11,y])});
icn('piggy',g=>{E(g,0,4,26,19,'#ff9ab0');E(g,20,3,10,9,'#ff7b90');P(g,'#ff7b90',[-6,-12,2,-27,10,-13]);E(g,9,-4,3,3,INK);R(g,-10,-16,14,4,INK,1);R(g,-18,18,8,10,'#ff7b90');R(g,8,18,8,10,'#ff7b90')});
icn('gauntlet',g=>{R(g,-16,-6,32,30,'#8b93a0',8);for(let i=0;i<4;i++)R(g,-16+i*8,-26,8,22,'#c9d0dc',4);R(g,-18,16,36,10,'#555e7c',3)});
icn('pack',g=>{R(g,-22,-20,44,46,'#3f9e4a',14);R(g,-15,2,30,18,'#2f7a6e',6);L(g,'#22462c',6,[-9,-20,-9,-30,9,-30,9,-20])});
icn('mask',g=>{E(g,0,0,25,22,'#dfe5f2');E(g,-10,-5,8,8,'#2b3550');E(g,10,-5,8,8,'#2b3550');R(g,-9,8,18,12,'#8b93a0',5);for(let x=-5;x<7;x+=5)L(g,INK,2,[x,10,x,18])});
icn('watch',g=>{R(g,-10,-31,20,62,'#444c66',6);E(g,0,0,18,18,'#ffd75e');E(g,0,0,13,13,'#fff');L(g,INK,3,[0,-9,0,0,7,4])});
icn('abil_dome',g=>{g.strokeStyle='#fff';g.lineWidth=7;g.beginPath();g.arc(0,8,24,3.14,6.29);g.stroke();R(g,-27,6,54,8,'#8ff0ff',3);E(g,0,0,6,8,'#ffd75e')});
icn('abil_storm',g=>{E(g,-10,-8,15,12,'#fff');E(g,10,-8,17,14,'#fff');P(g,'#ffe24a',[2,-2,-10,16,0,14,-4,30,14,8,3,9,10,-2])});
icn('abil_heal',g=>{R(g,-9,-26,18,52,'#fff',4);R(g,-26,-9,52,18,'#fff',4);R(g,-5,-22,10,44,'#e8404f',2);R(g,-22,-5,44,10,'#e8404f',2)});
icn('abil_nova',g=>{for(let i=0;i<8;i++){g.rotate(.785);P(g,'#e6eefc',[-5,-9,0,-31,5,-9])}E(g,0,0,9,9,'#ffd75e')});

const vol=(w,s,a,n,spread,o)=>{for(let i=0;i<n;i++)shoot(G.x,G.y,a+(i-(n-1)/2)*spread,o.sp*s.dur,Object.assign({fx:CUR},o))};
const aim=(w,range=500)=>{const f=near(G.x,G.y,range);if(!f){w.t=.2;return null}return Math.atan2(f.y-G.y,f.x-G.x)};
const WAVE2={
 roller:{n:'Paint Roller',d:'Leaves burning paint where you walk',evo:'Rainbow Road',need:'rubber',run(w,s,dt,l,E){if(!every(w,s,E?.16:.42-.04*l))return;G.pools.push({x:G.x,y:G.y+10,sx:G.x,sy:G.y,fly:0,t:(E?3.5:1.8+.2*l)*s.dur,r:(E?44:22+3*l)*s.area,dmg:(E?20:5+3*l)*s.dmg,tick:0,fx:CUR,col:E?`hsl(${G.t*200%360},90%,60%)`:'#ff5aa8'})}},
 stapler:{n:'Staple Gun',d:'Short range shotgun blast',evo:'Office Riot',need:'timecard',run(w,s,dt,l,E){if(!every(w,s,E?.5:1.3-.1*l))return;const a=aim(w,330);if(a==null)return;vol(w,s,a,(E?16:4+l)+s.n*2,E?.22:.13,{sp:470,k:'nail',dmg:(E?30:8+4*l)*s.dmg,pierce:(E?3:1)+s.pierce,t:.6})}},
 vac:{n:'Shop Vac',d:'Sucks zombies in and grinds them',evo:'Cyclone Unit',need:'belt',run(w,s,dt,l,E){const r=(E?230:110+16*l)*s.area;w.a=Math.atan2(G.dir[1],G.dir[0]);w.rad=r;w.E=E;
   aoe(G.x,G.y,r,f=>{const a=Math.atan2(f.y-G.y,f.x-G.x);if(E||Math.cos(a-w.a)>.6){if(!f.boss){f.x-=Math.cos(a)*70*dt;f.y-=Math.sin(a)*70*dt}f.vt=(f.vt||0)-dt;if(f.vt<=0){f.vt=.35;hit(f,(E?28:6+4*l)*s.dmg,0)}}})},
   draw(w){if(!w.rad)return;ctx.fillStyle='#8fd8ff22';ctx.beginPath();ctx.moveTo(G.x,G.y);ctx.arc(G.x,G.y,w.rad,w.E?0:w.a-.92,w.E?6.3:w.a+.92);ctx.fill()}},
 duck:{n:'Rubber Ducks',d:'Homing ducks that explode',evo:'Duck Army',need:'piggy',run(w,s,dt,l,E){if(!every(w,s,E?.9:2.1-.15*l))return;vol(w,s,rand(0,6.3),(E?9:1+(l>>1))+s.n,.7,{sp:170,k:'spr',spr:'duck',size:26,home:true,t:4,dmg:(E?60:18+9*l)*s.dmg,boom:(E?80:40+5*l)*s.area})}},
 plunger:{n:'Mega Plunger',d:'Slow, huge and shoves everything',evo:'The Unclogger',need:'toes',run(w,s,dt,l,E){if(!every(w,s,E?1.2:2.6-.2*l))return;const a=aim(w);if(a==null)return;vol(w,s,a,(E?4:1)+s.n,E?1.57:.5,{sp:230,k:'spr',spr:'plunger',size:(E?70:34+5*l)*s.area,spin:9,r:(E?32:16+2*l)*s.area,pierce:1e9,t:2.4,dmg:(E?110:30+16*l)*s.dmg})}},
 sprinkler:{n:'Sprinkler',d:'Sprays in a spinning circle',evo:'Monsoon',need:'thermos',run(w,s,dt,l,E){w.a=(w.a||0)+dt*(E?5:2.6);if(!every(w,s,E?.1:.26-.02*l))return;const n=(E?6:2+(l>3))+s.n;for(let i=0;i<n;i++)shoot(G.x,G.y,w.a+i*6.283/n,300*s.dur,{k:'bolt',dmg:(E?20:6+3*l)*s.dmg,pierce:1+s.pierce,r:6*s.area,t:1,fx:CUR})}},
 bulb:{n:'Bad Bulbs',d:'Random bright explosions',evo:'Light Show',need:'torch',run(w,s,dt,l,E){if(!every(w,s,E?.3:1.5-.12*l))return;const n=(E?3:1)+(s.n>>1);for(let i=0;i<n;i++){const f=pick(G.foes);if(f)G.drops.push({k:'meteor',x:f.x,y:f.y,t:.05+i*.07,r:(E?75:36+5*l)*s.area,dmg:(E?70:20+10*l)*s.dmg,fx:CUR,quiet:true})}}},
 broom:{n:'Push Broom',d:'Sweeping melee arc',evo:'Clean Sweep',need:'tape',run(w,s,dt,l,E){w.swing=(w.swing||0)-dt;if(!every(w,s,E?.45:1.1-.09*l))return;const a=Math.atan2(G.dir[1],G.dir[0]),r=(E?150:75+10*l)*s.area;w.swing=.18;w.a=a;w.rad=r;w.E=E;
   aoe(G.x,G.y,r,f=>{if(E||Math.cos(Math.atan2(f.y-G.y,f.x-G.x)-a)>.15)hit(f,(E?70:20+9*l)*s.dmg,22)})},
   draw(w){if(!(w.swing>0))return;ctx.strokeStyle='#ffe9a0';ctx.lineWidth=18*w.swing/.18;ctx.beginPath();ctx.arc(G.x,G.y,w.rad*.8,w.E?0:w.a-1.4,w.E?6.3:w.a+1.4);ctx.stroke()}}};
Object.assign(NEW,WAVE2);Object.assign(WEAPONS,WAVE2);
Object.assign(PASSIVES,{toes:{n:'Steel Toes',d:'+8% HP, -3% damage taken'},torch:{n:'Flashlight',d:'+4% crit chance, +5% damage'},belt:{n:'Tool Belt',d:'+1 pierce at levels 2 and 4'},
 rubber:{n:'Rubber Boots',d:'+6% move speed, +8% duration'},thermos:{n:'Thermos',d:'+0.6 HP per second, +3% attack speed'},tape:{n:'Hazard Tape',d:'+8% area, +15% knockback'},
 timecard:{n:'Time Card',d:'+8% XP, +3% attack speed'},piggy:{n:'Piggy Bank',d:'+15% coins'}});
Object.assign(MODS,{blast:{n:'Blast',d:'Hits can explode',max:3},arc:{n:'Arc',d:'Hits can zap a second zombie',max:3},reaper:{n:'Reaper',d:'Finish off foes under 8% HP',max:3},
 shove:{n:'Shove',d:'Far more knockback',max:3},slayer:{n:'Slayer',d:'+30% damage to bosses and elites',max:4},gilded:{n:'Gilded',d:'Kills can drop coins',max:3}});

// stat perks: [name, text, max ranks, {stat:amount}]
const SP={
 nightowl:['Night Owl','+10% damage, +4% speed',5,{dmg:.1,spd:.04}],bulk:['Bulk Up','+18% HP, +4% damage',5,{hp:.18,dmg:.04}],nimble:['Nimble','+9% speed',5,{spd:.09}],
 sharp:['Sharpshooter','+6% crit, +10% crit damage',5,{crit:.06,critdmg:.1}],bigger:['Go Big','+12% area',6,{area:.12}],quick:['Quick Hands','+7% attack speed',6,{haste:.07}],
 marathon:['Marathon','+15% duration and shot speed',5,{dur:.15}],leather:['Leather Skin','-6% damage taken',5,{armor:.06}],scholar:['Scholar','+15% XP',5,{xp:.15}],
 pockets:['Deep Pockets','+25% coins',5,{gold:.25}],hoover:['Hoover','+40% pickup range',4,{mag:.4}],snack:['Snack Pack','+2 HP per second',5,{regen:2}],
 reckless:['Reckless','+25% damage, +10% damage taken',4,{dmg:.25,armor:-.1}],careful:['Careful','-12% damage taken, -6% speed',3,{armor:.12,spd:-.06}],
 overclock:['Overclock','+16% attack speed, -8% HP',3,{haste:.16,hp:-.08}],heavy:['Heavy Hitter','+30% damage, -8% attack speed',3,{dmg:.3,haste:-.08}],
 allround:['All-Rounder','+5% to damage, HP, area and speed',8,{dmg:.05,hp:.05,area:.05,spd:.05}],veteran:['Veteran','+8% damage and XP',5,{dmg:.08,xp:.08}],
 twin:['Twin Shot','+1 projectile',2,{n:1}],needle:['Needle Point','+1 pierce',4,{pierce:1}],crowbar:['Crowbar','+25% crit damage',5,{critdmg:.25}],
 lucky7:['Lucky Seven','+7% crit chance',5,{crit:.07}],mountain:['Mountain','+40% HP, -5% speed',3,{hp:.4,spd:-.05}],featherweight:['Featherweight','+18% speed, -10% HP',3,{spd:.18,hp:-.1}]};
for(const k in SP)PERKS[k]=[SP[k][0],SP[k][1],SP[k][2]];
// behaviour perks, driven by the hooks below
Object.assign(PERKS,{zapkill:['Static Shock','Every 15th kill calls lightning',5],fireworks:['Grand Exit','Every 40th kill blows up the area',3],
 pulse:['Heartbeat','A shockwave every 6 seconds',5],meteors:['Bad Weather','A meteor every few seconds',5],gemshot:['Sharp Gems','Picking up gems can fire shards',4],
 orbitals:['Ghost Orbs','Orbs circle and hurt zombies',6],firetrail:['Hot Feet','Leave fire behind while moving',4],icy:['Cold Snap','Freeze nearby foes now and then',4],
 vampire:['Night Fangs','Heal from a share of your kills',5],thornmail:['Barbed Vest','Damage everything that gets close',5],lasthope:['Last Stand','Under 30% HP: +50% damage',3],
 warmup:['Warm Up','+2% damage for every minute survived',5],collector:['Collector','+2% damage for every different passive',3],arsenal:['Arsenal','+4% damage for every weapon',3],
 hoarder:['Hoarder','Chests spawn more often',4],keymaster:['Key Master','Better chests on the map',4],bonus:['Double Feature','Chests can give an extra upgrade',4],
 cardshark:['Card Shark','Better stat card rarities',3],fourth:['Wider Choice','+1 card when levelling up',2],hourglass:['Borrowed Time','Zombies are 6% slower',4]});
Object.assign(STATS,{dur:['Stamina',.06,'duration'],haste:['Nerves',.025,'attack speed'],regen:['Vigor',.4,'HP per second'],gold:['Fortune',.08,'coins'],luck:['Charm',.08,'card luck'],knock:['Force',.1,'knockback'],boss:['Nerve',.06,'boss damage'],ability:['Willpower',.08,'ability damage']});

const statMore=stat;
stat=function(){
  const s=statMore(),sum={};for(const k in SP){const r=pk(k);if(r)for(const[a,v]of Object.entries(SP[k][3]))sum[a]=(sum[a]||0)+v*r}
  const q=a=>sum[a]||0,tl=k=>save.talents[k]||0;
  s.dmg*=(1+q('dmg')+.05*lv('torch')+(G.hp<(G.maxHp||100)*.3?.5*pk('lasthope'):0)+.02*pk('warmup')*(G.t/60)+.02*pk('collector')*Object.keys(G.p).length+.04*pk('arsenal')*Object.keys(G.w).length);
  s.cd*=1-Math.min(.6,q('haste')+st('haste')+.03*lv('thermos')+.03*lv('timecard')+.015*tl('haste'));
  s.area*=1+q('area')+.08*lv('tape')+.02*tl('area');s.dur*=1+q('dur')+st('dur')+.08*lv('rubber');s.spd*=1+q('spd')+.06*lv('rubber');
  s.max*=Math.max(.3,1+q('hp')+.08*lv('toes'));s.regen+=q('regen')+st('regen')+.6*lv('thermos');s.mag*=1+q('mag');s.xp*=1+q('xp')+.08*lv('timecard');
  s.crit+=q('crit')+.04*lv('torch')+.01*tl('crit');s.critdmg+=q('critdmg');s.n+=q('n');s.pierce+=q('pierce')+(lv('belt')>=2)+(lv('belt')>=4);
  s.armor=Math.min(.75,q('armor')+.03*lv('toes')+.01*tl('armor'));s.gold=1+q('gold')+st('gold')+.15*lv('piggy');return s};
const hitMore=hit;let inProc=false;
hit=function(f,d,knock=4,dot){
  if(f.dead)return;const fx=CUR||{},big=f.boss||f.elite;
  if(big)d*=1+.3*(fx.slayer||0)+st('boss');const x=f.x,y=f.y;
  hitMore(f,d,knock*(1+(fx.shove||0)+.15*lv('tape')+st('knock')),dot);
  if(!f.dead&&!f.boss&&fx.reaper&&f.hp<f.max*.08*fx.reaper){f.hp=0;kill(f)}
  if(f.dead&&fx.gilded&&Math.random()<.04*fx.gilded)G.items.push({k:'coin',x,y,v:1});
  if(dot||inProc)return;inProc=true;
  if(fx.blast&&Math.random()<.06*fx.blast){aoe(x,y,55,o=>hitMore(o,d*.7,10));ring(x,y,55,'#ffb02e',.2)}
  if(fx.arc&&Math.random()<.09*fx.arc){const o=near(x,y,190,new Set([f]));if(o){G.fx.push({bolt:[[x,y],[o.x,o.y]],t:.12});hitMore(o,d*.7,0)}}
  inProc=false};
const hurtMore=hurt;hurt=function(d){hurtMore(d*(1-((G.s&&G.s.armor)||0)))};
const lightning=(f,d)=>{G.fx.push({bolt:[[f.x+rand(-50,50),f.y-380],[f.x,f.y]],t:.15});hit(f,d,0)};
const killMore=kill;
kill=function(f){killMore(f);const n=G.kills,s=G.s||stat();
  if(pk('zapkill')&&n%15===0){const list=G.foes.filter(o=>!o.dead);for(let i=0;i<pk('zapkill')&&list.length;i++)lightning(pick(list),60*s.dmg)}
  if(pk('fireworks')&&n%40===0)G.drops.push({k:'meteor',x:f.x,y:f.y,t:.05,r:110+30*pk('fireworks'),dmg:90*s.dmg});
  if(pk('vampire')&&Math.random()<.03*pk('vampire'))G.hp++};
Object.assign(ABIL,{dome:{n:'Safety Dome',d:'Untouchable for a few seconds',cd:30,use(l){G.invuln=2.5+l*.5;ring(G.x,G.y,90,'#8ff0ff',.5)}},
 storm:{n:'Power Surge',d:'Lightning strikes everything nearby',cd:28,use(l,p){for(const f of G.foes.filter(o=>Math.hypot(o.x-G.x,o.y-G.y)<420).slice(0,20+l*10))lightning(f,(50+40*l)*p);G.shake=.3;Snd.fx('zap')}},
 heal:{n:'First Aid',d:'Restore a chunk of health',cd:45,use(l){G.hp=Math.min(G.maxHp,G.hp+G.maxHp*(.2+.1*l));ring(G.x,G.y,80,'#63ffb0',.5)}},
 nova:{n:'Tool Tornado',d:'Fling tools in every direction',cd:18,use(l,p){const n=20+l*6;for(let i=0;i<n;i++)shoot(G.x,G.y,i*6.283/n,420,{k:'wrench',dmg:(40+25*l)*p,pierce:8,r:14,back:9,t:1.6})}}});
const updateMore=update;
update=function(dt){
  updateMore(dt);if(!G||state==='over')return;const s=G.s;G.choices=Math.max(G.choices,3+pk('fourth'));
  const tick=(k,sec,fn)=>{if(!pk(k))return;G.clock=G.clock||{};G.clock[k]=(G.clock[k]||0)+dt;if(G.clock[k]>=sec){G.clock[k]=0;fn(pk(k))}};
  tick('pulse',6,r=>{ring(G.x,G.y,110+20*r,'#ff9ab0');aoe(G.x,G.y,110+20*r,f=>hit(f,(18+14*r)*s.dmg,26))});
  tick('meteors',4,r=>{for(let i=0;i<r;i++){const f=pick(G.foes);if(f)G.drops.push({k:'meteor',x:f.x,y:f.y,t:.6+i*.1,r:60,dmg:70*s.dmg})}});
  tick('icy',7,r=>aoe(G.x,G.y,120+30*r,f=>f.chill=G.t+1+r*.5));
  tick('firetrail',.3,r=>{if(G.moving)G.pools.push({x:G.x,y:G.y+10,sx:G.x,sy:G.y,fly:0,t:1.2+r*.3,r:18+r*3,dmg:(5+4*r)*s.dmg,tick:0,col:'#ff7a20'})});
  if(pk('orbitals'))for(let i=0;i<pk('orbitals');i++){const a=-G.t*2.2+i*6.283/pk('orbitals');touch(G.x+Math.cos(a)*62,G.y+Math.sin(a)*62,14,(12+G.level)*s.dmg,'orb'+i,.4,8)}
  if(pk('thornmail'))touch(G.x,G.y,45,(8*pk('thornmail'))*s.dmg,'barb',.45,6);
  if(pk('hourglass'))for(const f of G.foes){const dx=G.x-f.x,dy=G.y-f.y,q=Math.hypot(dx,dy)||1,v=f.spd*.06*pk('hourglass')*dt;if(G.freeze<=0&&!f.boss){f.x-=dx/q*v;f.y-=dy/q*v}}
};
// gear: four more slots, two more rarities, five more talents
Object.assign(SLOTS,{gauntlet:'Gauntlet',pack:'Backpack',mask:'Mask',watch:'Watch'});
Object.assign(SLOTSTAT,{gauntlet:['atk',.08],pack:['xp',.08],mask:['hp',.09],watch:['regen',.25]});
RAR.push('Ancient','Celestial');RCOL.push('#2fe0d0','#fff1a8');SPR.chest.push(chestArt(RCOL[6]),chestArt(RCOL[7]));
const GEARMULT=[1,2,3.5,5.5,8,12,18,28];
Object.assign(TALENTS,{crit:['Focus','+1% crit chance',0],area:['Long Arms','+2% area',0],haste:['Reflexes','+1.5% attack speed',0],armor:['Calluses','-1% damage taken',0],luck:['Superstition','+3% card luck',0]});
