'use strict';
const $=s=>document.querySelector(s),cvs=$('#game'),ctx=cvs.getContext('2d');
let W=0,H=0,Z=1;
function resize(){const d=Math.min(devicePixelRatio||1,2);W=innerWidth;H=innerHeight;cvs.width=W*d;cvs.height=H*d;ctx.setTransform(d,0,0,d,0,0);Z=Math.min(W,H)/440}
addEventListener('resize',resize);resize();
const rand=(a,b)=>a+Math.random()*(b-a),pick=a=>a[Math.random()*a.length|0],clamp=(v,a,b)=>v<a?a:v>b?b:v;

const WEAPONS={
 nail:{n:'Nail Gun',d:'Shoots the nearest zombie',evo:'Rivet Storm',need:'gloves'},
 saw:{n:'Orbit Saws',d:'Blades circle around you',evo:'Buzz Halo',need:'drink'},
 bottle:{n:'Cleaner Bottle',d:'Leaves burning puddles',evo:'Toxic Flood',need:'battery'},
 zap:{n:'Jumper Cables',d:'Chain lightning',evo:'Tesla Grid',need:'coil'},
 wrench:{n:'Boomer Wrench',d:'Flies out and comes back',evo:'Wrench Cyclone',need:'sneakers'},
 lamp:{n:'Flood Lamp',d:'Burns everything close',evo:'Daybreak',need:'lunchbox'},
 rocket:{n:'Firework Tube',d:'Exploding rockets',evo:'Grand Finale',need:'magnet'},
 drone:{n:'Buddy Drone',d:'A helper that shoots',evo:'Drone Swarm',need:'manual'}};
const PASSIVES={
 gloves:{n:'Work Gloves',d:'+12% damage'},drink:{n:'Energy Drink',d:'-8% cooldown'},
 battery:{n:'Big Battery',d:'+12% area'},coil:{n:'Copper Coil',d:'+12% shot speed and duration'},
 sneakers:{n:'Sneakers',d:'+10% move speed'},lunchbox:{n:'Lunchbox',d:'+20% max HP and regen'},
 magnet:{n:'Magnet',d:'+35% pickup range'},manual:{n:'Manual',d:'+10% XP'}};
const SLOTS={nail:'Tool',hat:'Hat',vest:'Vest',sneakers:'Boots',ring:'Ring',charm:'Charm'};
const SLOTSTAT={nail:['atk',.10],hat:['hp',.08],vest:['hp',.12],sneakers:['spd',.04],ring:['atk',.07],charm:['gold',.12]};
const TALENTS={atk:['Strength','+5% damage',.05],hp:['Toughness','+7% max HP',.07],spd:['Stamina','+2% speed',.02],
 gold:['Scavenger','+10% coins',.1],xp:['Quick Study','+4% XP',.04],regen:['Coffee','+0.3 HP per second',.3]};
const CHAPTERS=[{n:'Parking Lot',hp:1,boss:'The Head Cook'},{n:'Old Cemetery',hp:1.8,boss:'The Undertaker'},{n:'Night Lab',hp:3,boss:'Patient Zero'}];
const FOES={shambler:{hp:18,spd:44,r:15,dmg:7,xp:1},bat:{hp:11,spd:82,r:12,dmg:5,xp:1},runner:{hp:26,spd:76,r:14,dmg:11,xp:2},
 nurse:{hp:46,spd:50,r:15,dmg:13,xp:3},brute:{hp:190,spd:36,r:26,dmg:22,xp:10}};
const RUN_LEN=480,BOSS_AT=[160,320,480];

const fresh=()=>({coins:500,best:0,chapter:0,unlocked:0,talents:{},gear:[],worn:{},id:1,muted:false});
let save=fresh();
try{Object.assign(save,JSON.parse(localStorage.getItem('graveshift')||'{}'))}catch(e){}
const persist=()=>{try{localStorage.setItem('graveshift',JSON.stringify(save))}catch(e){}};
Snd.muted=save.muted;
const cheats={god:false,onehit:false,fast:false,vacuum:false,free:false};

