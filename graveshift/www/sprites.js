'use strict';
// All art is drawn in code: flat colour + shade + thick outline.
const INK='#171221';
function cv(w,h){const c=document.createElement('canvas');c.width=w;c.height=h;return c}
function art(size,draw,outline=3){
  const a=cv(size,size),g=a.getContext('2d');g.translate(size/2,size/2);g.lineCap=g.lineJoin='round';draw(g);
  const s=cv(size,size),q=s.getContext('2d');q.drawImage(a,0,0);q.globalCompositeOperation='source-in';q.fillStyle=INK;q.fillRect(0,0,size,size);
  const o=cv(size,size),r=o.getContext('2d');
  for(let i=0;i<12;i++){const t=i/12*6.283;r.drawImage(s,Math.cos(t)*outline,Math.sin(t)*outline)}
  r.drawImage(a,0,0);return o;
}
const E=(g,x,y,rx,ry,c,rot=0)=>{g.fillStyle=c;g.beginPath();g.ellipse(x,y,rx,ry,rot,0,6.2832);g.fill()};
const R=(g,x,y,w,h,c,r=3)=>{g.fillStyle=c;g.beginPath();g.roundRect(x,y,w,h,r);g.fill()};
const P=(g,c,p)=>{g.fillStyle=c;g.beginPath();g.moveTo(p[0],p[1]);for(let i=2;i<p.length;i+=2)g.lineTo(p[i],p[i+1]);g.closePath();g.fill()};
const L=(g,c,w,p)=>{g.strokeStyle=c;g.lineWidth=w;g.beginPath();g.moveTo(p[0],p[1]);for(let i=2;i<p.length;i+=2)g.lineTo(p[i],p[i+1]);g.stroke()};

