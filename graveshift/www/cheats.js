'use strict';
// The mod menu: a registry of controls, plus the engine hooks that make them work.
const REG=[],CATS=['★','Player','Combat','Weapons','Abilities','Enemies','Spawner','Bosses','World','Loot','Upgrades','Gear','Account','Stats','Visuals','Chaos','Auto','Pets','Presets'];
const slow={};
const T=(cat,id,label,desc='')=>{cheats[id]??=false;REG.push({type:'t',cat,id,label,desc})};
const S=(cat,id,label,min,max,step,def,unit='×')=>{cheats[id]??=def;REG.push({type:'s',cat,id,label,min,max,step,def,unit})};
const A=(cat,label,fn,run=true)=>REG.push({type:'a',cat,id:cat+':'+label,label,fn,run});
const N=(cat,label,get,set,run=false)=>REG.push({type:'n',cat,id:cat+':'+label,label,get,set,run});
const hpNow=()=>CHAPTERS[G.ch].hp*(1+G.t/110);
const bosses=()=>G.foes.filter(f=>f.boss),living=()=>G.foes.filter(f=>!f.dead);
const nuke=list=>{for(const f of list)if(!f.last)kill(f)};
const around=(n,type,r=190)=>{for(let i=0;i<n;i++){const f=addFoe(type,hpNow()),a=i/n*6.283+rand(0,.3);f.x=G.x+Math.cos(a)*(r+rand(-20,60));f.y=G.y+Math.sin(a)*(r+rand(-20,60))}};
const spill=(k,n,spread=110)=>{for(let i=0;i<n;i++)G.items.push({k,x:G.x+rand(-spread,spread),y:G.y+rand(-spread,spread),v:k==='gem'?10:1})};

// ---- Player ----
T('Player','god','God mode');T('Player','onehit','One-hit kill');T('Player','nocd','No cooldowns');T('Player','vacuum','Auto-collect everything');T('Player','fast','Super speed');
T('Player','lockhp','HP always full');T('Player','invis','Invisible to zombies','They wander instead of chasing');T('Player','reflect','Reflect damage');T('Player','revive','Endless revives');
S('Player','speed','Move speed',.25,5,.25,1);S('Player','hpx','Max HP',.1,50,.1,1);S('Player','regx','Regeneration per second',0,200,5,0,'+');S('Player','magx','Pickup range',0,3000,50,0,'+');
S('Player','armorx','Damage taken',0,3,.1,1);S('Player','size','Hero size',.3,6,.1,1);
// ---- Combat ----
S('Combat','dmg','Damage',.1,100,.1,1);S('Combat','area','Attack size',.25,6,.25,1);S('Combat','cool','Cooldown',.05,3,.05,1);S('Combat','durx','Shot speed and duration',.25,4,.25,1);
S('Combat','extra','Extra projectiles',0,30,1,0,'+');S('Combat','piercex','Extra pierce',0,100,1,0,'+');S('Combat','critx','Crit chance',0,100,5,0,'+%');S('Combat','critdx','Crit damage',0,50,1,0,'+');
S('Combat','kbx','Knockback',0,15,.5,1);S('Combat','petx','Pet damage',1,100,1,1);
T('Combat','hitboom','Explosive hits');T('Combat','hitchain','Chain lightning on hit');T('Combat','hitburn','All hits burn');T('Combat','hitchill','All hits freeze');T('Combat','hitleech','All hits heal you');
T('Combat','homing','Homing projectiles');T('Combat','ricochet','Bouncing projectiles');T('Combat','nuketouch','Touching kills zombies');T('Combat','boss1','Bosses die in one hit');
// ---- Weapons: a set of controls for every weapon ----
cheats.wd??={};cheats.off??={};
for(const k in WEAPONS){const n=WEAPONS[k].n,give=()=>G.w[k]=G.w[k]||{l:1,evo:false,t:0};
  A('Weapons',`${n}: give`,give);A('Weapons',`${n}: max level`,()=>give().l=5);A('Weapons',`${n}: evolve`,()=>Object.assign(give(),{l:5,evo:true}));
  A('Weapons',`${n}: all mods`,()=>{give();G.mods[k]=Object.fromEntries(Object.entries(MODS).map(([m,v])=>[m,v.max]))});
  A('Weapons',`${n}: remove`,()=>{delete G.w[k];delete G.mods[k]});
  REG.push({type:'s',cat:'Weapons',id:'wd.'+k,label:`${n}: damage`,min:0,max:50,step:.5,def:1,unit:'×',bag:'wd',key:k});
  REG.push({type:'t',cat:'Weapons',id:'off.'+k,label:`${n}: hold fire`,bag:'off',key:k,desc:''});}
