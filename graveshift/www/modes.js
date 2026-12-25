'use strict';
// Pets, events, difficulty, endless mode, awards, daily reward and the new home screen.
const PETS={
 none:{n:'No pet',d:'Go it alone',cost:0},
 dog:{n:'Biscuit',d:'Fetches pickups from far away',cost:1500},
 cat:{n:'Mochi',d:'Pounces and scratches zombies',cost:4000},
 bot:{n:'Pip',d:'Heals you every few seconds',cost:8000},
 ember:{n:'Ember',d:'Spits fireballs that burn',cost:15000}};
Object.assign(SPR.icons,{
 none:art(72,g=>{L(g,'#8b93a0',7,[-16,-16,16,16]);L(g,'#8b93a0',7,[16,-16,-16,16])}),
 dog:art(72,g=>{P(g,'#e8a04a',[-22,-6,-20,-30,-6,-16]);P(g,'#e8a04a',[22,-6,20,-30,6,-16]);E(g,0,0,23,20,'#e8a04a');E(g,0,9,15,12,'#fff');E(g,-9,-4,3.5,4.5,INK);E(g,9,-4,3.5,4.5,INK);E(g,0,5,5,4,INK);P(g,'#ff7b90',[-4,12,4,12,0,23])}),
 cat:art(72,g=>{P(g,'#6b7089',[-21,-4,-19,-28,-4,-15]);P(g,'#6b7089',[21,-4,19,-28,4,-15]);E(g,0,2,22,19,'#6b7089');E(g,-9,-1,5,6,'#ffe24a');E(g,9,-1,5,6,'#ffe24a');E(g,-9,-1,1.6,5,INK);E(g,9,-1,1.6,5,INK);P(g,'#ff9ab0',[-4,9,4,9,0,13]);for(const d of[-1,1]){L(g,'#fff',1.5,[d*8,12,d*27,8]);L(g,'#fff',1.5,[d*8,15,d*26,17])}}),
 bot:art(72,g=>{L(g,'#8b93a0',4,[0,-18,0,-28]);E(g,0,-28,5,5,'#ff5a80');R(g,-22,-19,44,38,'#dfe5f2',13);R(g,-16,-12,32,18,'#2b3550',7);E(g,-7,-3,4,4,'#63ffe0');E(g,7,-3,4,4,'#63ffe0');R(g,-3,8,6,8,'#ff5a80',1);R(g,-7,10,14,4,'#ff5a80',1)}),
 ember:art(72,g=>{P(g,'#ff6a2b',[0,-30,16,-8,22,10,12,24,-12,24,-22,10,-14,-10,-7,-4]);E(g,0,9,14,13,'#ffd75e');E(g,-5,7,3,4,INK);E(g,6,7,3,4,INK);L(g,INK,2,[-2,15,0,17,3,15])})});
const FOODCART=art(96,g=>{R(g,-24,-32,48,62,'#3f7fd0',7);R(g,-18,-25,28,38,'#bfe8ff',3);for(let y=-20;y<10;y+=12)for(let x=-14;x<8;x+=10)E(g,x,y,3.5,4,['#ff5a4a','#ffd75e','#63e86a'][(x+y+60)%3]);R(g,13,-22,7,13,'#2b3550',1);R(g,-14,19,28,7,INK,2);R(g,-20,30,9,11,'#2b3550');R(g,11,30,9,11,'#2b3550');E(g,-10,-6,4,5,INK);E(g,6,-6,4,5,INK);E(g,-2,6,5,4,INK)});

const DIFF=[{n:'Normal',hp:1,dmg:1,gold:1,c:'#3f9e4a'},{n:'Hard',hp:1.8,dmg:1.4,gold:2,c:'#e8872b'},{n:'Nightmare',hp:3.5,dmg:2,gold:4,c:'#b33a4a'}];
const AWARDS=[];
for(const[k,name,goals,pay]of[['kills','Zombies cleared',[100,1000,5000,20000,100000],300],['runs','Shifts worked',[1,5,20,50,100],200],['bosses','Bosses beaten',[1,5,15,40,100],600],
  ['level','Highest level',[10,20,35,50,80],400],['combo','Best combo',[25,75,200,500,1000],400],['time','Longest shift (s)',[60,180,300,480,900],400],['chests','Chests grabbed',[1,10,30,75,200],300]])
  goals.forEach((g,i)=>AWARDS.push({id:k+i,k,g,n:`${name}: ${g.toLocaleString()}`,pay:pay*(i+1)*(i+1)}));

