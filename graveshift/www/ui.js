'use strict';
// Title scene, cards, shop, pause and settings.
let titleT=0;
const walkers=Array.from({length:9},(_,i)=>({k:['shambler','runner','nurse','brute','skull','shambler','runner','slime','ghost'][i],x:Math.random(),y:Math.random(),s:14+Math.random()*16}));
function titleScene(){
  titleT+=1/60;const g=ctx.createLinearGradient(0,0,0,H);g.addColorStop(0,'#1a1440');g.addColorStop(.45,'#3b2260');g.addColorStop(.62,'#6a3560');g.addColorStop(.63,'#181528');g.addColorStop(1,'#0d0b16');ctx.fillStyle=g;ctx.fillRect(0,0,W,H);
  for(let i=0;i<60;i++)E(ctx,hash(i,1)*W,hash(i,2)*H*.45,1.2+hash(i,3),1.2+hash(i,3),`rgba(255,255,255,${.25+.35*Math.sin(titleT*2+i)**2})`);
  glow(W*.78,H*.16,130,'#ffe9b0',.55);E(ctx,W*.78,H*.16,38,38,'#fff1c4');E(ctx,W*.78-10,H*.16-8,8,8,'#e6d6a4');E(ctx,W*.78+13,H*.16+9,6,6,'#e6d6a4');
  const hz=H*.63;for(const[col,base,amp,seed]of[['#2a1c47',hz,110,3],['#1c1533',hz+4,70,8]])for(let x=-10,i=0;x<W+20;i++){const w=34+hash(i,seed)*40,h=28+hash(i,seed+1)*amp;ctx.fillStyle=col;ctx.fillRect(x,base-h,w,h);
    for(let wy=base-h+9;wy<base-8;wy+=15)for(let wx=x+7;wx<x+w-8;wx+=13)if(hash(wx|0,wy|0,seed)>.8){ctx.fillStyle='#ffd75e99';ctx.fillRect(wx,wy,5,7)}x+=w+2}
  for(const z of walkers){const span=W+120,x=((z.x*span+titleT*z.s)%span)-60,y=hz+30+z.y*(H-hz-60),set=SPR.foes[z.k],size=46+z.y*34;shadow(x,y+size*.36,size*.28);ctx.globalAlpha=.55+z.y*.4;sprite(set[(titleT*6+z.x*8|0)%set.length],x,y,size);ctx.globalAlpha=1}
  for(let i=0;i<5;i++){const x=((i*.27+titleT*.012)%1.4-.2)*W;glow(x,hz+40+i*34,150,'#8a6ad0',.1)}
}
const drawRun=draw;draw=function(){if(!G){titleScene();return}drawRun()};

// ---- cards with a tag saying what kind of thing they are ----
const KIND={w:'WEAPON',p:'PASSIVE',mod:'WEAPON MOD',perk:'PERK',abil:'ABILITY',stat:'STAT',evo:'EVOLUTION'};
cardFor=function(o,fn){const x=info(o),b=card(SPR.icons[x.i],x.t,x.d,fn);b.classList.add('pick',o.t);b.style.setProperty('--c',x.c);b.append(el('i','tag',KIND[o.t]||'BONUS'));return b};

shop=function(){
  const tile=(b,i)=>{const best=b.o.length-1,t=el('button','box',null,()=>openBox(i,1,false,shop));t.style.setProperty('--c',RCOL[b.r]);
    t.append(icon(SPR.chest[b.r]),el('span','bn',b.n),el('span','odds',b.o.map((v,r)=>v?`<i style="width:${v}%;background:${RCOL[r]}"></i>`:'').join('')),el('small','',`up to <b style="color:${RCOL[best]}">${RAR[best]}</b>`),
      el('span','price'+(cheats.free||save.coins>=b.cost?'':' no'),`<em></em>${cheats.free?'FREE':b.cost.toLocaleString()}`));return t};
  const grid=el('div','boxes');grid.append(...BOXES.map(tile));
  screen(el('h2','','Chest Shop'),el('div','coins',`<em></em>${Math.floor(save.coins).toLocaleString()}`),grid,el('p','','Coins are earned by playing. No real money.'));
};
const toggle=(label,on,flip,again)=>el('button','opt'+(on?' green':''),`${label}: ${on?'On':'Off'}`,()=>{flip();persist();again()});
pauseScreen=function(){
  state='pause';const grid=el('div','build');
  const add=(img,text,c)=>{const t=el('div','bi');t.style.setProperty('--c',c);t.append(icon(img),el('b','',text));grid.append(t)};
  for(const k in G.w)add(SPR.icons[k],G.w[k].evo?'★':G.w[k].l,G.w[k].evo?'#ffd75e':'#4fc36b');for(const k in G.p)add(SPR.icons[k],G.p[k],'#3f9bf0');for(const k in G.abil)add(SPR.icons['abil_'+k],G.abil[k],'#ff4f6d');
  const perks=Object.keys(G.perks).map(k=>`${PERKS[k][0]} ×${G.perks[k]}`).join(' · ');
  screen(el('h2','','Paused'),el('p','',`Level ${G.level} · ${G.kills.toLocaleString()} kills · ${DIFF[G.diff].n}`),grid,perks&&el('p','perks',perks),
    el('button','big green','Resume',resume),
    row(toggle('Sound',!save.muted,()=>Snd.muted=save.muted=!save.muted,pauseScreen),toggle('Numbers',!save.nonum,()=>save.nonum=!save.nonum,pauseScreen),toggle('Shake',!save.noshake,()=>save.noshake=!save.noshake,pauseScreen),toggle('Fancy effects',!save.lite,()=>{save.lite=!save.lite;PERF.lite=save.lite;resize()},pauseScreen)),
    el('button','big red','Quit run',()=>endRun(false)));
  ui.dataset.screen='paused';
};
const screenUi=screen;screen=function(...k){delete ui.dataset.screen;screenUi(...k);document.body.classList.toggle('title',state==='menu'&&!G)};
const updateUi=update;update=function(dt){updateUi(dt);if(G&&save.noshake)G.shake=0};
function trimGear(){
  if(save.gear.length<=300)return;const worn=new Set(Object.values(save.worn));
  save.gear.sort((a,b)=>worn.has(b.id)-worn.has(a.id)||b.r-a.r);save.gear.length=300;
}
function equipBest(){for(const s in SLOTS){const best=save.gear.filter(g=>g.slot===s).sort((a,b)=>b.r-a.r)[0];if(best)save.worn[s]=best.id;else delete save.worn[s]}}
// Android ignores browser confirm() pop-ups, so ask on screen.
function resetScreen(){
  if(cheatPrev){cheatPrev=null;$('#ui').classList.remove('wide')}
  state='menu';G=null;$('#pauseBtn').style.display='none';
  screen(el('h2','','Reset all progress?'),el('p','','This erases coins, gear, pets, talents, awards, unlocked maps, best times and cheat settings. It cannot be undone.'),
    el('button','big green','No, keep my save',home),
    el('button','big red','Yes, erase everything',()=>{try{localStorage.removeItem('graveshift')}catch(e){}location.reload()}));
}