function meta(){
  const m={atk:1,hp:1,spd:1,gold:1,xp:1,regen:0};
  for(const k in TALENTS){const l=save.talents[k]||0;m[k]+=l*TALENTS[k][2]}
  for(const s in save.worn){const it=save.gear.find(g=>g.id===save.worn[s]);if(it){const[k,v]=SLOTSTAT[s];m[k]+=v*[1,2,3.5,5.5,8,12][it.r]}}
  return m;
}
let G=null,state='menu',tiles=[null,null,null];
function newRun(){
  const m=meta();
  G={t:0,x:0,y:0,hp:100*m.hp,m,level:1,xp:0,kills:0,coins:0,ch:save.chapter,w:{nail:{l:1,evo:false,t:0}},p:{},
    foes:[],shots:[],pools:[],items:[],fx:[],texts:[],spawn:0,boss:0,bossUp:null,face:1,moving:false,anim:0,hurt:0,shake:0,pending:0,drone:[0,-40]};
  tiles[G.ch]=tiles[G.ch]||ground(G.ch);state='play';
  $('#ui').classList.remove('on');$('#pauseBtn').style.display='block';
}
const lv=k=>G.p[k]||0;
function stat(){return{
  dmg:G.m.atk*(1+.12*lv('gloves')),cd:Math.pow(.92,lv('drink')),area:1+.12*lv('battery'),dur:1+.12*lv('coil'),
  spd:135*G.m.spd*(1+.1*lv('sneakers'))*(cheats.fast?2.4:1),max:100*G.m.hp*(1+.2*lv('lunchbox')),
  regen:G.m.regen+.8*lv('lunchbox'),mag:cheats.vacuum?1e5:60*(1+.35*lv('magnet')),xp:G.m.xp*(1+.1*lv('manual'))}}
const xpNeed=l=>Math.floor(3+l*3+l*l*.2);

// ---- input: drag anywhere to move ----
let joy=null;const keys={};
cvs.addEventListener('pointerdown',e=>{Snd.init();joy={id:e.pointerId,x:e.clientX,y:e.clientY,dx:0,dy:0}});
addEventListener('pointermove',e=>{if(!joy||e.pointerId!==joy.id)return;let dx=e.clientX-joy.x,dy=e.clientY-joy.y;const d=Math.hypot(dx,dy);
  if(d>50){joy.x+=dx*(1-50/d);joy.y+=dy*(1-50/d);dx*=50/d;dy*=50/d}joy.dx=dx/50;joy.dy=dy/50});
const drop=e=>{if(joy&&e.pointerId===joy.id)joy=null};
addEventListener('pointerup',drop);addEventListener('pointercancel',drop);
addEventListener('keydown',e=>keys[e.key]=1);addEventListener('keyup',e=>keys[e.key]=0);