// ---- Abilities ----
for(const k in ABIL){const n=ABIL[k].n;A('Abilities',`${n}: unlock and max`,()=>G.abil[k]=5);A('Abilities',`${n}: use now`,()=>ABIL[k].use(G.abil[k]||5,(G.s||stat()).dmg));A('Abilities',`${n}: remove`,()=>delete G.abil[k]);T('Abilities','auto_'+k,`${n}: use automatically`)}
S('Abilities','ablx','Ability damage',1,100,1,1);A('Abilities','Reset ability cooldowns',()=>G.acd={});
// ---- Enemies ----
S('Enemies','ehp','Enemy HP',.05,50,.05,1);S('Enemies','espd','Enemy speed',0,5,.1,1);S('Enemies','edmg','Enemy damage',0,10,.25,1);S('Enemies','esize','Enemy size',.3,4,.1,1);
T('Enemies','freeze','Freeze enemies');T('Enemies','flee','Enemies run away');T('Enemies','clump','Enemies pile together');T('Enemies','nobullets','No enemy bullets');T('Enemies','allelite','Every enemy is elite-sized');
A('Enemies','Kill all',()=>nuke(living()));A('Enemies','Delete all (no drops)',()=>{G.foes=[];G.bossUp=null});A('Enemies','Halve all HP',()=>living().forEach(f=>f.hp/=2));A('Enemies','Freeze for 10s',()=>G.freeze=10);
A('Enemies','Set everything on fire',()=>living().forEach(f=>{f.burn=G.t+10;f.bdps=f.max/8}));A('Enemies','Blow them away',()=>living().forEach(f=>{const a=Math.atan2(f.y-G.y,f.x-G.x);f.x+=Math.cos(a)*400;f.y+=Math.sin(a)*400}));
// ---- Spawner ----
cheats.ban??={};
for(const k in FOES){const n=k[0].toUpperCase()+k.slice(1);for(const c of[1,10,100])A('Spawner',`${n} ×${c}`,()=>around(c,k));REG.push({type:'t',cat:'Spawner',id:'ban.'+k,label:`${n}: never spawns`,bag:'ban',key:k,desc:''})}
A('Spawner','Elite',addElite);A('Spawner','10 elites',()=>{for(let i=0;i<10;i++)addElite()});A('Spawner','Vending machine',addCart);A('Spawner','5 vending machines',()=>{for(let i=0;i<5;i++)addCart()});
A('Spawner','Surround wave',addWave);A('Spawner','Shrine',addShrine);A('Spawner','1 of everything',()=>Object.keys(FOES).forEach(k=>around(1,k)));A('Spawner','Zombie apocalypse (400)',()=>{for(const k in FOES)around(45,k,320)});
// ---- Bosses ----
CHAPTERS.forEach((c,i)=>{A('Bosses',`Spawn ${c.boss}`,()=>{addBoss(0,false);G.bossUp.type='boss'+i});A('Bosses',`Spawn 3 × ${c.boss}`,()=>{for(let j=0;j<3;j++){addBoss(0,false);G.bossUp.type='boss'+i;G.bossUp.x+=(j-1)*130}})});
A('Bosses','Kill all bosses',()=>nuke(bosses()));A('Bosses','Boss to 1 HP',()=>bosses().forEach(f=>f.hp=1));A('Bosses','Heal bosses',()=>bosses().forEach(f=>f.hp=f.max));
T('Bosses','noboss','No scheduled bosses');T('Bosses','tinyboss','Tiny bosses');
// ---- World ----
S('World','time','Game speed',.1,10,.1,1);S('World','rate','Spawn rate',0,30,.5,1);S('World','capx','Max enemies on screen',20,600,20,220,'');
T('World','nospawn','Stop all spawns');T('World','noevents','No surprise events');
N('World','Run time (seconds)',()=>G.t|0,v=>{G.t=v},true);
for(const m of[.5,1,3,5])A('World',`Skip ${m} min`,()=>G.t+=m*60);A('World','Rewind 1 min',()=>G.t=Math.max(0,G.t-60));A('World','Jump to final boss',()=>{G.t=479;G.boss=2});
CHAPTERS.forEach((c,i)=>A('World',`Teleport to ${c.n}`,()=>{G.ch=i;tiles[i]=tiles[i]||ground(i);FX.decals=[]}));
A('World','Toggle endless this run',()=>G.endless=!G.endless);DIFF.forEach((d,i)=>A('World',`Difficulty: ${d.n}`,()=>G.diff=i));
A('World','Win run now',()=>cheatExit(()=>endRun(true)));A('World','Lose run now',()=>cheatExit(()=>endRun(false)));A('World','Restart run',()=>cheatExit(newRun));
// ---- Loot ----
for(const[k,n]of Object.entries({chest:'Chests',coin:'Coins',heart:'Hearts',magnet:'Magnets',bomb:'Bombs',gem:'Big gems'}))for(const c of[1,10,100]){if(k==='chest'&&c===100)continue;A('Loot',`${n} ×${c}`,()=>spill(k,c,c>10?260:110))}
S('Loot','xpx','XP gain',0,100,1,1);S('Loot','coinx','Coin gain',0,100,1,1);S('Loot','luckx','Card rarity luck',0,100,5,0,'+');
T('Loot','goldrain','Coins rain from the sky');T('Loot','chestrain','Chests rain from the sky');T('Loot','killchest','Rare chest from any kill');
// ---- Upgrades ----
T('Upgrades','auto','Auto-pick level ups');T('Upgrades','infreroll','Endless rerolls');
for(const n of[1,5,10,50,100])A('Upgrades',`+${n} level${n>1?'s':''}`,()=>{G.level+=n;G.pending+=Math.min(n,10)});
N('Upgrades','Level',()=>G.level,v=>G.level=Math.max(1,v),true);N('Upgrades','Rerolls',()=>G.rerolls,v=>G.rerolls=v,true);N('Upgrades','Weapon slots',()=>G.slots,v=>G.slots=v,true);
for(const n of[3,4,5,6,8])A('Upgrades',`${n} cards per level up`,()=>G.choices=n);
A('Upgrades','All weapons',()=>{G.slots=99;for(const k in WEAPONS)G.w[k]=G.w[k]||{l:5,evo:false,t:0}});A('Upgrades','Evolve all owned',()=>{for(const k in G.w)Object.assign(G.w[k],{l:5,evo:true})});
A('Upgrades','All passives',()=>{for(const k in PASSIVES)G.p[k]=5});A('Upgrades','All perks',()=>{for(const k in PERKS)if(k!=='reroll'&&k!=='banker')G.perks[k]=PERKS[k][2]});
A('Upgrades','MAX EVERYTHING',()=>{G.slots=99;G.pending=0;for(const k in WEAPONS){G.w[k]={l:5,evo:true,t:0};G.mods[k]=Object.fromEntries(Object.entries(MODS).map(([m,v])=>[m,v.max]))}for(const k in PASSIVES)G.p[k]=5;for(const k in PERKS)if(k!=='reroll'&&k!=='banker')G.perks[k]=PERKS[k][2];for(const k in ABIL)G.abil[k]=5;G.hp=stat().max});
A('Upgrades','Reset all upgrades',()=>{const k=HEROES[save.hero].w;Object.assign(G,{w:{[k]:{l:1,evo:false,t:0}},p:{},mods:{},perks:{},stats:{},abil:{dash:1},drops:[],slots:6,choices:3,level:1,xp:0})});
for(const o of allCards())if(o.t==='perk'||o.t==='p'||(o.t==='stat'&&o.r===4)){const n=o.t==='perk'?'Perk: '+PERKS[o.k][0]:o.t==='p'?'Passive: '+PASSIVES[o.k].n:'Mythic stat: '+STATS[o.k][0];A('Upgrades',n,()=>apply(o))}
// ---- Gear ----
A('Gear','Open the Chest Menu',()=>chestMenu(),false);T('Gear','free','Free shop');
for(const s in SLOTS)RAR.forEach((r,i)=>A('Gear',`${r} ${SLOTS[s]}`,()=>addGear(s,i),false));
BOXES.forEach((b,i)=>{for(const n of[1,10,100])A('Gear',`Open ${b.n} ×${n}`,()=>{for(let j=0;j<n;j++)addGear(b.slot||pick(Object.keys(SLOTS)),roll(b.o))},false)});
A('Gear','Full Mythic set',()=>Object.keys(SLOTS).forEach(s=>addGear(s,5)),false);A('Gear','Merge everything',merge,false);A('Gear','Delete all gear',()=>{save.gear=[];save.worn={}},false);
// ---- Account ----
N('Account','Coins',()=>Math.floor(save.coins),v=>save.coins=v);
for(const n of[1e3,1e5,1e7,1e9])A('Account',`+${n.toLocaleString()} coins`,()=>save.coins+=n,false);
for(const k in TALENTS)N('Account',`Talent: ${TALENTS[k][0]}`,()=>save.talents[k]||0,v=>save.talents[k]=v);
A('Account','Max all talents',()=>Object.keys(TALENTS).forEach(k=>save.talents[k]=20),false);A('Account','Reset talents',()=>save.talents={},false);
A('Account','Unlock all chapters',()=>save.unlocked=2,false);A('Account','Lock chapters',()=>{save.unlocked=save.chapter=0},false);A('Account','Unlock all pets',()=>save.pets=Object.keys(PETS),false);
A('Account','Claim every award',()=>{for(const a of AWARDS)if(!save.claimed.includes(a.id)){save.claimed.push(a.id);save.coins+=a.pay}},false);A('Account','Reset awards',()=>save.claimed=[],false);
A('Account','Reset daily paycheck',()=>save.daily=0,false);A('Account','Unlock absolutely everything',()=>{save.coins+=1e9;save.unlocked=2;save.pets=Object.keys(PETS);Object.keys(TALENTS).forEach(k=>save.talents[k]=20);Object.keys(SLOTS).forEach(s=>addGear(s,5))},false);
A('Account','ERASE SAVE',()=>{if(confirm('Erase your save?')){save=Object.assign(fresh(),{cheatData:save.cheatData})}},false);
// ---- Stats ----
for(const[k,n]of Object.entries({kills:'Lifetime kills',runs:'Lifetime runs',bosses:'Bosses beaten',level:'Highest level',combo:'Best combo',time:'Longest shift (s)',chests:'Chests grabbed'}))N('Stats',n,()=>save.life[k],v=>save.life[k]=v);
N('Stats','Best time (s)',()=>save.best,v=>save.best=v);N('Stats','Daily streak',()=>save.streak,v=>save.streak=v);
N('Stats','Kills this run',()=>G.kills,v=>G.kills=v,true);N('Stats','Coins this run',()=>G.coins,v=>G.coins=v,true);N('Stats','HP right now',()=>Math.ceil(G.hp),v=>G.hp=v,true);N('Stats','Combo right now',()=>G.combo,v=>{G.combo=v;G.comboT=10;G.bestCombo=Math.max(G.bestCombo,v)},true);
// ---- Visuals ----
S('Visuals','zoom','Camera zoom',.4,2.5,.1,1);
for(const[id,n]of[['rainbow','Rainbow aura'],['bighead','Big head'],['nonum','Hide damage numbers'],['nohud','Hide the HUD'],['noshake','No screen shake'],['nobanner','No banners'],['noflash','No screen flashes'],['noweather','No weather or darkness'],['noblood','No splats'],['boxes','Show hitboxes'],['fps','Show FPS'],['trail','Ghost trail'],['gray','Black and white'],['neon','Neon colours'],['invert','Inverted colours'],['mirror','Mirror the screen'],['upside','Upside down'],['disco','Disco floor']])T('Visuals',id,n);
// ---- Chaos ----
T('Chaos','meteorrain','Meteor shower');T('Chaos','zaprain','Lightning storm');T('Chaos','holes','Random black holes');T('Chaos','boompoo','You leave mines behind');T('Chaos','fountain','Projectile fountain');
T('Chaos','taptp','Tap to teleport');T('Chaos','tapboom','Tap to explode');T('Chaos','tapspawn','Tap to spawn zombies');T('Chaos','taphole','Tap to make a black hole');T('Chaos','friendly','Zombies fight each other');
A('Chaos','Screen nuke',()=>{nuke(living());FX.flash=1;FX.flashC='#fff';G.shake=1});A('Chaos','50 meteors',()=>{for(let i=0;i<50;i++)G.drops.push({k:'meteor',x:G.x+rand(-220,220),y:G.y+rand(-380,380),t:.5+i*.05,r:70,dmg:300})});
A('Chaos','Ring of black holes',()=>{for(let i=0;i<6;i++)G.drops.push({k:'hole',x:G.x+Math.cos(i)*170,y:G.y+Math.sin(i)*170,t:6,tick:0,r:110,dmg:40})});A('Chaos','Minefield',()=>{for(let i=0;i<50;i++)G.drops.push({k:'mine',x:G.x+rand(-260,260),y:G.y+rand(-420,420),t:30,r:80,dmg:200})});
A('Chaos','Confetti',()=>{for(let i=0;i<220;i++)G.fx.push({x:G.x,y:G.y,vx:rand(-260,260),vy:rand(-340,240),c:pick(RCOL),t:rand(.6,1.4),r:rand(3,6)})});
// ---- Auto ----
T('Auto','pilot','Autopilot','A bot moves for you until you touch the screen');T('Auto','autoabil','Use all abilities automatically');T('Auto','autochest','Skip chest popups','Upgrades are still applied');T('Auto','autoagain','Restart automatically after a run');T('Auto','keepset','Remember these cheats','Settings stay after closing the app');
// ---- Pets ----
for(const[k,p]of Object.entries(PETS))A('Pets',`Use ${p.n}`,()=>{if(!save.pets.includes(k))save.pets.push(k);save.pet=k},false);
T('Pets','army','All pets at once');
// ---- Presets ----
const defaults=()=>{for(const r of REG){if(r.bag)delete cheats[r.bag][r.key];else if(r.type==='t')cheats[r.id]=false;else if(r.type==='s')cheats[r.id]=r.def}};
const preset=o=>{defaults();Object.assign(cheats,o)};
A('Presets','Everything off',defaults,false);
A('Presets','Unkillable',()=>preset({god:true,lockhp:true,vacuum:true,revive:true}),false);
A('Presets','One-punch',()=>preset({god:true,onehit:true,area:3}),false);
A('Presets','Bullet hell',()=>preset({god:true,extra:20,cool:.25,piercex:30,ricochet:true,rate:8}),false);
A('Presets','Fireworks show',()=>preset({god:true,hitboom:true,hitchain:true,dmg:5,rate:5,rainbow:true}),false);
A('Presets','Speedrun',()=>preset({god:true,time:4,xpx:10,auto:true,vacuum:true}),false);
A('Presets','Watch it play itself',()=>preset({god:true,pilot:true,auto:true,autoabil:true,autochest:true,autoagain:true,vacuum:true}),false);
A('Presets','Giant mode',()=>preset({god:true,size:4,esize:2.5,area:3,zoom:.6}),false);
A('Presets','Nightmare challenge',()=>preset({ehp:5,edmg:3,espd:1.5,rate:4}),false);
for(const i of[1,2,3]){A('Presets',`Save my setup to slot ${i}`,()=>data().slots[i]=JSON.parse(JSON.stringify(cheats)),false);A('Presets',`Load slot ${i}`,()=>{const s=data().slots[i];if(s){defaults();Object.assign(cheats,JSON.parse(JSON.stringify(s)))}},false)}

