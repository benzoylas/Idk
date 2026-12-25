'use strict';
const ui=$('#ui');
SPR.heroes=HEROES.map(h=>Array.from({length:8},(_,f)=>hero(f/2,h.c,h.hat)));
if(!HEROES[save.hero])save.hero=0;
const abar=$('#abil');let abKey='';
for(const[i,k]of Object.keys(ABIL).entries())addEventListener('keydown',e=>{if(e.key===String(i+1))useAbility(k)});
function syncAbilities(){
  const on=state==='play'&&G;abar.style.display=on?'flex':'none';if(!on)return;
  const keys=Object.keys(ABIL).filter(k=>G.abil[k]),sig=keys.join();
  if(sig!==abKey){abKey=sig;abar.innerHTML='';for(const k of keys){const b=el('button','ab');b.dataset.k=k;b.append(icon(SPR.icons['abil_'+k]),el('span'));b.onpointerdown=e=>{e.preventDefault();e.stopPropagation();useAbility(k)};abar.append(b)}}
  for(const b of abar.children){const t=cheats.nocd?0:G.acd[b.dataset.k]||0;b.classList.toggle('cool',t>0);b.lastChild.textContent=t>0?Math.ceil(t):''}
}
function el(tag,cls,html,fn){const e=document.createElement(tag);if(cls)e.className=cls;if(html!=null)e.innerHTML=html;if(fn)e.onclick=()=>{Snd.init();fn()};return e}
function icon(src){const c=cv(src.width,src.height);c.getContext('2d').drawImage(src,0,0);return c}
function screen(...kids){ui.innerHTML='';const w=el('div','wrap');w.append(...kids.filter(Boolean));ui.append(w);ui.classList.add('on')}
function row(...k){const r=el('div','row');r.append(...k);return r}
function card(img,title,sub,fn,right){const b=el('button','card',null,fn);b.append(icon(img),el('div','grow',`${title}<small>${sub}</small>`));if(right)b.append(el('div','',right));return b}
function cardFor(o,fn){const x=info(o),b=card(SPR.icons[x.i],x.t,x.d,fn);b.style.borderColor=x.c;b.style.background=`linear-gradient(100deg,${x.c}44,#222a45 60%)`;return b}
function resume(){state='play';ui.classList.remove('on');joy=null}

