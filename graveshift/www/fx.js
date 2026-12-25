'use strict';
// Visual layer: map props, decals, death animations, glow, weather, banners.
const hash=(x,y,s=0)=>{let h=(x*374761393+y*668265263+s*1442695041)|0;h=Math.imul(h^(h>>>13),1274126177);return((h^(h>>>16))>>>0)/4294967296};
const PROPS=[
 [ // parking lot: car, cone, dumpster, lamp post
  g=>{R(g,-44,-18,88,38,'#c94a52',14);R(g,-24,-34,50,24,'#c94a52',10);R(g,-18,-29,18,15,'#bfe8ff');R(g,4,-29,17,15,'#bfe8ff');for(const x of[-27,27]){E(g,x,20,13,13,'#1d1a2c');E(g,x,20,5,5,'#8b93a0')}R(g,36,-8,8,9,'#ffe27a');R(g,-44,-8,7,9,'#ff5a4a')},
  g=>{P(g,'#ff8a2b',[-13,20,-3,-24,3,-24,13,20]);P(g,'#fff',[-8,-1,8,-1,10,8,-10,8]);R(g,-20,18,40,8,'#ff8a2b')},
  g=>{R(g,-36,-18,72,42,'#3f8a5a',5);R(g,-40,-26,80,12,'#2f6a46');for(let x=-24;x<30;x+=16)R(g,x,-8,7,26,'#0003',2);E(g,-24,26,6,6,'#1d1a2c');E(g,24,26,6,6,'#1d1a2c')},
  g=>{R(g,-4,-30,8,62,'#555e7c');R(g,-16,30,32,8,'#444c66');E(g,0,-34,17,10,'#444c66');E(g,0,-29,12,6,'#fff6a8')}],
 [ // cemetery: tomb, cross, dead tree, pumpkin
  g=>{R(g,-22,-26,44,54,'#8b93a0',20);R(g,-28,22,56,12,'#6b7280');L(g,'#59606e',5,[-9,-8,9,-8]);L(g,'#59606e',5,[0,-17,0,6])},
  g=>{R(g,-6,-32,12,62,'#9aa3b5',3);R(g,-22,-18,44,12,'#9aa3b5',3);E(g,0,30,22,7,'#4a3a2a')},
  g=>{L(g,'#5a4032',12,[0,34,0,-6]);L(g,'#5a4032',7,[0,8,-24,-14,-28,-32]);L(g,'#5a4032',7,[0,-4,22,-22,20,-40]);L(g,'#5a4032',4,[-22,-13,-38,-16]);L(g,'#5a4032',4,[0,-6,-6,-34])},
  g=>{E(g,-9,6,17,19,'#e8872b');E(g,9,6,17,19,'#e8872b');E(g,0,6,13,20,'#f4a23a');R(g,-3,-21,7,11,'#3f8a5a');P(g,'#ffe24a',[-13,0,-4,0,-9,-8]);P(g,'#ffe24a',[4,0,13,0,9,-8]);P(g,'#ffe24a',[-12,11,-4,15,4,11,12,13,4,20,-6,20])}],
 [ // lab: tank, crate, console, barrel
  g=>{R(g,-24,-36,48,68,'#63e8b0',20);R(g,-28,-44,56,12,'#7d87a5');R(g,-28,28,56,14,'#7d87a5');E(g,2,0,9,15,'#2f7a6e');E(g,-10,-18,4,4,'#eafff6');E(g,11,12,3,3,'#eafff6')},
  g=>{R(g,-30,-28,60,56,'#b07a48',4);L(g,'#8a5a32',7,[-25,-23,25,23]);L(g,'#8a5a32',7,[-25,23,25,-23]);L(g,'#8a5a32',6,[-27,-25,27,-25,27,25,-27,25,-27,-25])},
  g=>{R(g,-34,-6,68,36,'#555e7c',5);R(g,-28,-34,56,30,'#2b3550',5);R(g,-23,-29,46,20,'#63e86a',2);L(g,'#1d5a2a',3,[-18,-18,-8,-23,0,-15,8,-22,18,-19]);for(let x=-22;x<26;x+=11)E(g,x,7,3.5,3.5,x%2?'#ffd75e':'#ff5a4a')},
  g=>{R(g,-20,-28,40,56,'#e0b12a',9);R(g,-22,-16,44,7,'#8a6a1a');R(g,-22,12,44,7,'#8a6a1a');E(g,0,0,11,11,INK);for(let i=0;i<3;i++){g.rotate(2.094);P(g,'#e0b12a',[-4,-10,4,-10,0,0])}}]
].map(set=>set.map(d=>art(100,d)));

