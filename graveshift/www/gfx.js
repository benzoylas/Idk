'use strict';
// Watches the frame rate and trims effects (and resolution) when a phone can't keep up.
const PERF={lite:false,avg:16,prev:0,since:0};
function perfTick(now){const gap=now-PERF.prev;PERF.prev=now;if(state!=='play'||gap>250){PERF.since=now;return}
  PERF.avg+=(gap-PERF.avg)*.05;const want=save.lite||(PERF.lite?PERF.avg>19:PERF.avg>30);
  if(want!==PERF.lite&&(save.lite||now-PERF.since>2500)){PERF.lite=want;PERF.since=now;resize()}}
// Richer floors, lighting, effects and the in-run HUD.
ground=function(i){
  const c=cv(768,768),g=c.getContext('2d');g.scale(1.5,1.5);let n=11+i*97;const r=()=>(n=(n*9301+49297)%233280)/233280;
  // draw near an edge twice so tiles join up without seams
  const wrap=(x,y,fn)=>{for(const dx of[-512,0,512])for(const dy of[-512,0,512])if(x+dx>-70&&x+dx<582&&y+dy>-70&&y+dy<582)fn(x+dx,y+dy)};
  const many=(count,fn)=>{for(let k=0;k<count;k++){const x=r()*512,y=r()*512,a=r(),b=r();wrap(x,y,(X,Y)=>fn(X,Y,a,b,k))}};
  g.fillStyle=['#3a4053','#2a4133','#37324f'][i];g.fillRect(0,0,512,512);
  many(70,(x,y,a)=>{const rad=30+a*50,gr=g.createRadialGradient(x,y,0,x,y,rad);gr.addColorStop(0,a>.5?'#ffffff0d':'#0000001c');gr.addColorStop(1,'#00000000');g.fillStyle=gr;g.fillRect(x-rad,y-rad,rad*2,rad*2)});
  many(2600,(x,y,a)=>{g.fillStyle=a>.5?'#ffffff14':'#00000026';g.fillRect(x,y,1+a*1.6,1+a*1.6)});
  const crack=(count,col)=>many(count,(x,y,a,b)=>{let px=x,py=y,ang=a*6.3,s=(b*997|0)+1;g.beginPath();g.moveTo(px,py);for(let k=0;k<6;k++){s=(s*75)%65537;ang+=(s/65537-.5)*1.4;px+=Math.cos(ang)*11;py+=Math.sin(ang)*11;g.lineTo(px,py)}g.strokeStyle=col;g.lineWidth=1.4;g.stroke()});
  if(i===0){
    crack(14,'#1b1f2c99');
    for(const x of[60,316]){for(const y of[40,300]){R(g,x,y,7,150,'#d8d3bd66',3);R(g,x-44,y,95,6,'#d8d3bd55',3)}}
    many(9,(x,y,a)=>E(g,x,y,10+a*18,7+a*11,'#14182455',a*3));
    many(7,(x,y,a)=>{E(g,x,y,26+a*20,13+a*9,'#8fb4ff26');E(g,x-6,y-4,12+a*9,4+a*3,'#ffffff1c')});
    many(2,(x,y)=>{E(g,x,y,22,22,'#232837');E(g,x,y,18,18,'#4b5267');for(let k=-12;k<=12;k+=6)R(g,x-13,y+k-1,26,2.5,'#232837',1)});
    many(30,(x,y,a)=>R(g,x,y,4+a*5,3,['#c9c6b3','#e8872b','#8fb4ff'][a*3|0]+'88',1));
  }else if(i===1){
    many(5,(x,y,a)=>{E(g,x,y,46+a*30,28+a*18,'#4a3b2a55',a*3);E(g,x+8,y+3,30+a*20,17+a*9,'#5a472f44',a*2)});
    many(260,(x,y,a)=>{const h=4+a*7;L(g,a>.5?'#5f9a52aa':'#3f7040aa',1.6,[x,y,x-2,y-h]);L(g,'#6fb35e88',1.4,[x+3,y,x+5,y-h*.8])});
    many(16,(x,y,a)=>{const col=['#f4f0e0','#ffd75e','#e98aa0'][a*3|0];for(let k=0;k<5;k++)E(g,x+Math.cos(k*1.26)*3,y+Math.sin(k*1.26)*3,2,2,col+'cc');E(g,x,y,1.6,1.6,'#e8872b')});
    many(7,(x,y,a)=>{g.save();g.translate(x,y);g.rotate(a*6.3);R(g,-8,-1.5,16,3,'#d9d3c099',1);for(const d of[-9,9]){E(g,d,-2,2.5,2.5,'#d9d3c099');E(g,d,2,2.5,2.5,'#d9d3c099')}g.restore()});
    many(26,(x,y,a)=>{E(g,x,y+2,5+a*5,3+a*3,'#0004');E(g,x,y,5+a*5,3+a*3,'#66706a')});
  }else{
    for(let x=0;x<512;x+=64)for(let y=0;y<512;y+=64){R(g,x+2,y+2,60,60,(x+y)%128?'#ffffff0a':'#00000014',6);L(g,'#ffffff1c',1.5,[x+4,y+60,x+4,y+4,x+60,y+4]);L(g,'#00000055',2,[x+62,y+6,x+62,y+62,x+6,y+62]);for(const[a,b]of[[9,9],[55,9],[9,55],[55,55]])E(g,x+a,y+b,1.6,1.6,'#ffffff33')}
    for(const y of[96,416]){R(g,0,y,512,14,'#1d1a2c');for(let x=0;x<512;x+=32)P(g,'#e0b12a99',[x,y,x+16,y,x+30,y+14,x+14,y+14])}
    many(3,(x,y)=>{R(g,x-20,y-14,40,28,'#1d1a2c',5);for(let k=-13;k<=13;k+=7)R(g,x+k-2,y-10,4,20,'#59506e',2)});
    many(7,(x,y,a)=>{E(g,x,y,18+a*22,10+a*12,'#63e86a33',a*3);E(g,x+5,y+2,9+a*9,5+a*5,'#a8ff8a33');E(g,x-18,y+9,3,2,'#63e86a55')});
    crack(6,'#14102699');
  }
  return c;
};
// explosions get a flash and smoke
const boomPlain=boom;
boom=function(x,y,r,d,c){boomPlain(x,y,r,d,c);if(!G||PERF.lite||G.fx.length>160)return;const R0=r*(1+.2*pk('bombard'));G.fx.push({blast:R0,x,y,t:.3,c:c||'#ffb02e'});for(let i=0;i<5;i++)G.fx.push({smoke:rand(9,18),x:x+rand(-R0,R0)*.5,y:y+rand(-R0,R0)*.35,vx:rand(-14,14),vy:rand(-45,-12),t:rand(.35,.7),c:'#000000'})};
function drawFx(p){
  if(p.blast){const k=1-p.t/.3;ctx.globalCompositeOperation='lighter';glow(p.x,p.y,p.blast*(.6+k*.8),p.c.length===7?p.c:'#ffb02e',.8*(1-k));E(ctx,p.x,p.y,p.blast*.45*(1-k),p.blast*.45*(1-k),'#fff6c8');ctx.globalCompositeOperation='source-over'}
  else if(p.smoke){ctx.globalAlpha=Math.min(.34,p.t);E(ctx,p.x,p.y,p.smoke*(1.5-p.t),p.smoke*(1.5-p.t),'#1a1626');ctx.globalAlpha=1}
  else{ctx.globalAlpha=Math.min(1,p.t*4);ctx.strokeStyle=p.c;ctx.lineWidth=p.r;ctx.lineCap='round';ctx.beginPath();ctx.moveTo(p.x,p.y);ctx.lineTo(p.x-(p.vx||0)*.05,p.y-(p.vy||0)*.05);ctx.stroke();E(ctx,p.x,p.y,p.r*.4,p.r*.4,'#fff');ctx.globalAlpha=1}
}
function drawText(t){const k=1+Math.max(0,t.t-.45)*3.2,big=t.c==='#ffe24a';ctx.save();ctx.translate(t.x,t.y);ctx.scale(k,k);ctx.globalAlpha=Math.min(1,t.t*3.5);
  ctx.font=`${big?17:13}px ${FONT}`;ctx.lineWidth=3.5;ctx.strokeStyle=INK;ctx.lineJoin='round';ctx.strokeText(t.v,0,0);ctx.fillStyle=t.c;ctx.fillText(t.v,0,0);ctx.restore()}