const extra=()=>({pet:'none',pets:['none'],diff:0,endless:false,life:{kills:0,runs:0,bosses:0,level:0,combo:0,time:0,chests:0},claimed:[],daily:0,streak:0});
const freshBase=fresh;fresh=()=>Object.assign(freshBase(),extra());
for(const[k,v]of Object.entries(extra()))save[k]??=v;

const newRunBase=newRun;
newRun=function(){newRunBase();FX.reset();Object.assign(G,{combo:0,comboT:0,comboPop:0,bestCombo:0,dmgBy:{},wave:60,elite:45,cart:100,shrine:80,shrines:[],pet:{x:-30,y:20,t:1},bossKills:0,chests:0,endless:save.endless,diff:save.diff});
  FX.say(CHAPTERS[G.ch].n.toUpperCase(),`${DIFF[G.diff].n}${G.endless?' · Endless':' · Survive 8 minutes'}`)};

const killBase=kill;
kill=function(f){
  FX.die(f);G.combo++;G.comboT=2.2;G.bestCombo=Math.max(G.bestCombo,G.combo);
  if(G.combo%50===0){G.comboPop=.2;G.coins+=G.combo/2;FX.say(`${G.combo} COMBO!`,`+${G.combo/2} coins`,'#8ff0ff')}
  if(f.boss){G.bossKills++;FX.flash=.8;FX.flashC='#ffffff';FX.say('BOSS DOWN','Grab the chest','#b6f35a');buzz([60,40,120]);if(G.endless)f.last=false}
  killBase(f);
  if(f.elite){G.items.push({k:'chest',x:f.x,y:f.y,v:1});FX.say('ELITE DOWN','',f.ec)}
  if(f.cart){for(let i=0;i<22;i++)G.items.push({k:i%8?'coin':'heart',x:f.x+rand(-90,90),y:f.y+rand(-90,90),v:1});G.items.push({k:'chest',x:f.x,y:f.y,v:1});FX.say('JACKPOT!','The vending machine burst open')}
};
const hurtBase=hurt;
hurt=function(d){const h=G.hp;hurtBase(d*DIFF[G.diff].dmg);if(G.hp<h){G.combo=0;FX.flash=.35;FX.flashC='#ff1e3c';buzz(40)}};
const foeBase=addFoe;
addFoe=function(type,hs){foeBase(type,hs*DIFF[G.diff].hp);const f=G.foes[G.foes.length-1];f.born=G.t;return f};
const bossBase=addBoss;
addBoss=function(i,last){bossBase(i,last&&!G.endless);const f=G.bossUp;f.hp*=DIFF[G.diff].hp;f.max=f.maxhp=f.hp;f.born=G.t;FX.say(CHAPTERS[G.ch].boss.toUpperCase(),'Boss incoming','#ff5a70');buzz([80,60,80])};
const chestBase=runChest;runChest=function(){G.chests++;chestBase()};
const levelBase=levelUp;levelUp=function(k){if(!k){ring(G.x,G.y,130,'#ffd75e',.4);FX.flash=.25;FX.flashC='#ffe9a0'}levelBase(k)};