function data(){return save.cheatData??={fav:['god','dmg','Enemies:Kill all','Upgrades:+5 levels'],slots:{},quick:true}}
if(data().keep)Object.assign(cheats,data().keep);
const cheatStore=()=>{data().keep=cheats.keepset?cheats:null;persist()};

// ---- the menu itself ----
let cheatPrev=null,cheatPage='Player',query='';
function cheatExit(after){const p=cheatPrev;cheatPrev=null;cheatStore();ui.classList.remove('wide');
  if(p){if(p.state==='play')resume();else if(p.state==='menu'){state='menu';home()}else{state=p.state;ui.innerHTML='';ui.append(...p.nodes);ui.classList.toggle('on',p.on)}}
  applyLooks();if(after)after()}
const getv=r=>r.bag?cheats[r.bag][r.key]??r.def??false:cheats[r.id];
const setv=(r,v)=>{if(r.bag)cheats[r.bag][r.key]=v;else cheats[r.id]=v;applyLooks();cheatStore();quickBar()};
const usable=r=>!(r.run&&!G);
function run(r){if(!usable(r)){toast('Start a run first');return}r.fn();if(cheatPrev&&r.id!=='Gear:Open the Chest Menu'){cheatStore();toast('✔ '+r.label)}applyLooks()}
function toast(t){const n=el('div','toast',t);document.body.append(n);setTimeout(()=>n.remove(),900)}
function control(r){
  const fav=data().fav,star=el('button','star'+(fav.includes(r.id)?' lit':''),'★',()=>{const i=fav.indexOf(r.id);i<0?fav.push(r.id):fav.splice(i,1);star.classList.toggle('lit');persist();quickBar()});
  const line=el('div','ctl'+(usable(r)?'':' dim'));
  if(r.type==='t'){const b=el('button','sw'+(getv(r)?' on':''),getv(r)?'ON':'OFF',()=>{setv(r,!getv(r));b.classList.toggle('on');b.textContent=getv(r)?'ON':'OFF'});line.append(el('div','grow',r.label+(r.desc?`<small>${r.desc}</small>`:'')),b,star)}
  else if(r.type==='a'){line.append(el('div','grow',r.label),el('button','sw go','GO',()=>run(r)),star)}
  else if(r.type==='s'){const val=el('b'),show=()=>val.textContent=r.unit.startsWith('+')?'+'+getv(r)+r.unit.slice(1):r.unit+getv(r),i=el('input');Object.assign(i,{type:'range',min:r.min,max:r.max,step:r.step,value:getv(r)});
    i.oninput=()=>{setv(r,+i.value);show()};show();const g=el('div','grow');g.append(el('div','',r.label+' '),i);g.firstChild.append(val);
    line.append(g,el('button','sw','↺',()=>{setv(r,r.def);i.value=r.def;show()}),star)}
  else{const i=el('input');i.type='number';i.inputMode='numeric';if(usable(r))i.value=r.get();else i.disabled=true;
    const set=()=>{const v=Math.max(0,Math.min(1e12,Math.floor(+i.value||0)));r.set(v);i.value=v;cheatStore();toast('✔ '+r.label)};line.append(el('div','grow',r.label),i,el('button','sw go','SET',()=>usable(r)&&set()),star)}
  return line;
}
function cheatMenu(){
  if(!cheatPrev){cheatPrev={state,nodes:[...ui.childNodes],on:ui.classList.contains('on')};state='cheat'}
  state='cheat';document.body.classList.remove('menu');
  const list=el('div'),head=el('div','chead'),search=el('input'),tabs=el('div','tabs');
  search.type='search';search.placeholder=`Search ${REG.length} cheats…`;search.value=query;
  const fill=()=>{list.innerHTML='';const q=query.trim().toLowerCase();
    let items=q?REG.filter(r=>(r.label+' '+r.cat).toLowerCase().includes(q)):cheatPage==='★'?REG.filter(r=>data().fav.includes(r.id)):REG.filter(r=>r.cat===cheatPage);
    if(!q&&cheatPage==='★'){const b=el('button','big '+(data().quick?'green':''),`Quick buttons during runs: ${data().quick?'ON':'OFF'}`,()=>{data().quick=!data().quick;persist();fill();quickBar()});list.append(b,el('p','','Tap ★ on any cheat to pin it here and on screen.'))}
    if(!G&&items.some(r=>r.run))list.append(el('button','big','Start a run to use the greyed-out cheats',()=>cheatExit(()=>{newRun();cheatMenu()})));
    list.append(...items.slice(0,q?80:999).map(control));if(!items.length)list.append(el('p','','Nothing found.'))};
  search.oninput=()=>{query=search.value;fill()};
  for(const c of CATS)tabs.append(el('button',c===cheatPage?'green':'',c,()=>{cheatPage=c;query='';cheatMenu();ui.scrollTop=0}));
  head.append(row(el('b','ctitle',`MOD MENU · ${REG.length}`),el('button','red','Close ✕',()=>cheatExit())),search,tabs);
  screen(head,list);ui.classList.add('wide');fill();tabs.querySelector('.green')?.scrollIntoView({inline:'center',block:'nearest'});quickBar();
}
// pinned cheats as floating buttons
const qbar=el('div');qbar.id='quick';document.body.append(qbar);
function quickBar(){
  qbar.innerHTML='';if(state!=='play'||!data().quick)return;
  for(const id of data().fav.slice(0,6)){const r=REG.find(x=>x.id===id);if(!r||r.type==='n'||!usable(r))continue;
    const b=el('button',r.type==='t'&&getv(r)?'on':'',r.label,()=>{if(r.type==='t')setv(r,!getv(r));else if(r.type==='a')run(r);else{const v=getv(r)+Math.max(r.step,(r.max-r.min)/10);setv(r,v>r.max?r.def:Math.round(v*100)/100);toast(`${r.label} ${getv(r)}`)}quickBar()});qbar.append(b)}
}