const FONT='Game, system-ui, sans-serif';
label=function(t,x,y,size,c='#fff',al='center'){ctx.font=`${size}px ${FONT}`;ctx.textAlign=al;ctx.lineWidth=Math.max(3,size*.28);ctx.strokeStyle=INK;ctx.lineJoin='round';ctx.strokeText(t,x,y);ctx.fillStyle=c;ctx.fillText(t,x,y)};
// a warm pool of light and a torch beam around the player, plus projectile trails
const beam=(()=>{const c=cv(540,540),g=c.getContext('2d');g.translate(270,270);let r=g.createRadialGradient(0,0,0,0,0,190);r.addColorStop(0,'rgba(255,207,128,.18)');r.addColorStop(1,'rgba(255,207,128,0)');g.fillStyle=r;g.fillRect(-190,-190,380,380);
  r=g.createRadialGradient(0,0,10,0,0,260);r.addColorStop(0,'rgba(255,240,190,.16)');r.addColorStop(1,'rgba(255,240,190,0)');g.fillStyle=r;g.beginPath();g.moveTo(0,0);g.arc(0,0,260,-.42,.42);g.fill();return c})();
const underPlain=FX.under.bind(FX);
FX.under=function(){underPlain();if(cheats.noweather||PERF.lite)return;ctx.save();ctx.translate(G.x,G.y);ctx.rotate(Math.atan2(G.dir[1],G.dir[0]));ctx.drawImage(beam,-270,-270);ctx.restore()};
const overPlain=FX.over.bind(FX);
FX.over=function(){overPlain();ctx.globalCompositeOperation='lighter';ctx.lineCap='round';
  let trails=PERF.lite?0:50;for(const b of G.shots){if(trails--<=0)break;if(b.spr||b.k==='flame'||b.k==='wrench')continue;ctx.strokeStyle=b.enemy?'#b040ff66':b.k==='rocket'?'#ff7a4066':'#7fd0ff55';ctx.lineWidth=b.r*.9;ctx.beginPath();ctx.moveTo(b.x,b.y);ctx.lineTo(b.x-b.vx*.05,b.y-b.vy*.05);ctx.stroke()}
  ctx.globalCompositeOperation='source-over'};