const ELITE=[['Raging','#ff4f4f',{spd:1.6}],['Armoured','#9ab8ff',{hp:2.4}],['Giant','#ffb02e',{hp:1.6,r:1.5}]];
function addElite(){
  const f=addFoe(pick(['shambler','runner','nurse','spider','skull']),CHAPTERS[G.ch].hp*(1+G.t/110)*14),[n,c,m]=pick(ELITE);
  f.elite=n;f.ec=c;f.spd*=m.spd||1;f.hp*=m.hp||1;f.max=f.hp;f.scale=1.5*(m.r||1);f.r*=f.scale;f.xp*=8;FX.say(`${n.toUpperCase()} ELITE`,'Drops a chest',c);
}
function addCart(){const f=addFoe('brute',CHAPTERS[G.ch].hp*(1+G.t/110)*3);Object.assign(f,{cart:true,dmg:0,spd:95,r:24,left:14,x:G.x+170,y:G.y-150});FX.say('RUNAWAY VENDING MACHINE','Catch it before it gets away!','#ffd75e')}
function addWave(){const F=['shambler','runner','bat','spider','ghost','skull'],type=F[Math.min(F.length-1,(G.t/75|0))],hs=CHAPTERS[G.ch].hp*(1+G.t/110),R0=Math.min(W,H)/Z*.8;
  for(let i=0;i<34;i++){const f=addFoe(type,hs),a=i/34*6.283;f.x=G.x+Math.cos(a)*R0;f.y=G.y+Math.sin(a)*R0*1.4}FX.say('SURROUNDED!','Break through the ring','#ff9a3b')}
const BUFFS=[['FULL HEAL','#ff5a80',()=>G.hp=stat().max],['RAMPAGE','#ffb02e',()=>G.rage=15],['TREASURE','#ffd75e',()=>{G.coins+=300;G.items.push({k:'chest',x:G.x+50,y:G.y,v:1})}],
 ['VACUUM','#63ffb0',()=>G.items.forEach(o=>{if(o.k!=='chest')o.pull=true})],['LEVEL UP','#8ff0ff',()=>{G.level++;G.pending++}],['DEEP FREEZE','#aef1ff',()=>G.freeze=5]];
function addShrine(){const a=rand(0,6.28),[n,c,fn]=pick(BUFFS);G.shrines.push({x:G.x+Math.cos(a)*170,y:G.y+Math.sin(a)*170,n,c,fn,p:0,t:25});FX.say('SHRINE APPEARED',`Stand in the circle: ${n}`,c)}

const updateBase=update;
update=function(dt){
  updateBase(dt);if(!G||state==='over')return;const s=G.s;FX.tick(dt);G.comboPop-=dt;if((G.comboT-=dt)<0)G.combo=0;
  if(!cheats.nospawn){
    if(G.t>G.wave){G.wave+=85;addWave()}
    if(G.t>G.elite){G.elite+=55;addElite()}
    if(G.t>G.cart){G.cart+=150;addCart()}
    if(G.t>G.shrine){G.shrine+=70;addShrine()}
    if(G.endless&&G.t>BOSS_AT[2]+40&&!G.bossUp&&G.t>(G.nextBoss||600)){G.nextBoss=G.t+120;addBoss(G.bossKills%3,false)}}
  for(const f of G.foes)if(f.cart){const ax=f.x-G.x,ay=f.y-G.y,q=Math.hypot(ax,ay)||1,turn=Math.sin(G.t*2)*.9;
    f.x+=(ax/q*Math.cos(turn)-ay/q*Math.sin(turn))*f.spd*2*dt;f.y+=(ax/q*Math.sin(turn)+ay/q*Math.cos(turn))*f.spd*2*dt;if((f.left-=dt)<0){f.dead=true;FX.say('IT GOT AWAY','','#aab3cc')}}
  for(const h of G.shrines){h.t-=dt;if(Math.hypot(h.x-G.x,h.y-G.y)<48){h.p+=dt/2.5;if(h.p>=1){h.fn();h.t=0;ring(h.x,h.y,220,h.c,.5);FX.say(h.n+'!','',h.c)}}else h.p=Math.max(0,h.p-dt/3)}
  G.shrines=G.shrines.filter(h=>h.t>0);
  const p=G.pet,k=save.pet;if(k!=='none'){p.t-=dt;let tx=G.x-34*G.face,ty=G.y+20,sp=4;
    if(k==='dog'){const o=G.items.find(i=>i.k!=='chest'&&!i.pull&&Math.hypot(i.x-G.x,i.y-G.y)<330);if(o){tx=o.x;ty=o.y;sp=7}for(const i of G.items)if(i.k!=='chest'&&Math.hypot(i.x-p.x,i.y-p.y)<46)i.pull=true}
    if(k==='cat'){const f=near(G.x,G.y,240);if(f){tx=f.x;ty=f.y;sp=8}CUR={src:'pet'};touch(p.x,p.y,22,(14+G.level*1.6)*s.dmg,'cat',.4,10);CUR=null}
    if(k==='bot'&&p.t<0){p.t=6;if(G.hp<s.max){G.hp=Math.min(s.max,G.hp+s.max*.06);num(G.x,G.y-34,'+HP','#63ffb0')}}
    if(k==='ember'&&p.t<0){const f=near(p.x,p.y,360);if(f){p.t=.9;shoot(p.x,p.y,Math.atan2(f.y-p.y,f.x-p.x),330,{k:'flame',dmg:(16+G.level*2)*s.dmg,pierce:3,r:11,t:1.4,fx:{burn:2,src:'pet'}})}}
    p.x+=(tx-p.x)*Math.min(1,dt*sp);p.y+=(ty-p.y)*Math.min(1,dt*sp)}
};
function drawWorldExtras(){
  for(const h of G.shrines){glow(h.x,h.y,80,h.c,.5);ctx.strokeStyle=h.c;ctx.lineWidth=4;ctx.setLineDash([10,8]);ctx.beginPath();ctx.arc(h.x,h.y,48,G.t,G.t+6.283);ctx.stroke();ctx.setLineDash([]);
    ctx.lineWidth=8;ctx.beginPath();ctx.arc(h.x,h.y,38,-1.571,-1.571+h.p*6.283);ctx.stroke();R(ctx,h.x-8,h.y-22,16,34,h.c,6);R(ctx,h.x-15,h.y+9,30,9,'#59606e');label(h.n,h.x,h.y-56,11,h.c)}
  if(save.pet!=='none'){const p=G.pet;shadow(p.x,p.y+12,10);sprite(SPR.icons[save.pet],p.x,p.y+Math.sin(G.t*6)*2,30,p.x>G.x)}
}