function hero(f){return art(96,g=>{
  const s=Math.sin(f*1.5708),b=Math.abs(s)*2;
  R(g,-13+s*5,18,11,18-b,'#2b3550');R(g,3-s*5,18,11,18-b,'#232c44');
  R(g,-15+s*5,32-b,15,8,'#6b4326');R(g,2-s*5,32-b,15,8,'#59361e');
  R(g,-18,-2-b,36,26,'#e8872b',10);R(g,8,0-b,10,22,'#c96a1a',6);
  R(g,-18,10-b,36,6,'#ffe27a',1);
  E(g,-20,10-b+s*3,6,9,'#f2b88a');E(g,20,10-b-s*3,6,9,'#d99c70');
  E(g,0,-17-b,19,18,'#f2b88a');
  P(g,'#4a2c1c',[-19,-20-b,-21,-6-b,-13,-10-b,-12,-22-b]);
  E(g,0,-27-b,20,12,'#3f9e8f');R(g,-20,-28-b,40,7,'#2f7a6e');R(g,2,-25-b,25,6,'#2f7a6e');
  E(g,0,-34-b,6,5,'#fff6a8');
  E(g,3,-13-b,3.5,4.5,INK);E(g,14,-13-b,3,4.5,INK);E(g,4,-15-b,1.2,1.2,'#fff');E(g,15,-15-b,1.2,1.2,'#fff');
  L(g,INK,2.5,[5,-5-b,12,-5-b]);
})}
// zombie body shared by all walkers
function zom(o){return f=>art(o.size||88,g=>{
  const s=Math.sin(f*1.5708),b=Math.abs(s)*2,k=(o.size||88)/88;g.scale(k,k);
  const skin=o.skin,dark=o.dark,w=o.w||15;
  R(g,-12+s*5,16,9,17-b,o.pants);R(g,3-s*5,16,9,17-b,o.pants);
  R(g,-13+s*5,29-b,12,7,'#2a2230');R(g,2-s*5,29-b,12,7,'#2a2230');
  R(g,-w,-2-b,w*2,23,o.shirt,8);P(g,skin,[-w+3,12-b,-4,7-b,-7,18-b]);
  P(g,o.shirt,[-w,19-b,-6,25-b,-2,18-b,6,26-b,w,19-b]);
  L(g,dark,8,[w-4,4-b,w+13,3-b+s*3]);E(g,w+15,3-b+s*3,5,5,skin);
  L(g,skin,8,[-w+6,8-b,8,11-b-s*3]);E(g,11,11-b-s*3,5,5,skin);
  E(g,2,-18-b,o.head||18,o.head||17,skin);E(g,-8,-12-b,5,4,dark);
  if(o.hair)P(g,o.hair,[-16,-24-b,-10,-40-b,-4,-32-b,3,-41-b,8,-33-b,17,-32-b,14,-26-b,-2,-30-b]);
  else{E(g,-3,-33-b,7,5,'#e98aa0');L(g,dark,2,[-8,-34-b,2,-32-b])}
  E(g,0,-20-b,6,6.5,'#fff7b0');E(g,13,-19-b,4.5,4.5,'#fff7b0');E(g,1,-20-b,2,2,'#b32035');E(g,13,-19-b,1.6,1.6,'#b32035');
  R(g,-1,-10-b,15,7,'#4a1424',3);P(g,'#f4eeda',[1,-10-b,4,-5-b,6,-10-b]);P(g,'#f4eeda',[9,-10-b,11,-6-b,13,-10-b]);
  if(o.extra)o.extra(g,b,s);
})}
function bat(f){return art(72,g=>{const w=[-14,-4,8,-4][f];
  for(const d of[-1,1])P(g,'#6d3f8f',[d*6,-2,d*30,-10+w,d*24,2+w*.5,d*30,9+w,d*15,6,d*8,9]);
  E(g,0,2,12,13,'#4d2b6b');P(g,'#4d2b6b',[-10,-6,-9,-21,-2,-10]);P(g,'#4d2b6b',[10,-6,9,-21,2,-10]);
  E(g,-4,0,3.5,4,'#ffde3b');E(g,5,0,3.5,4,'#ffde3b');P(g,'#fff',[-4,8,-2,13,0,8]);P(g,'#fff',[2,8,4,13,6,8]);
})}
const RAR=['Common','Good','Rare','Epic','Legendary','Mythic'];
const RCOL=['#9aa3b5','#4fc36b','#3f9bf0','#b35cf0','#f5a623','#ff4f6d'];
function chestArt(c){return art(72,g=>{
  R(g,-26,-4,52,28,'#8a5a32',5);R(g,-26,-22,52,22,'#a86f3e',11);
  R(g,-26,-4,52,7,c,1);R(g,-18,-22,7,46,c,2);R(g,11,-22,7,46,c,2);
  R(g,-7,-9,14,16,'#ffd75e',4);E(g,0,-3,3,3,INK);R(g,-1.5,-2,3,7,INK,1);
  L(g,'#fff8',3,[-22,-16,-22,-10]);
})}
const gemArt=c=>art(36,g=>{P(g,c,[0,-12,10,0,0,12,-10,0]);P(g,'#fff9',[0,-12,-10,0,0,-2])},2.5);
const ICON={
 nail:g=>{R(g,-22,-14,36,18,'#e0b12a',6);R(g,14,-10,12,10,'#77809a');R(g,-14,2,13,22,'#444c66');L(g,'#fff',3,[-16,-9,6,-9])},
 saw:g=>{for(let i=0;i<10;i++){g.rotate(.6283);P(g,'#cfd6e6',[-7,-15,9,-26,7,-14])}E(g,0,0,17,17,'#aab3c8');E(g,0,0,7,7,'#e8872b')},
 bottle:g=>{R(g,-13,-8,26,32,'#63d86a',8);R(g,-6,-19,12,13,'#3f9e4a');R(g,-8,-27,20,9,'#e8404f');R(g,-13,4,26,11,'#fff')},
 zap:g=>{P(g,'#ffe24a',[4,-28,-16,4,-2,4,-7,28,17,-6,3,-6,13,-28])},
 wrench:g=>{g.rotate(.75);R(g,-6,-14,12,36,'#b9c2d8',5);E(g,0,-18,14,13,'#b9c2d8');R(g,-5,-34,10,18,INK,1);E(g,0,22,9,9,'#b9c2d8');E(g,0,22,3,3,INK)},
 lamp:g=>{P(g,'#fff6a8',[-12,0,12,0,26,26,-26,26]);E(g,0,-6,19,17,'#e8872b');E(g,0,0,13,9,'#fffbe0');R(g,-4,-28,8,8,'#444c66')},
 rocket:g=>{g.rotate(.7);P(g,'#f4a23a',[-7,16,0,30,7,16]);R(g,-9,-14,18,31,'#e8404f');P(g,'#ffd75e',[-10,-12,0,-30,10,-12]);R(g,-9,0,18,6,'#fff')},
 drone:g=>{L(g,'#555e7c',5,[-22,-8,22,-8]);E(g,-22,-14,11,3,'#cfd6e6');E(g,22,-14,11,3,'#cfd6e6');R(g,-13,-8,26,22,'#5ab0e8',9);E(g,0,2,7,7,'#fff');E(g,1,2,3,3,'#e8404f')},
 gloves:g=>{R(g,-15,-8,30,30,'#e8872b',10);for(let i=0;i<4;i++)R(g,-15+i*8,-25,7,22,'#f4a23a',4);E(g,19,3,6,11,'#f4a23a',.6)},
 drink:g=>{R(g,-13,-22,26,46,'#3f9bf0',7);R(g,-13,-22,26,7,'#cfd6e6');P(g,'#ffe24a',[3,-10,-8,5,0,5,-3,18,9,0,1,0,6,-10])},
 battery:g=>{R(g,-17,-18,34,42,'#2b3550',6);R(g,-9,-26,18,9,'#cfd6e6');R(g,-11,-10,22,9,'#63d86a',2);R(g,-11,3,22,9,'#63d86a',2)},
 coil:g=>{for(let i=-2;i<=2;i++)E(g,0,i*9,19,6,i%2?'#e8944a':'#c4702f');R(g,-4,-28,8,56,'#8a5a32')},
 sneakers:g=>{P(g,'#e8404f',[-22,14,-20,-12,-4,-12,2,0,22,5,24,14]);R(g,-23,12,48,9,'#fff',4);L(g,'#fff',3,[-10,-6,0,4])},
 lunchbox:g=>{R(g,-24,-8,48,32,'#d8455a',6);L(g,'#8a93ad',5,[-10,-9,-10,-19,10,-19,10,-9]);R(g,-6,0,12,6,'#ffd75e');R(g,-24,8,48,4,'#a82f44')},
 magnet:g=>{g.strokeStyle='#e8404f';g.lineWidth=15;g.beginPath();g.arc(0,0,17,0,3.1416);g.stroke();R(g,-24,-22,15,24,'#e8404f');R(g,9,-22,15,24,'#e8404f');R(g,-24,-24,15,10,'#dfe5f2');R(g,9,-24,15,10,'#dfe5f2')},
 manual:g=>{R(g,-20,-25,40,50,'#3f7fd0',4);R(g,-14,-25,5,50,'#2b5c9c');R(g,-4,-14,19,6,'#fff');R(g,-4,-2,19,4,'#ffd75e')},
 hat:g=>{E(g,0,2,21,19,'#ffd43b');R(g,-27,4,54,9,'#e0a81f',4);R(g,-4,-20,8,20,'#e0a81f')},
 vest:g=>{P(g,'#ff8a2b',[-20,-22,-8,-24,0,-10,8,-24,20,-22,23,24,-23,24]);R(g,-22,6,44,7,'#eef27a',1);L(g,INK,2,[0,-10,0,24])},
 ring:g=>{g.strokeStyle='#ffd75e';g.lineWidth=8;g.beginPath();g.arc(0,6,16,0,6.3);g.stroke();P(g,'#6ff0e8',[0,-27,11,-14,0,-4,-11,-14])},
 charm:g=>{L(g,'#cfd6e6',4,[-16,-26,0,-6,16,-26]);E(g,0,9,17,17,'#b35cf0');P(g,'#fff',[0,-2,4,7,13,9,4,12,0,21,-4,12,-13,9,-4,7])},
 coin:g=>{E(g,0,0,22,22,'#ffc83b');E(g,0,0,15,15,'#ffe27a');R(g,-4,-11,8,22,'#e0a21f')},
 heart:g=>{E(g,-10,-6,13,13,'#ff4f6d');E(g,10,-6,13,13,'#ff4f6d');P(g,'#ff4f6d',[-22,0,22,0,0,24]);E(g,-12,-10,4,5,'#ffb3c0')},
 bomb:g=>{E(g,-2,6,19,19,'#3a3f55');R(g,4,-20,12,12,'#7d87a5');L(g,'#e8b45a',4,[11,-19,18,-28]);E(g,20,-28,6,6,'#ffe24a');E(g,-9,-1,5,6,'#8b94b5')}
};
const SPR={hero:[],foes:{},icons:{},chest:[],gems:['#4fd8ff','#63e86a','#ff70d0'].map(gemArt)};
for(const k in ICON)SPR.icons[k]=art(72,ICON[k]);
RCOL.forEach(c=>SPR.chest.push(chestArt(c)));
{const F={
 shambler:zom({skin:'#94c873',dark:'#5f8f4a',shirt:'#5d6f9e',pants:'#3d3550'}),
 runner:zom({skin:'#c6d65c',dark:'#8c9a30',shirt:'#c94a52',pants:'#33384a',hair:'#5a2e20',w:12}),
 nurse:zom({skin:'#8fd3c0',dark:'#56998a',shirt:'#e9e4ee',pants:'#7d8aa5',extra:(g,b)=>{R(g,-12,-43-b,28,13,'#fff',4);R(g,0,-41-b,4,9,'#e8404f',1);R(g,-2.5,-38.5-b,9,4,'#e8404f',1)}}),
 brute:zom({skin:'#7fae6a',dark:'#4c7040',shirt:'#8a5a32',pants:'#2e3a3a',w:23,head:16,size:120}),
 boss0:zom({skin:'#b2df6a',dark:'#6f9a35',shirt:'#e8e0c8',pants:'#46405a',w:21,head:21,size:200,extra:(g,b)=>{E(g,0,-39-b,19,9,'#fff');E(g,-10,-45-b,9,9,'#fff');E(g,3,-48-b,11,11,'#fff');E(g,14,-43-b,9,9,'#fff');R(g,-15,-39-b,32,9,'#fff');L(g,'#8a5a32',6,[30,4-b,34,-10-b]);R(g,27,-32-b,17,24,'#cfd6e6',3)}}),
 boss1:zom({skin:'#c9b7e8',dark:'#8a75b8',shirt:'#2c2440',pants:'#1d1a2c',w:21,head:20,size:210,extra:(g,b)=>{R(g,-17,-60-b,36,26,'#1d1a2c',3);R(g,-25,-37-b,52,8,'#1d1a2c',3);R(g,-17,-44-b,36,6,'#b35cf0',0)}}),
 boss2:zom({skin:'#ff9d8a',dark:'#c05a50',shirt:'#dfe8e4',pants:'#33465a',w:25,head:22,size:230,extra:(g,b)=>{for(const x of[-22,24]){E(g,x,-2-b,10,14,'#63e86a');R(g,x-6,-20-b,12,7,'#7d87a5')}E(g,1,-21-b,12,12,'#444c66');E(g,1,-21-b,7,7,'#63e86a')}})
 };
 for(const k in F)SPR.foes[k]=[0,1,2,3].map(F[k]);
 SPR.foes.bat=[0,1,2,3].map(bat);}