// ---- combat ----
function near(x,y,max=1e9,skip){let b=null,bd=max*max;for(const f of G.foes){if(f.dead||skip&&skip.has(f))continue;const d=(f.x-x)**2+(f.y-y)**2;if(d<bd){bd=d;b=f}}return b}
function num(x,y,v,c){if(G.texts.length<60)G.texts.push({x,y,v,c,t:.6})}
function burst(x,y,c,n=6){for(let i=0;i<n&&G.fx.length<250;i++)G.fx.push({x,y,vx:rand(-90,90),vy:rand(-90,90),c,t:rand(.2,.5),r:rand(2,5)})}
function hit(f,d,knock=4){
  if(f.dead)return;d*=rand(.9,1.1);if(cheats.onehit)d=f.hp;f.hp-=d;f.flash=.08;num(f.x,f.y-f.r,Math.ceil(d),'#fff');Snd.fx('hit');
  if(!f.boss&&knock){const a=Math.atan2(f.y-G.y,f.x-G.x);f.x+=Math.cos(a)*knock;f.y+=Math.sin(a)*knock}
  if(f.hp<=0)kill(f);
}
function gem(x,y,v){if(G.items.length>260){const g=G.items.find(i=>i.k==='gem');if(g){g.v+=v;return}}G.items.push({k:'gem',x,y,v})}
function kill(f){
  f.dead=true;G.kills++;burst(f.x,f.y,'#8fe36a',f.boss?40:5);
  gem(f.x,f.y,f.xp);
  const drop=(k,x=f.x,y=f.y)=>G.items.push({k,x,y,v:1});
  if(f.boss){drop('chest');for(let i=0;i<14;i++)drop('coin',f.x+rand(-60,60),f.y+rand(-60,60));G.bossUp=null;Snd.fx('boom');G.shake=.4;if(f.last)setTimeout(()=>endRun(true),900)}
  else if(f.type==='brute'&&Math.random()<.35)drop('chest');
  else{const r=Math.random();if(r<.05)drop('coin');else if(r<.056)drop('heart');else if(r<.059)drop('magnet');else if(r<.061)drop('bomb')}
}
function hurt(d){if(cheats.god||G.hurt>0||state!=='play')return;G.hp-=d;G.hurt=.5;G.shake=.15;Snd.fx('hurt');if(G.hp<=0){G.hp=0;endRun(false)}}
function boom(x,y,r,d,c='#ffb02e'){for(const f of G.foes)if(Math.hypot(f.x-x,f.y-y)<r+f.r)hit(f,d,12);G.fx.push({ring:r,x,y,c,t:.25});burst(x,y,c,8);Snd.fx('boom')}
function shoot(x,y,a,spd,o){G.shots.push(Object.assign({x,y,vx:Math.cos(a)*spd,vy:Math.sin(a)*spd,t:2,hit:new Set(),pierce:1,r:6,rot:a},o))}

function weapons(dt,s){
  for(const k in G.w){
    const w=G.w[k],l=w.l,E=w.evo;w.t-=dt;
    if(k==='saw'){
      const n=E?8:1+l,rad=(E?100:72)*s.area;w.a=(w.a||0)+dt*(E?4.5:2.8)*s.dur;w.list=[];
      for(let i=0;i<n;i++){const a=w.a+i*6.2832/n,x=G.x+Math.cos(a)*rad,y=G.y+Math.sin(a)*rad;w.list.push([x,y]);
        for(const f of G.foes)if(!(f.saw>G.t)&&Math.hypot(f.x-x,f.y-y)<f.r+15*s.area){f.saw=G.t+.35;hit(f,(E?34:10+4*l)*s.dmg,9)}}
      continue}
    if(k==='lamp'){
      w.rad=(E?135:56+9*l)*s.area;
      if(w.t<=0){w.t=(E?.3:.55)*s.cd;for(const f of G.foes)if(Math.hypot(f.x-G.x,f.y-G.y)<w.rad+f.r)hit(f,(E?22:5+3*l)*s.dmg,E?6:2)}
      continue}
    if(k==='drone'){
      const tx=G.x-34*G.face,ty=G.y-46;G.drone[0]+=(tx-G.drone[0])*Math.min(1,dt*5);G.drone[1]+=(ty-G.drone[1])*Math.min(1,dt*5);
      if(w.t<=0){const n=E?3:1;let any=false;const used=new Set();
        for(let i=0;i<n;i++){const[x,y]=dronePos(i),f=near(x,y,420,used);if(!f)continue;used.add(f);any=true;shoot(x,y,Math.atan2(f.y-y,f.x-x),430*s.dur,{k:'bolt',dmg:(E?30:9+5*l)*s.dmg,pierce:E?3:1})}
        w.t=any?(E?.3:.85-l*.07)*s.cd:.2}
      continue}
    if(w.t>0)continue;
    const f=near(G.x,G.y,520);if(!f){w.t=.2;continue}
    const a=Math.atan2(f.y-G.y,f.x-G.x);
    if(k==='nail'){const n=E?5:1+(l>2)+(l>4);for(let i=0;i<n;i++)shoot(G.x,G.y,a+(i-(n-1)/2)*.14,520*s.dur,{k:'nail',dmg:(E?30:13+4*l)*s.dmg,pierce:E?6:1+(l>3)});w.t=(E?.22:.62-.05*l)*s.cd;Snd.fx('shot')}
    else if(k==='wrench'){const n=E?6:1+(l>1)+(l>3);for(let i=0;i<n;i++)shoot(G.x,G.y,a+i*6.2832/n,390*s.dur,{k:'wrench',dmg:(E?48:18+7*l)*s.dmg,pierce:1e9,r:(E?20:14)*s.area,back:.55,t:4});w.t=(E?1.1:2.2-.15*l)*s.cd}
    else if(k==='bottle'){const n=E?6:1+(l>1)+(l>3);for(let i=0;i<n;i++){const q=near(G.x+rand(-160,160),G.y+rand(-160,160))||f,x=E?G.x+Math.cos(i*1.047+G.t)*110:q.x+rand(-25,25),y=E?G.y+Math.sin(i*1.047+G.t)*110:q.y+rand(-25,25);
        G.pools.push({sx:G.x,sy:G.y,x,y,fly:.45,t:(E?3.5:2+.2*l)*s.dur,r:(E?62:30+5*l)*s.area,dmg:(E?16:5+3*l)*s.dmg,tick:0})}w.t=(E?2.4:3.2-.2*l)*s.cd}
    else if(k==='zap'){const chains=E?9:1+l,bolts=E?3:1,seen=new Set();
      for(let b=0;b<bolts;b++){let x=G.x,y=G.y,q=near(x,y,420,seen);const path=[[x,y]];
        for(let i=0;i<chains&&q;i++){seen.add(q);x=q.x;y=q.y;path.push([x,y]);hit(q,(E?44:14+6*l)*s.dmg,0);q=near(x,y,170*s.area,seen)}
        if(path.length>1)G.fx.push({bolt:path,t:.16})}
      w.t=(E?.9:1.7-.12*l)*s.cd;Snd.fx('zap')}
    else if(k==='rocket'){const n=E?7:1+(l>2)+(l>4);for(let i=0;i<n;i++)shoot(G.x,G.y,a+(i-(n-1)/2)*.6,260*s.dur,{k:'rocket',dmg:(E?55:20+9*l)*s.dmg,boom:(E?78:38+5*l)*s.area,home:true,t:2.5,hue:i});w.t=(E?1.4:2.4-.15*l)*s.cd}
  }
}
function dronePos(i){return i?[G.x+(i===1?48:-48),G.y+20]:G.drone}