// ---- engine hooks ----
function applyLooks(){const f=[cheats.gray&&'grayscale(1)',cheats.neon&&'saturate(2.6) contrast(1.25)',cheats.invert&&'invert(1)'].filter(Boolean).join(' ');cvs.style.filter=f;cvs.style.transform=`scale(${cheats.mirror?-1:1},${cheats.upside?-1:1})`;Z=Math.min(W,H)/440*cheats.zoom}
addEventListener('resize',applyLooks);
const statBase=stat;
stat=function(){const s=statBase();s.dur*=cheats.durx;s.max*=cheats.hpx;s.regen+=cheats.regx;s.mag+=cheats.magx;s.xp*=cheats.xpx;s.crit+=cheats.critx/100;s.critdmg+=cheats.critdx;s.pierce+=cheats.piercex;return s};
let chaining=false;
const hitBase=hit;
hit=function(f,d,knock=4,dot){
  if(f.dead)return;const src=CUR&&CUR.src;d*=cheats.wd[src]??1;if(src==='pet')d*=cheats.petx;if(cheats.boss1&&f.boss)d=f.hp*3;if(d<=0)return;
  const x=f.x,y=f.y;hitBase(f,d,knock*cheats.kbx,dot);
  if(dot||chaining)return;chaining=true;
  if(cheats.hitburn){f.burn=G.t+3;f.bdps=Math.max(f.bdps||0,d*.4)}if(cheats.hitchill)f.chill=G.t+2;if(cheats.hitleech)G.hp+=.5;
  if(cheats.hitboom&&Math.random()<.25)aoe(x,y,60,o=>hitBase(o,d*.6,8));
  if(cheats.hitboom&&Math.random()<.25)ring(x,y,60,'#ffb02e',.2);
  if(cheats.hitchain&&Math.random()<.3){const o=near(x,y,200,new Set([f]));if(o){G.fx.push({bolt:[[x,y],[o.x,o.y]],t:.12});hitBase(o,d*.7,0)}}
  chaining=false;
};
const killCheat=kill;kill=function(f){killCheat(f);if(cheats.killchest&&Math.random()<.02)G.items.push({k:'chest',x:f.x,y:f.y,v:1})};
const hurtCheat=hurt;
hurt=function(d){if(cheats.invis)return;if(cheats.reflect)aoe(G.x,G.y,60,f=>hit(f,d*20,30));if(cheats.revive&&G.revived)G.revived=0;hurtCheat(d*cheats.edmg*cheats.armorx);};
const endCheat=endRun;
endRun=function(won){if(cheats.revive&&!won&&G&&G.hp<=0){G.hp=stat().max;G.invuln=2;return}endCheat(won);quickBar();if(cheats.autoagain&&state==='over')setTimeout(()=>state==='over'&&newRun(),1800)};
const foeCheat=addFoe;
addFoe=function(type,hs){
  if(cheats.ban[type]){const ok=Object.keys(FOES).filter(k=>!cheats.ban[k]);if(!ok.length)return{x:0,y:0,r:1,spd:0,hp:1};type=pick(ok)}
  const f=foeCheat(type,hs*cheats.ehp);f.spd*=cheats.espd;f.scale=cheats.esize*(cheats.allelite?1.6:1);f.r*=f.scale;return f};