// ---- end of run: damage breakdown, lifetime totals ----
const endBase=endRun;
endRun=function(won){
  if(state==='over'||!G)return;
  G.coins=Math.round(G.coins*DIFF[G.diff].gold);const L0=save.life,run=G;
  L0.kills+=run.kills;L0.runs++;L0.bosses+=run.bossKills;L0.level=Math.max(L0.level,run.level);L0.combo=Math.max(L0.combo,run.bestCombo);L0.time=Math.max(L0.time,run.t|0);L0.chests+=run.chests;
  endBase(won);
  const rows=Object.entries(run.dmgBy).sort((a,b)=>b[1]-a[1]).slice(0,7),top=rows[0]?rows[0][1]:1,box=el('div','stats');
  for(const[k,v]of rows){const line=el('div','dline');line.append(icon(SPR.icons[k]||SPR.icons[save.pet]||SPR.icons.perk),el('div','grow',`<div class="dbar" style="width:${Math.max(4,v/top*100)}%"></div>`),el('b','',v>1e6?(v/1e6).toFixed(1)+'M':v>1e3?(v/1e3).toFixed(1)+'k':Math.round(v)));box.append(line)}
  const w=ui.querySelector('.wrap');w.insertBefore(el('p','',`Best combo ${run.bestCombo} · ${DIFF[run.diff].n}`),w.children[3]);w.insertBefore(box,w.children[4]);
};

// ---- menus ----
const NAV=[['Play',()=>home(),'nail'],['Gear',()=>gearScreen(),'vest'],['Chests',()=>shop(),'charm'],['Talents',()=>talents(),'manual'],['Pets',()=>petScreen(),'dog'],['Awards',()=>awards(),'perk']];
let navOn='Play';
const screenBase=screen;
screen=function(...k){screenBase(...k);const menu=state==='menu';document.body.classList.toggle('menu',menu);
  if(menu){const n=el('div','nav');for(const[name,fn,i]of NAV){const b=el('button',name===navOn?'on':'',null,()=>{navOn=name;ui.scrollTop=0;fn()});b.append(icon(SPR.icons[i]),el('span','',name));n.append(b)}ui.querySelector('.wrap').append(n)}};