// ---- progression ----
function options(){
  const o=[],nw=Object.keys(G.w).length,np=Object.keys(G.p).length;
  for(const k in G.w){const w=G.w[k];if(w.l>=5&&!w.evo&&G.p[WEAPONS[k].need])o.push({t:'evo',k})}
  const evos=o.slice(),rest=[];
  for(const k in WEAPONS){const w=G.w[k];if(w){if(w.l<5)rest.push({t:'w',k})}else if(nw<6)rest.push({t:'w',k})}
  for(const k in PASSIVES){const l=lv(k);if(l){if(l<5)rest.push({t:'p',k})}else if(np<6)rest.push({t:'p',k})}
  rest.sort(()=>Math.random()-.5);
  const res=evos.concat(rest).slice(0,3);
  if(!res.length)res.push({t:'heal',k:'heart'},{t:'gold',k:'coin'});
  return res;
}
function apply(o){
  if(o.t==='w'){if(G.w[o.k])G.w[o.k].l++;else G.w[o.k]={l:1,evo:false,t:0}}
  else if(o.t==='p'){G.p[o.k]=lv(o.k)+1;if(o.k==='lunchbox')G.hp+=20*G.m.hp}
  else if(o.t==='evo')G.w[o.k].evo=true;
  else if(o.t==='heal')G.hp=stat().max;
  else G.coins+=150;
}
function gainXp(v){G.xp+=v;while(G.xp>=xpNeed(G.level)){G.xp-=xpNeed(G.level);G.level++;G.pending++}}