const bossCheat=addBoss;
addBoss=function(i,last){bossCheat(i,last);const f=G.bossUp;f.hp*=cheats.ehp;f.max=f.maxhp=f.hp;f.spd*=cheats.espd;if(cheats.tinyboss){f.scale=.4;f.r*=.4}};
const chestCheat=runChest;
runChest=function(){if(!cheats.autochest)return chestCheat();G.chests++;const o=options(1)[0];apply(o);num(G.x,G.y-40,'CHEST','#ffd75e')};
const sayBase=FX.say.bind(FX);FX.say=(...a)=>{if(!cheats.nobanner)sayBase(...a)};
const screenFx=FX.screen.bind(FX);FX.screen=()=>{if(cheats.noweather){if(FX.flash>0&&!cheats.noflash){ctx.globalAlpha=Math.min(.55,FX.flash);ctx.fillStyle=FX.flashC;ctx.fillRect(0,0,W,H);ctx.globalAlpha=1}}else screenFx()};
const underFx=FX.under.bind(FX);FX.under=()=>{if(cheats.noblood)FX.decals=[];underFx();
  if(cheats.disco){const c=96;for(let x=Math.floor((G.x-W/2/Z)/c)*c;x<G.x+W/2/Z;x+=c)for(let y=Math.floor((G.y-H/2/Z)/c)*c;y<G.y+H/2/Z;y+=c){ctx.fillStyle=`hsla(${((x+y)/c*47+G.t*180)%360},90%,55%,.28)`;ctx.fillRect(x,y,c-3,c-3)}}};