const ready=()=>AWARDS.filter(a=>!save.claimed.includes(a.id)&&save.life[a.k]>=a.g);
const today=()=>Math.floor((Date.now()-new Date().getTimezoneOffset()*6e4)/864e5);
home=function(){
  state='menu';G=null;navOn='Play';$('#pauseBtn').style.display='none';
  if(!HEROES[save.hero])save.hero=0;const c=save.chapter,D=DIFF[save.diff],n=ready().length;
  const stage=el('div','stage');const h=icon(SPR.heroes[save.hero][0]);h.className='bob';stage.append(h);
  if(save.pet!=='none'){const p=icon(SPR.icons[save.pet]);p.className='bob pet';stage.append(p)}
  const due=save.daily!==today();
  screen(el('h1','','GRAVESHIFT'),el('div','coins',`🪙 ${Math.floor(save.coins).toLocaleString()}`),stage,
    row(...HEROES.map((q,i)=>el('button',i===save.hero?'green':'',q.n,()=>{save.hero=i;home()}))),el('p','',HEROES[save.hero].b),
    row(el('button','','◀',()=>{save.chapter=Math.max(0,c-1);home()}),el('button','blue',`${c+1}. ${CHAPTERS[c].n}`),Object.assign(el('button','','▶',()=>{save.chapter=c+1;home()}),{disabled:c>=save.unlocked||c>=2})),
    row(Object.assign(el('button','',D.n,()=>{save.diff=(save.diff+1)%3;home()}),{style:`background-color:${D.c}`}),el('button',save.endless?'red':'',save.endless?'Mode: Endless':'Mode: Story',()=>{save.endless=!save.endless;home()})),
    el('button','big play','CLOCK IN',newRun),
    due&&el('button','big green','Claim daily paycheck',()=>{save.streak=save.daily===today()-1?save.streak+1:1;save.daily=today();const pay=500*Math.min(7,save.streak);save.coins+=pay;Snd.fx('lvl');home()}),
    n?el('button','big blue',`${n} award${n>1?'s':''} to collect`,()=>{navOn='Awards';awards()}):null,
    row(el('button','',save.muted?'Sound: off':'Sound: on',()=>{Snd.muted=save.muted=!save.muted;home()})));
  persist();
};
function petScreen(){
  screen(el('h2','','Pets'),el('p','',`Coins ${Math.floor(save.coins).toLocaleString()}`),...Object.entries(PETS).map(([k,p])=>{const own=save.pets.includes(k);
    return card(SPR.icons[k],p.n,p.d,()=>{if(!own){if(!pay(p.cost))return;save.pets.push(k)}save.pet=k;persist();petScreen()},save.pet===k?'✔':own?'Use':p.cost.toLocaleString())}));
}
function awards(){
  const list=AWARDS.filter(a=>!save.claimed.includes(a.id)),have=save.claimed.length;
  list.sort((a,b)=>Math.min(1,save.life[b.k]/b.g)-Math.min(1,save.life[a.k]/a.g));
  screen(el('h2','',`Awards ${have}/${AWARDS.length}`),...list.map(a=>{const done=save.life[a.k]>=a.g,b=card(SPR.icons[done?'coin':'perk'],a.n,`<span class="prog"><i style="width:${Math.min(100,save.life[a.k]/a.g*100)}%"></i></span>`,()=>{if(!done)return;save.claimed.push(a.id);save.coins+=a.pay;Snd.fx('gem');persist();awards()},done?'CLAIM '+a.pay.toLocaleString():a.pay.toLocaleString());if(done)b.classList.add('ready');return b}));
}
function eventCheats(act,inRun,need){
  return{Events:()=>!inRun?need():[row(act('Elite',addElite),act('Vending machine',addCart),act('Surround wave',addWave),act('Shrine',addShrine),act('+100 combo',()=>{G.combo+=100;G.comboT=10;G.bestCombo=Math.max(G.bestCombo,G.combo)}))],
    Pets:()=>[row(act('Unlock all pets',()=>save.pets=Object.keys(PETS))),row(...Object.entries(PETS).map(([k,p])=>el('button',save.pet===k?'green':'',p.n,()=>{if(!save.pets.includes(k))save.pets.push(k);save.pet=k;persist();cheatMenu()})))]};
}
home();