// ---- spawning ----
function addFoe(type,hpScale){
  const a=rand(0,6.283),d=Math.hypot(W,H)/2/Z+40,F=FOES[type];
  G.foes.push({type,x:G.x+Math.cos(a)*d,y:G.y+Math.sin(a)*d,hp:F.hp*hpScale,r:F.r,spd:F.spd*rand(.85,1.15),dmg:F.dmg,xp:F.xp,o:rand(0,4),flash:0});
}
function addBoss(i,last){
  const hp=(1400+i*2600)*CHAPTERS[G.ch].hp;
  G.foes.push({type:'boss'+(last?G.ch:i%3),boss:true,last,x:G.x,y:G.y-Math.min(330,H/2/Z+40),hp,maxhp:hp,r:38,spd:52+i*5,dmg:26,xp:60,o:0,flash:0,atk:3});
  G.bossUp=G.foes[G.foes.length-1];G.shake=.6;Snd.fx('boom');
}
function spawner(dt){
  G.spawn-=dt;const t=G.t,hs=CHAPTERS[G.ch].hp*(1+t/110+(t/240)**3);
  if(G.spawn<=0){
    G.spawn=Math.max(.14,1.15-t/430);const pool=['shambler','shambler'];
    if(t>30)pool.push('bat');if(t>75)pool.push('runner','runner');if(t>150)pool.push('nurse','nurse');
    const n=1+(t/120|0);for(let i=0;i<n&&G.foes.length<220;i++)addFoe(pick(pool),hs);
    if(t>100&&Math.random()<.025)addFoe('brute',hs);
  }
  if(G.boss<3&&t>=BOSS_AT[G.boss]){addBoss(G.boss,G.boss===2);G.boss++}
}