const extrasDraw=drawWorldExtras;
drawWorldExtras=function(){
  extrasDraw();
  if(cheats.trail&&G.trail)G.trail.forEach(([x,y,f],i)=>{ctx.globalAlpha=i/G.trail.length*.45;sprite(SPR.heroes[save.hero][0],x,y,52*cheats.size,f<0);ctx.globalAlpha=1});
  if(cheats.army){Object.keys(PETS).slice(1).forEach((k,i)=>{const a=G.t*1.4+i*1.571;sprite(SPR.icons[k],G.x+Math.cos(a)*58,G.y+Math.sin(a)*58,28)})}
  if(cheats.boxes){ctx.lineWidth=1.5;ctx.strokeStyle='#ff3';for(const f of G.foes){ctx.beginPath();ctx.arc(f.x,f.y,f.r,0,6.3);ctx.stroke()}ctx.strokeStyle='#3ff';for(const b of G.shots){ctx.beginPath();ctx.arc(b.x,b.y,b.r,0,6.3);ctx.stroke()}ctx.beginPath();ctx.arc(G.x,G.y,12,0,6.3);ctx.stroke()}
};
const hudBase=hud;hud=function(){if(!cheats.nohud)hudBase()};
let fpsT=0,fpsN=0,fps=0;
const drawBase=draw;
draw=function(){Z=Math.min(W,H)/440*cheats.zoom;drawBase();fpsN++;const n=performance.now();if(n-fpsT>500){fps=Math.round(fpsN*1000/(n-fpsT));fpsN=0;fpsT=n}if(cheats.fps)label('FPS '+fps,W/2,74,12,'#63e86a');
  const want=state==='play';if(want!==slow.q){slow.q=want;quickBar()}};