const glowCache={};
function glowImg(c){if(glowCache[c])return glowCache[c];const i=cv(64,64),g=i.getContext('2d'),r=g.createRadialGradient(32,32,0,32,32,32);r.addColorStop(0,c);r.addColorStop(1,c.slice(0,7)+'00');g.fillStyle=r;g.fillRect(0,0,64,64);return glowCache[c]=i}
const glow=(x,y,r,c,a=.6)=>{ctx.globalAlpha=a;ctx.drawImage(glowImg(c),x-r,y-r,r*2,r*2);ctx.globalAlpha=1};
const SPLAT=['#4f8f3a66','#5b3f6e66','#2f7a6e66','#8a2b3a55'];
let vign=null,vkey='';
const FX={decals:[],corpses:[],banner:null,flash:0,flashC:'#fff',weather:[],
  reset(){this.decals=[];this.corpses=[];this.banner=null;this.flash=0;this.weather=Array.from({length:46},()=>({x:Math.random(),y:Math.random(),s:rand(.5,1.5)}))},
  say(text,sub,c='#ffd75e'){this.banner={text,sub,c,t:2.4}},
  die(f){
    if(this.decals.length>90)this.decals.shift();this.decals.push({x:f.x,y:f.y+f.r*.6,r:f.r*rand(.8,1.3),c:pick(SPLAT),a:rand(0,3)});
    if(this.corpses.length<40){const a=Math.atan2(f.y-G.y,f.x-G.x);this.corpses.push({img:SPR.foes[f.type][0],x:f.x,y:f.y,w:SPR.foes[f.type][0].base*(f.boss?.62:.55)*(f.scale||1),vx:Math.cos(a)*120,vy:Math.sin(a)*120-90,spin:rand(-9,9),rot:0,t:.45,flip:f.face<0})}},
  under(){
    const vw=W/2/Z+80,vh=H/2/Z+80,C=190;
    for(const d of this.decals){E(ctx,d.x,d.y,d.r,d.r*.5,d.c,d.a);E(ctx,d.x+d.r,d.y+d.r*.2,d.r*.3,d.r*.18,d.c)}
    for(let cx=Math.floor((G.x-vw)/C);cx<=(G.x+vw)/C;cx++)for(let cy=Math.floor((G.y-vh)/C);cy<=(G.y+vh)/C;cy++){
      if(hash(cx,cy,G.ch)>.3)continue;const i=hash(cx,cy,7)*4|0,x=cx*C+hash(cx,cy,3)*C,y=cy*C+hash(cx,cy,5)*C,sz=i===0?92:66;
      shadow(x,y+sz*.33,sz*.4);ctx.drawImage(PROPS[G.ch][i],x-sz/2,y-sz/2,sz,sz);
      if(G.ch===0&&i===3)glow(x,y+10,80,'#fff1a0',.22);if(G.ch===1&&i===3)glow(x,y,46,'#ff9a2b',.35);if(G.ch===2&&i===0)glow(x,y,60,'#63ffb0',.3)}
  },
  over(dt){
    for(const c of this.corpses){ctx.globalAlpha=Math.max(0,c.t/.45);sprite(c.img,c.x,c.y,c.w,c.flip,c.rot);ctx.globalAlpha=1}
    ctx.globalCompositeOperation='lighter';
    for(const b of G.shots)glow(b.x,b.y,b.r*3.2,b.enemy?'#c040ff':b.k==='flame'?'#ff7a20':b.k==='rocket'?'#ff5a80':'#60c8ff',.35);
    for(let i=0;i<G.items.length;i+=1){const o=G.items[i];if(o.k==='chest')glow(o.x,o.y,52+Math.sin(G.t*5)*8,'#ffc83b',.55);else if(o.k!=='gem'||o.v>=3)glow(o.x,o.y,22,o.k==='heart'?'#ff5070':o.k==='gem'?'#60ff90':'#ffd060',.45)}
    for(const p of G.fx)if(!p.bolt&&!p.beam&&!p.ring)glow(p.x,p.y,p.r*4,p.c.length===7?p.c:'#ffffff',.3);
    for(const d of G.drops)if(d.k==='hole')glow(d.x,d.y,d.r,'#8030c0',.4);
    ctx.globalCompositeOperation='source-over';
  },
  screen(){
    const key=W+'x'+H+':'+G.ch;
    if(key!==vkey){vkey=key;vign=cv(W,H);const g=vign.getContext('2d'),r=g.createRadialGradient(W/2,H/2,Math.min(W,H)*.34,W/2,H/2,Math.hypot(W,H)*.58);r.addColorStop(0,'#05061000');r.addColorStop(1,['#050610cc','#04120ccc','#12062acc'][G.ch]);g.fillStyle=r;g.fillRect(0,0,W,H)}
    ctx.drawImage(vign,0,0,W,H);
    const t=G.t;
    for(const p of this.weather){
      if(G.ch===0){const x=(p.x*W+t*40*p.s)%W,y=(p.y*H+t*560*p.s)%H;ctx.strokeStyle='#bcd2ff3c';ctx.lineWidth=1.3;ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(x-3,y-15*p.s);ctx.stroke()}
      else if(G.ch===1){const x=(p.x*W+Math.sin(t*p.s+p.y*9)*30+W)%W,y=(p.y*H-t*14*p.s)%H;E(ctx,x,(y+H)%H,2*p.s,2*p.s,`rgba(200,255,120,${.35+.35*Math.sin(t*3+p.x*40)})`)}
      else{const y=((p.y*H-t*50*p.s)%H+H)%H;E(ctx,p.x*W,y,3*p.s,3*p.s,'#63ffb04a')}}
    if(G.hp<(G.maxHp||100)*.3){ctx.fillStyle=`rgba(255,20,50,${.1+.08*Math.sin(t*7)})`;ctx.fillRect(0,0,W,H)}
    if(G.freeze>0){ctx.fillStyle='#8fd8ff2a';ctx.fillRect(0,0,W,H)}
    if(this.flash>0){ctx.globalAlpha=Math.min(.55,this.flash);ctx.fillStyle=this.flashC;ctx.fillRect(0,0,W,H);ctx.globalAlpha=1}
  },
  top(){
    if(G.combo>=15){const k=1+Math.max(0,G.comboPop)*2;label(G.combo+' COMBO',W-12,84,15*k,G.combo>=200?'#ff5a80':G.combo>=75?'#ffb02e':'#8ff0ff','right')}
    const b=this.banner;if(!b)return;const k=b.t>2.1?1+(b.t-2.1)*3:1;ctx.globalAlpha=Math.min(1,b.t*2);
    ctx.fillStyle='#0b0d18bb';ctx.fillRect(0,H*.30,W,66);label(b.text,W/2,H*.30+32,26*k,b.c);if(b.sub)label(b.sub,W/2,H*.30+54,13);ctx.globalAlpha=1;
  },
  tick(dt){
    this.flash-=dt*2;if(this.banner&&(this.banner.t-=dt)<0)this.banner=null;
    for(const c of this.corpses){c.t-=dt;c.x+=c.vx*dt;c.y+=c.vy*dt;c.vy+=420*dt;c.rot+=c.spin*dt}
    this.corpses=this.corpses.filter(c=>c.t>0);
  }
};
const buzz=ms=>{try{if(!save.muted&&navigator.vibrate)navigator.vibrate(ms)}catch(e){}};
// chapter and boss music
Snd.tick=function(){const c=this.ctx;if(!c||this.muted||c.state!=='running')return;if(this.next<c.currentTime)this.next=c.currentTime+.05;
  const boss=typeof G!=='undefined'&&G&&G.bossUp,ch=typeof G!=='undefined'&&G?G.ch:0,
    bass=[[55,55,65.4,55,49,49,73.4,65.4],[49,58.3,49,46.2,49,58.3,65.4,46.2],[65.4,61.7,55,51.9,65.4,69.3,55,51.9]][ch],
    lead=[[0,3,7,10,7,3,12,7],[0,1,7,8,7,3,1,0],[0,6,7,12,13,7,6,3]][ch],step=boss?.1:[.135,.15,.125][ch];
  while(this.next<c.currentTime+.2){const s=this.step++,root=bass[(s>>3)%8],bar=(s>>6)%4;
    if(s%2===0)this.tone(root*(s%8===6?2:1),.19,'sawtooth',.032,this.next);
    if(s%4===0||boss&&s%8===6)this.tone(130,.12,'sine',.11,this.next,40);
    if(s%8===4)this.tone(220,.08,'triangle',.05,this.next,90);
    if(s%2===1)this.tone(7000,.02,'square',.005,this.next);
    if((bar>0||boss)&&s%2===0)this.tone(root*4*Math.pow(2,lead[((s>>1)+bar)%8]/12),.16,boss?'sawtooth':'square',.014,this.next);
    if(bar>1&&s%16===0)this.tone(root*2*Math.pow(2,7/12),1.4,'triangle',.035,this.next);
    this.next+=step}};