function update(dt){
  G.t+=dt;const s=stat();
  let dx=(keys.ArrowRight||keys.d?1:0)-(keys.ArrowLeft||keys.a?1:0),dy=(keys.ArrowDown||keys.s?1:0)-(keys.ArrowUp||keys.w?1:0);
  if(joy){dx=joy.dx;dy=joy.dy}
  const d=Math.hypot(dx,dy);if(d>1){dx/=d;dy/=d}
  G.x+=dx*s.spd*dt;G.y+=dy*s.spd*dt;G.moving=d>.1;if(Math.abs(dx)>.05)G.face=dx<0?-1:1;
  G.anim+=dt*(G.moving?9:0);G.hurt-=dt;G.shake-=dt;G.hp=Math.min(s.max,G.hp+s.regen*dt);
  spawner(dt);weapons(dt,s);
  const far=Math.hypot(W,H)/Z;
  for(const f of G.foes){
    if(f.dead)continue;f.flash-=dt;f.o+=dt*6;
    let ex=G.x-f.x,ey=G.y-f.y,q=Math.hypot(ex,ey)||1;f.face=ex<0?-1:1;
    let sp=f.spd;
    if(f.boss){f.atk-=dt;if(f.atk<0){f.atk=4;f.dash=(f.dash||0)+1;
        if(f.dash%2){const n=10+G.boss*4;for(let i=0;i<n;i++){const a=i*6.2832/n;shoot(f.x,f.y,a,150,{k:'goo',enemy:true,dmg:14,r:8,t:4})}}else f.charge=.7}
      if(f.charge>0){f.charge-=dt;sp*=4}}
    else if(q>far){f.x=G.x+ex*.9;f.y=G.y+ey*.9}
    f.x+=ex/q*sp*dt;f.y+=ey/q*sp*dt;
    if(q<f.r+12)hurt(f.dmg);
  }
  // cheap separation so the horde doesn't stack on one pixel
  const grid=new Map();
  for(const f of G.foes){const k=(f.x/34|0)+','+(f.y/34|0),o=grid.get(k);
    if(o&&!f.boss){const ax=f.x-o.x,ay=f.y-o.y,q=Math.hypot(ax,ay)||1;if(q<f.r+o.r-6){f.x+=ax/q*40*dt;f.y+=ay/q*40*dt}}grid.set(k,f)}
  for(const b of G.shots){
    b.t-=dt;
    if(b.home){const f=near(b.x,b.y,400);if(f){const want=Math.atan2(f.y-b.y,f.x-b.x);b.rot+=Math.atan2(Math.sin(want-b.rot),Math.cos(want-b.rot))*Math.min(1,dt*6);const v=Math.hypot(b.vx,b.vy);b.vx=Math.cos(b.rot)*v;b.vy=Math.sin(b.rot)*v}}
    if(b.k==='wrench'){b.back-=dt;if(b.back<0){const ax=G.x-b.x,ay=G.y-b.y,q=Math.hypot(ax,ay)||1;b.vx+=ax/q*1400*dt;b.vy+=ay/q*1400*dt;const v=Math.hypot(b.vx,b.vy);if(v>480){b.vx*=480/v;b.vy*=480/v}if(q<24)b.t=0;if(!b.ret){b.ret=true;b.hit.clear()}}}
    b.x+=b.vx*dt;b.y+=b.vy*dt;
    if(b.enemy){if(Math.hypot(b.x-G.x,b.y-G.y)<b.r+10){hurt(b.dmg);b.t=0}continue}
    for(const f of G.foes){if(f.dead||b.hit.has(f)||Math.hypot(f.x-b.x,f.y-b.y)>f.r+b.r)continue;b.hit.add(f);
      if(b.boom){boom(b.x,b.y,b.boom,b.dmg);b.t=0;break}hit(f,b.dmg);if(--b.pierce<=0){b.t=0;break}}
  }
  for(const p of G.pools){if(p.fly>0){p.fly-=dt;continue}p.t-=dt;p.tick-=dt;if(p.tick<=0){p.tick=.4;for(const f of G.foes)if(Math.hypot(f.x-p.x,f.y-p.y)<p.r+f.r*.5)hit(f,p.dmg,0)}}
  for(const i of G.items){
    const q=Math.hypot(G.x-i.x,G.y-i.y);
    if(i.k!=='chest'&&(i.pull||q<s.mag)){i.pull=true;i.v2=(i.v2||220)+900*dt;const m=Math.min(q,i.v2*dt);i.x+=(G.x-i.x)/(q||1)*m;i.y+=(G.y-i.y)/(q||1)*m}
    if(Math.hypot(G.x-i.x,G.y-i.y)<20){i.dead=true;
      if(i.k==='gem'){gainXp(i.v*s.xp);Snd.fx('gem')}
      else if(i.k==='coin'){G.coins+=Math.round(10*G.m.gold);Snd.fx('gem')}
      else if(i.k==='heart'){G.hp=Math.min(s.max,G.hp+s.max*.35);num(G.x,G.y-30,'HEAL','#ff7b90')}
      else if(i.k==='magnet')G.items.forEach(o=>{if(o.k==='gem'||o.k==='coin')o.pull=true})
      else if(i.k==='bomb'){for(const f of G.foes)if(!f.boss&&Math.hypot(f.x-G.x,f.y-G.y)<far/1.6)hit(f,9999);G.fx.push({ring:320,x:G.x,y:G.y,c:'#fff',t:.3});Snd.fx('boom')}
      else if(i.k==='chest')G.chestWaiting=true}
  }
  for(const p of G.fx){p.t-=dt;if(p.vx){p.x+=p.vx*dt;p.y+=p.vy*dt}}
  for(const t of G.texts){t.t-=dt;t.y-=40*dt}
  G.foes=G.foes.filter(f=>!f.dead);G.shots=G.shots.filter(b=>b.t>0);G.pools=G.pools.filter(p=>p.t>0);
  G.items=G.items.filter(i=>!i.dead);G.fx=G.fx.filter(p=>p.t>0);G.texts=G.texts.filter(t=>t.t>0);
  if(state==='play'){if(G.chestWaiting){G.chestWaiting=false;runChest()}else if(G.pending>0){G.pending--;levelUp()}}
}