const weaponsBase=weapons;
weapons=function(dt,s){const all=G.w,on={};for(const k in all)if(!cheats.off[k])on[k]=all[k];G.w=on;weaponsBase(dt,s);G.w=all};
const chance=(dt,rate)=>Math.random()<dt*rate;
const updateCheat=update;
update=function(dt){
  if(cheats.pilot&&(!joy||joy.bot)){let x=0,y=0;for(const f of G.foes){const dx=G.x-f.x,dy=G.y-f.y,q=dx*dx+dy*dy;if(q<150*150){x+=dx/(q||1);y+=dy/(q||1)}}const l=Math.hypot(x,y)||1;x/=l;y/=l;
    const i=G.items.find(o=>Math.hypot(o.x-G.x,o.y-G.y)<320);if(i){const q=Math.hypot(i.x-G.x,i.y-G.y)||1;x+=(i.x-G.x)/q*.8;y+=(i.y-G.y)/q*.8}joy={bot:true,id:-1,x:-99,y:-99,dx:x+Math.cos(G.t*.7)*.5,dy:y+Math.sin(G.t*.7)*.5}}
  else if(!cheats.pilot&&joy&&joy.bot)joy=null;
  const coins=G.coins,ch=G.boss;
  if(cheats.noboss)G.boss=3;
  if(cheats.noevents)G.wave=G.elite=G.cart=G.shrine=G.t+60;
  updateCheat(dt);
  if(cheats.noboss&&G)G.boss=ch;
  if(!G||state==='over')return;const s=G.s;
  if(G.coins>coins)G.coins=Math.round(coins+(G.coins-coins)*cheats.coinx);
  if(cheats.lockhp)G.hp=s.max;if(cheats.noshake)G.shake=0;if(cheats.noflash)FX.flash=0;if(cheats.infreroll)G.rerolls=99;
  let over=G.foes.length-Math.max(cheats.capx,400);if(over>0)G.foes=G.foes.filter(f=>f.boss||over--<=0);
  for(const k in ABIL)if((cheats.autoabil||cheats['auto_'+k])&&G.abil[k]&&!(G.acd[k]>0)){ABIL[k].use(G.abil[k],s.dmg*cheats.ablx);G.acd[k]=cheats.nocd?.6:ABIL[k].cd}
  for(const f of G.foes){const dx=f.x-G.x,dy=f.y-G.y,q=Math.hypot(dx,dy)||1,v=f.spd*dt;
    if(cheats.invis||cheats.flee){const back=cheats.flee?2:1;f.x+=dx/q*v*back+(cheats.invis?Math.cos(f.o*.3)*v:0);f.y+=dy/q*v*back+(cheats.invis?Math.sin(f.o*.3)*v:0)}
    if(cheats.clump){f.x+=(G.x+150-f.x)*dt;f.y+=(G.y-150-f.y)*dt}
    if(cheats.nuketouch&&q<f.r+26&&!f.last)kill(f);
    if(cheats.friendly&&!f.boss&&chance(dt,.5)){const o=near(f.x,f.y,60,new Set([f]));if(o)hit(o,o.max*.4,6)}}
  for(const b of G.shots){if(b.enemy){if(cheats.nobullets)b.t=0;continue}
    if(cheats.homing){const f=near(b.x,b.y,300,b.hit);if(f){const v=Math.hypot(b.vx,b.vy),a=Math.atan2(f.y-b.y,f.x-b.x);b.vx=Math.cos(a)*v;b.vy=Math.sin(a)*v;b.rot=a}}
    if(cheats.ricochet){b.bounce=true;if(!b.long){b.long=true;b.t+=2}}}
  if(cheats.meteorrain&&chance(dt,5))G.drops.push({k:'meteor',x:G.x+rand(-220,220),y:G.y+rand(-360,360),t:.6,r:65,dmg:80*s.dmg});
  if(cheats.zaprain&&chance(dt,6)){const f=pick(G.foes);if(f){G.fx.push({bolt:[[f.x+rand(-60,60),f.y-400],[f.x,f.y]],t:.14});hit(f,90*s.dmg,0)}}
  if(cheats.holes&&chance(dt,.35))G.drops.push({k:'hole',x:G.x+rand(-200,200),y:G.y+rand(-320,320),t:3,tick:0,r:120,dmg:20*s.dmg});
  if(cheats.boompoo&&G.moving&&chance(dt,5))G.drops.push({k:'mine',x:G.x,y:G.y,t:8,r:70,dmg:50*s.dmg});
  if(cheats.fountain){G.spin=(G.spin||0)+dt*5;if(chance(dt,30))for(let i=0;i<4;i++)shoot(G.x,G.y,G.spin+i*1.571,330,{k:'bolt',dmg:25*s.dmg,pierce:4})}
  if(cheats.goldrain&&chance(dt,9))spill('coin',1,300);if(cheats.chestrain&&chance(dt,.8))spill('chest',1,260);
  if(cheats.army)for(let i=0;i<4;i++){const a=G.t*1.4+i*1.571;touch(G.x+Math.cos(a)*58,G.y+Math.sin(a)*58,20,(20+G.level*2)*s.dmg*cheats.petx,'army'+i,.4,10)}
  if(cheats.trail){G.trail=G.trail||[];G.trail.push([G.x,G.y,G.face]);if(G.trail.length>14)G.trail.shift()}
};
cvs.addEventListener('pointerdown',e=>{
  if(!G||state!=='play')return;if(joy&&joy.bot)joy=null;
  const x=G.x+(e.clientX-W/2)/Z*(cheats.mirror?-1:1),y=G.y+(e.clientY-H/2)/Z*(cheats.upside?-1:1);
  if(cheats.taptp){ring(G.x,G.y,40,'#8ff0ff');G.x=x;G.y=y;ring(x,y,60,'#8ff0ff')}
  if(cheats.tapboom)boom(x,y,110,500*(G.s||stat()).dmg);
  if(cheats.tapspawn)for(let i=0;i<8;i++){const f=addFoe(pick(Object.keys(FOES)),hpNow());f.x=x+rand(-40,40);f.y=y+rand(-40,40)}
  if(cheats.taphole)G.drops.push({k:'hole',x,y,t:4,tick:0,r:130,dmg:40*(G.s||stat()).dmg});
});
applyLooks();
$('#cheatBtn').onclick=()=>{Snd.init();if(state==='cheat')cheatExit();else cheatMenu()};
for(const[k,c]of Object.entries(CHESTS)){A('Loot',`Drop ${c.n}`,()=>dropChest(k));A('Loot',`Drop 10 × ${c.n}`,()=>{for(let i=0;i<10;i++)dropChest(k,G.x+rand(-200,200),G.y+rand(-300,300))});A('Loot',`Open ${c.n} now`,()=>{G.chestTier=k;cheatExit(runChest)})}