// ---- HUD ----
function panel(x,y,w,h,r=10,fill='#141830d9',edge='#ffffff22'){R(ctx,x-2,y-2,w+4,h+4,INK,r+2);R(ctx,x,y,w,h,fill,r);ctx.strokeStyle=edge;ctx.lineWidth=1.5;ctx.beginPath();ctx.roundRect(x+1,y+1,w-2,h-2,r-1);ctx.stroke()}
function meter(x,y,w,h,f,c1,c2){R(ctx,x-2,y-2,w+4,h+4,INK,h/2+2);R(ctx,x,y,w,h,'#252a48',h/2);const v=w*clamp(f,0,1);if(v>1){const g=ctx.createLinearGradient(x,0,x+w,0);g.addColorStop(0,c1);g.addColorStop(1,c2);R(ctx,x,y,v,h,g,Math.min(h/2,v/2));R(ctx,x+2,y+1.5,Math.max(0,v-4),h*.3,'#ffffff55',h*.15)}}
let ghostHp=1;
hud=function(){
  const s=G.s||stat(),frac=clamp(G.hp/s.max,0,1);
  meter(46,10,W-56,13,G.xp/xpNeed(G.level),'#3fa9ff','#7ff0ff');
  E(ctx,26,18,19,19,INK);E(ctx,26,18,16,16,'#3f7fd0');E(ctx,26,13,11,7,'#ffffff2e');label(G.level,26,24,G.level>99?13:17);
  panel(W/2-38,30,76,27,13);label(`${G.t/60|0}:${String(G.t%60|0).padStart(2,'0')}`,W/2,51,21,G.t>BOSS_AT[2]?'#ff9aa8':'#fff');
  const short=v=>v>=1e6?(v/1e6).toFixed(1)+'M':v>=1e4?(v/1e3).toFixed(1)+'k':v|0;
  [[short(G.kills),'perk','#fff',44],[short(G.coins),'coin','#ffd75e',68]].forEach(([v,k,col,y])=>{panel(8,y-7,72,19,9);ctx.drawImage(SPR.icons[k],5,y-12,28,28);label(v,74,y+8,13,col,'right')});
  const strip=(keys,y,size,info)=>keys.forEach((k,i)=>{const x=8+(i%8)*(size+4),yy=y+(i/8|0)*(size+7);const[lvl,evo]=info(k);panel(x,yy,size,size,8,evo?'#5a4310d9':'#141830c0',evo?'#ffd75e':'#ffffff22');ctx.drawImage(SPR.icons[k],x-2,yy-2,size+4,size+4);
    if(evo)label('★',x+size-4,yy+size+4,12,'#ffd75e');else for(let p=0;p<5;p++)R(ctx,x+3+p*(size-6)/5,yy+size-1,(size-6)/5-1,3,p<lvl?'#7ff06a':'#00000099',1)});
  const wk=Object.keys(G.w),ps=Object.keys(G.p),rows=Math.ceil(wk.length/8);
  if(rows<=2){strip(wk,90,28,k=>[G.w[k].l,G.w[k].evo]);if(ps.length<=8)strip(ps,90+rows*35,22,k=>[G.p[k],false])}
  else{panel(8,90,150,22,8);label(`${wk.length} weapons · ${ps.length} passives`,83,105,11,'#b6f35a')}
  // health bar under the player, with a trailing chunk showing recent damage
  ghostHp=ghostHp<frac?frac:Math.max(frac,ghostHp-.006);const bw=62*Z,bx=W/2-bw/2,by=H/2+31*Z*cheats.size*cheats.zoom;
  R(ctx,bx-2,by-2,bw+4,11,INK,5);R(ctx,bx,by,bw,7,'#3a1c2a',3);R(ctx,bx,by,bw*ghostHp,7,'#ffd0d8',3);if(frac>0)R(ctx,bx,by,bw*frac,7,frac<.3?'#ff3b4f':'#63e86a',3);
  if(G.bossUp){const y=H*.215;label(CHAPTERS[G.ch].boss.toUpperCase(),W/2,y-6,16,'#ff9aa8');meter(34,y,W-68,13,G.bossUp.hp/G.bossUp.maxhp,'#ff3b4f','#ff9a3b');E(ctx,30,y+6,13,13,INK);ctx.drawImage(SPR.icons.bomb,17,y-7,26,26)}
  if(joy&&!joy.bot){ctx.globalAlpha=.22;E(ctx,joy.x,joy.y,54,54,'#fff');ctx.globalAlpha=.6;ctx.strokeStyle='#fff';ctx.lineWidth=3;ctx.beginPath();ctx.arc(joy.x,joy.y,54,0,6.3);ctx.stroke();ctx.globalAlpha=.92;E(ctx,joy.x+joy.dx*50,joy.y+joy.dy*50,24,24,INK);E(ctx,joy.x+joy.dx*50,joy.y+joy.dy*50,21,21,'#dfe5ff');E(ctx,joy.x+joy.dx*50-5,joy.y+joy.dy*50-7,9,6,'#fff');ctx.globalAlpha=1}
};
FX.top=function(){
  if(G.combo>=15){const k=1+Math.max(0,G.comboPop)*2;label(G.combo+' COMBO',W-10,96,16*k,G.combo>=200?'#ff5a80':G.combo>=75?'#ffb02e':'#8ff0ff','right');R(ctx,W-90,101,80,4,'#0008',2);R(ctx,W-90,101,80*clamp(G.comboT/2.2,0,1),4,'#8ff0ff',2)}
  const b=this.banner;if(!b)return;const inK=clamp((2.4-b.t)*6,0,1),a=Math.min(1,b.t*2.5),y=H*.30;ctx.globalAlpha=a;
  const g=ctx.createLinearGradient(0,0,W,0);g.addColorStop(0,'#0b0d1800');g.addColorStop(.18,'#0b0d18e6');g.addColorStop(.82,'#0b0d18e6');g.addColorStop(1,'#0b0d1800');ctx.fillStyle=g;ctx.fillRect(0,y,W,62);
  ctx.fillStyle=b.c;ctx.fillRect(W*.2,y,W*.6,2);ctx.fillRect(W*.2,y+60,W*.6,2);
  const x=W/2+(1-inK)*W*.6,size=Math.min(27,(W-30)/b.text.length*1.75);label(b.text,x,y+31,size,b.c);if(b.sub)label(b.sub,W-x,y+51,13);ctx.globalAlpha=1;
};