// ---- drawing ----
function sprite(img,x,y,w,flip,rot){ctx.save();ctx.translate(x,y);if(flip)ctx.scale(-1,1);if(rot)ctx.rotate(rot);ctx.drawImage(img,-w/2,-w/2,w,w);ctx.restore()}
const shadow=(x,y,r)=>E(ctx,x,y,r,r*.4,'#0005');
function draw(){
  ctx.fillStyle='#10131c';ctx.fillRect(0,0,W,H);if(!G)return;
  ctx.save();ctx.translate(W/2,H/2);ctx.scale(Z,Z);
  if(G.shake>0)ctx.translate(rand(-4,4),rand(-4,4));ctx.translate(-G.x,-G.y);
  const tl=tiles[G.ch],vw=W/2/Z+10,vh=H/2/Z+10;
  for(let x=Math.floor((G.x-vw)/512)*512;x<G.x+vw;x+=512)for(let y=Math.floor((G.y-vh)/512)*512;y<G.y+vh;y+=512)ctx.drawImage(tl,x,y,513,513);
  for(const p of G.pools){if(p.fly>0){const k=1-p.fly/.45;sprite(SPR.icons.bottle,p.sx+(p.x-p.sx)*k,p.sy+(p.y-p.sy)*k-Math.sin(k*3.14)*60,26,false,k*7);continue}
    ctx.globalAlpha=Math.min(.6,p.t);E(ctx,p.x,p.y,p.r,p.r*.75,'#56e05c');E(ctx,p.x,p.y,p.r*.65,p.r*.48,'#a8ff8a');
    for(let i=0;i<4;i++)E(ctx,p.x+Math.cos(i*2+G.t*3)*p.r*.5,p.y+Math.sin(i*3+G.t*2)*p.r*.35,4,4,'#eaffd8');ctx.globalAlpha=1}
  const lamp=G.w.lamp;
  if(lamp&&lamp.rad){const g=ctx.createRadialGradient(G.x,G.y,0,G.x,G.y,lamp.rad);g.addColorStop(0,'#fff6a800');g.addColorStop(1,lamp.evo?'#ffd23b66':'#fff6a840');E(ctx,G.x,G.y,lamp.rad,lamp.rad,g);ctx.strokeStyle='#fff6a899';ctx.lineWidth=2;ctx.stroke()}
  for(const i of G.items){const bob=Math.sin(G.t*4+i.x)*2;
    if(i.k==='gem')sprite(SPR.gems[i.v>=10?2:i.v>=3?1:0],i.x,i.y+bob,18);
    else if(i.k==='chest'){shadow(i.x,i.y+16,20);sprite(SPR.chest[4],i.x,i.y+bob,46)}
    else sprite(SPR.icons[i.k],i.x,i.y+bob,i.k==='coin'?18:28)}
  const list=G.foes.concat([{me:true,y:G.y}]).sort((a,b)=>a.y-b.y);
  for(const f of list){
    if(f.me){shadow(G.x,G.y+20,16);if(!(G.hurt>0&&(G.t*20|0)%2))sprite(SPR.hero[G.moving?(G.anim|0)%4:0],G.x,G.y,52,G.face<0);continue}
    const set=SPR.foes[f.type],img=set[(f.o|0)%4],w=img.width*(f.boss?.62:.55);
    shadow(f.x,f.y+w*.38,f.r);if(f.flash>0)ctx.filter='brightness(2.6)';sprite(img,f.x,f.y,w,f.face<0);if(f.flash>0)ctx.filter='none';
  }
  if(G.w.saw&&G.w.saw.list)for(const[x,y]of G.w.saw.list)sprite(SPR.icons.saw,x,y,G.w.saw.evo?44:32,false,G.t*14);
  if(G.w.drone)for(let i=0;i<(G.w.drone.evo?3:1);i++){const[x,y]=dronePos(i);sprite(SPR.icons.drone,x,y+Math.sin(G.t*6+i)*3,30)}
  for(const b of G.shots){
    if(b.k==='nail'){ctx.save();ctx.translate(b.x,b.y);ctx.rotate(b.rot);R(ctx,-10,-3,18,6,INK);R(ctx,-9,-2,16,4,'#e8eefc');R(ctx,-11,-5,4,10,'#ffd75e');ctx.restore()}
    else if(b.k==='wrench')sprite(SPR.icons.wrench,b.x,b.y,b.r*2.6,false,G.t*16);
    else if(b.k==='rocket'){sprite(SPR.icons.rocket,b.x,b.y,30,false,b.rot+.87);burst(b.x,b.y,pick(['#ffd75e','#ff6b9d','#6ff0e8']),1)}
    else{E(ctx,b.x,b.y,b.r+2,b.r+2,INK);E(ctx,b.x,b.y,b.r,b.r,b.enemy?'#d65cff':'#6fe8ff');E(ctx,b.x-2,b.y-2,b.r*.35,b.r*.35,'#fff')}
  }
  for(const p of G.fx){
    if(p.bolt){for(const[c,w]of[['#59b8ff',7],['#fff',2.5]]){ctx.strokeStyle=c;ctx.lineWidth=w;ctx.beginPath();p.bolt.forEach(([x,y],i)=>{if(!i)return ctx.moveTo(x,y);const[a,b]=p.bolt[i-1];ctx.lineTo((a+x)/2+rand(-10,10),(b+y)/2+rand(-10,10));ctx.lineTo(x,y)});ctx.stroke()}}
    else if(p.ring){ctx.strokeStyle=p.c;ctx.lineWidth=20*p.t/.3;ctx.beginPath();ctx.arc(p.x,p.y,p.ring*(1-p.t*2),0,6.3);ctx.stroke()}
    else E(ctx,p.x,p.y,p.r,p.r,p.c)}
  ctx.textAlign='center';ctx.font='800 13px system-ui';ctx.lineWidth=3;ctx.strokeStyle=INK;
  for(const t of G.texts){ctx.strokeText(t.v,t.x,t.y);ctx.fillStyle=t.c;ctx.fillText(t.v,t.x,t.y)}
  ctx.restore();hud();
}
function label(t,x,y,size,c='#fff',al='center'){ctx.font=`800 ${size}px system-ui`;ctx.textAlign=al;ctx.lineWidth=4;ctx.strokeStyle=INK;ctx.lineJoin='round';ctx.strokeText(t,x,y);ctx.fillStyle=c;ctx.fillText(t,x,y)}
function bar(x,y,w,h,f,c){R(ctx,x-2,y-2,w+4,h+4,INK,6);R(ctx,x,y,w,h,'#2a3048',4);if(f>0)R(ctx,x,y,w*clamp(f,0,1),h,c,4)}
function hud(){
  const s=stat();
  bar(8,8,W-16,14,G.xp/xpNeed(G.level),'#4fd8ff');label('LV '+G.level,W-14,20,12,'#fff','right');
  label(`${G.t/60|0}:${String(G.t%60|0).padStart(2,'0')}`,W/2,52,24);
  label('Kills '+G.kills,10,44,13,'#fff','left');label('Coins '+G.coins,10,62,13,'#ffd75e','left');
  bar(W/2-30*Z,H/2+30*Z,60*Z,6,G.hp/s.max,'#ff4f6d');
  let x=8;for(const k in G.w){ctx.drawImage(SPR.icons[k],x,70,30,30);label(G.w[k].evo?'★':G.w[k].l,x+25,101,11,G.w[k].evo?'#ffd75e':'#fff');x+=33}
  x=8;for(const k in G.p){ctx.drawImage(SPR.icons[k],x,106,26,26);label(G.p[k],x+22,133,10);x+=30}
  if(G.bossUp){label(CHAPTERS[G.ch].boss,W/2,156,14,'#ff9aa8');bar(30,164,W-60,10,G.bossUp.hp/G.bossUp.maxhp,'#e8404f')}
  if(joy){ctx.globalAlpha=.35;E(ctx,joy.x,joy.y,50,50,'#fff');ctx.globalAlpha=.8;E(ctx,joy.x+joy.dx*50,joy.y+joy.dy*50,22,22,'#fff');ctx.globalAlpha=1}
}
let last=performance.now();
function loop(now){
  const dt=Math.min(.05,(now-last)/1000);last=now;
  if(state==='play'&&!document.hidden)update(dt);
  draw();requestAnimationFrame(loop);
}
requestAnimationFrame(loop);