for(let f=0;f<4;f++)SPR.hero.push(hero(f));
function ground(i){
  const T=[['#3c4152','#444a5d','#353a4a'],['#2f4436','#385040','#293b30'],['#3a3450','#443c5e','#322d46']][i],c=cv(512,512),g=c.getContext('2d');
  g.fillStyle=T[0];g.fillRect(0,0,512,512);let n=7+i;const r=()=>(n=(n*9301+49297)%233280)/233280;
  for(let k=0;k<420;k++)E(g,20+r()*472,20+r()*472,2+r()*9,2+r()*5,T[1+(k%2)]);
  if(i===0){g.fillStyle='#c9c6b355';for(let x=40;x<512;x+=160){g.fillRect(x,60,7,150);g.fillRect(x,300,7,150)}}
  if(i===1)for(let k=0;k<6;k++){const x=50+r()*400,y=60+r()*390;E(g,x,y+27,24,7,'#0004');R(g,x-16,y-18,32,44,'#8b93a0',14);R(g,x-9,y-4,18,4,'#59606e');R(g,x-2,y-10,4,18,'#59606e');for(let j=0;j<9;j++){const a=x-60+r()*120,b=y+30+r()*30;L(g,'#6fae5a',2,[a,b,a+2,b-9])}}
  if(i===2){g.strokeStyle='#8a7fc033';g.lineWidth=4;for(let x=0;x<=512;x+=128){L(g,'#8a7fc033',4,[x,0,x,512]);L(g,'#8a7fc033',4,[0,x,512,x])}for(let k=0;k<5;k++)E(g,60+r()*390,60+r()*390,20+r()*22,12+r()*12,'#63e86a44')}
  return c;
}