function home(){
  state='menu';G=null;$('#pauseBtn').style.display='none';const c=save.chapter;
  const h=icon(SPR.heroes[save.hero][0]);h.style.cssText='display:block;width:130px;height:130px;margin:auto';
  screen(el('h1','','GRAVESHIFT'),el('p','','Clock in. Survive 8 minutes. Beat the boss.'),h,
    row(...HEROES.map((q,i)=>el('button',i===save.hero?'green':'',q.n,()=>{save.hero=i;home()}))),el('p','',HEROES[save.hero].b),
    el('h2','',`Coins ${save.coins.toLocaleString()}`),
    row(el('button','','◀',()=>{save.chapter=Math.max(0,c-1);home()}),el('button','blue',`${c+1}. ${CHAPTERS[c].n}`),
      Object.assign(el('button','','▶',()=>{save.chapter=c+1;home()}),{disabled:c>=save.unlocked||c>=2})),
    el('button','big','CLOCK IN',newRun),
    el('button','big blue','Gear',gearScreen),el('button','big green','Chest Shop',shop),el('button','big','Talents',talents),
    row(el('button','',save.muted?'Sound: off':'Sound: on',()=>{Snd.muted=save.muted=!save.muted;persist();home()})),
    el('p','',`Best time ${save.best/60|0}:${String(save.best%60|0).padStart(2,'0')}`));
  persist();
}
function talents(){
  screen(el('h2','',`Talents · Coins ${save.coins.toLocaleString()}`),
    ...Object.entries(TALENTS).map(([k,t])=>{const l=save.talents[k]||0,cost=100+l*120;
      const icons={atk:'gloves',hp:'heart',spd:'sneakers',gold:'coin',xp:'manual',regen:'drink',crit:'crit',area:'battery',haste:'timecard',armor:'armor',luck:'luck'};
      return card(SPR.icons[icons[k]],`${t[0]} Lv ${l}/20`,t[1],()=>{if(l<20&&pay(cost)){save.talents[k]=l+1;persist();talents()}},l<20?cost:'MAX')}),
    el('button','big','Back',home));
}
function pay(c){if(cheats.free)return true;if(save.coins<c)return false;save.coins-=c;return true}
const BOXES=[{n:'Crate',cost:300,r:0,o:[70,25,5,0,0,0]},{n:'Locker',cost:1200,r:2,o:[20,40,30,9,1,0]},{n:'Vault',cost:4000,r:4,o:[0,15,45,30,9,1]}];
function roll(odds){let x=Math.random()*odds.reduce((a,b)=>a+b);return odds.findIndex(v=>(x-=v)<0)}
function addGear(slot,r){const it={id:save.id++,slot,r};save.gear.push(it);if(save.gear.length>320)trimGear();if(!save.worn[slot]||save.gear.find(g=>g.id===save.worn[slot]).r<r)save.worn[slot]=it.id;return it}
function tile(it,fn,extra=''){const b=el('button','tile',null,fn);b.style.borderColor=RCOL[it.r];b.append(icon(SPR.icons[it.slot]),el('span','',`${RAR[it.r]}<small>${SLOTS[it.slot]}${extra}</small>`));return b}
function reveal(items,back){
  const g=el('div','grid');g.append(...items.slice(-40).map(it=>tile(it,()=>{})));
  const c=icon(SPR.chest[Math.max(...items.map(i=>i.r))]);c.style.cssText='display:block;width:120px;height:120px;margin:auto';
  Snd.fx('lvl');screen(c,el('h2','',`You got ${items.length} item${items.length>1?'s':''}`),g,el('button','big','Nice',back));
}
function openBox(i,n,free,back){
  const got=[];for(let k=0;k<n;k++){if(!free&&!pay(BOXES[i].cost))break;got.push(addGear(BOXES[i].slot||pick(Object.keys(SLOTS)),roll(BOXES[i].o)))}
  persist();if(got.length)reveal(got,back);
}
function shop(){
  screen(el('h2','',`Chest Shop · Coins ${save.coins.toLocaleString()}`),
    ...BOXES.map((b,i)=>card(SPR.chest[b.r],b.n,b.o.map((v,r)=>v?`<span style="color:${RCOL[r]}">${RAR[r]} ${v}%</span>`:'').filter(Boolean).join(' · '),()=>openBox(i,1,false,shop),b.cost)),
    el('p','','Coins are earned in game only. No real money.'),el('button','big','Back',home));
}
function gearScreen(){
  const m=meta(),g=el('div','grid');
  const sorted=save.gear.slice().sort((a,b)=>b.r-a.r).slice(0,80);
  g.append(...sorted.map(it=>tile(it,()=>{save.worn[it.slot]=it.id;persist();gearScreen()},save.worn[it.slot]===it.id?' ✔':'')));
  screen(el('h2','','Gear'),el('p','',`Damage ×${m.atk.toFixed(2)} · HP ×${m.hp.toFixed(2)} · Speed ×${m.spd.toFixed(2)} · Coins ×${m.gold.toFixed(2)}`),
    row(el('button','green','Merge 3 of a kind',()=>{merge();persist();gearScreen()}),el('button','blue','Equip best',()=>{equipBest();persist();gearScreen()})),
    sorted.length?g:el('p','','Nothing yet. Open a chest in the shop.'),el('button','big','Back',home));
}
function merge(){
  for(let r=0;r<RAR.length-1;r++)for(const s in SLOTS){
    for(;;){const same=save.gear.filter(g=>g.slot===s&&g.r===r);if(same.length<3)break;
      const ids=new Set(same.slice(0,3).map(g=>g.id)),wasWorn=ids.has(save.worn[s]);save.gear=save.gear.filter(g=>!ids.has(g.id));
      if(wasWorn)delete save.worn[s];addGear(s,r+1)}
  }
}
function levelUp(keep){
  state='pause';if(!keep)Snd.fx('lvl');
  if(cheats.auto){apply(options()[0]);state='play';return}
  const list=options();
  screen(el('h2','',`Level ${G.level}! Pick one`),...list.map(o=>cardFor(o,()=>{apply(o);resume()})),
    row(Object.assign(el('button','blue',`Reroll (${G.rerolls})`,()=>{G.rerolls--;levelUp(true)}),{disabled:G.rerolls<1}),
      el('button','',`Skip (+25 coins)`,()=>{G.coins+=25;resume()})));
}
function runChest(){
  state='pause';Snd.fx('lvl');const j=1+.6*pk('chestluck');
  const n=Math.random()<.08*j?5:Math.random()<.25*j?3:1,list=[el('h2','','Supply chest!')],c=icon(SPR.chest[n>3?5:n>1?4:2]);
  c.style.cssText='display:block;width:130px;height:130px;margin:auto';list.push(c);
  for(let i=0;i<n;i++){const o=options(1)[0];list.push(cardFor(o));apply(o)}
  screen(...list,el('button','big','Grab it',resume));
}
function endRun(won){
  if(state==='over'||!G)return;state='over';$('#pauseBtn').style.display='none';
  const earned=G.coins+Math.round((G.kills*.6+G.t*1.5+(won?800:0))*G.m.gold);
  save.coins+=earned;save.best=Math.max(save.best,G.t|0);if(won)save.unlocked=Math.max(save.unlocked,Math.min(2,G.ch+1));persist();
  screen(el('h1','',won?'SHIFT DONE':'YOU DIED'),el('h2','',`+${earned.toLocaleString()} coins`),
    el('p','',`Level ${G.level} · ${G.kills} kills · ${G.t/60|0}:${String(G.t%60|0).padStart(2,'0')}`),
    el('button','big','Again',newRun),el('button','big blue','Home',home));
}
function pauseScreen(){
  state='pause';const have=[...Object.keys(G.w).map(k=>`${wname(k)} ${G.w[k].l}${Object.entries(G.mods[k]||{}).map(([a,b])=>` · ${MODS[a].n} ${b}`).join('')}`),...Object.keys(G.p).map(k=>`${PASSIVES[k].n} ${G.p[k]}`),...Object.keys(G.perks).map(k=>`${PERKS[k][0]} ${G.perks[k]}`)];
  screen(el('h2','','Paused'),el('p','',have.join('<br>')),el('button','big','Resume',resume),el('button','big red','Quit run',()=>endRun(false)));
}
$('#pauseBtn').onclick=()=>{if(state==='play')pauseScreen()};
document.addEventListener('visibilitychange',()=>{if(document.hidden){if(state==='play')pauseScreen();Snd.ctx&&Snd.ctx.suspend()}else Snd.ctx&&Snd.ctx.resume()});

// ---- chest menu ----
let cheatRar=5;
function chestMenu(){
  const g=el('div','grid');g.append(...Object.keys(SLOTS).map(s=>tile({slot:s,r:cheatRar},()=>{addGear(s,cheatRar);persist();Snd.fx('gem')})));
  screen(el('h2','','Chest Menu'),el('p','','Open any chest for free'),
    ...BOXES.map((b,i)=>{const d=el('div','card');d.style.cssText='padding:8px;border-radius:12px';d.append(icon(SPR.chest[b.r]),el('div','grow',b.n),...[1,10,100].map(n=>el('button','green','×'+n,()=>openBox(i,n,true,chestMenu))));return d}),
    el('h2','','Give any gear (tap to add)'),row(...RAR.map((n,i)=>{const b=el('button','',n+(i===cheatRar?' ✔':''),()=>{cheatRar=i;chestMenu()});b.style.background=RCOL[i];return b})),g,
    el('button','big','Back',cheatMenu));
}
home();
