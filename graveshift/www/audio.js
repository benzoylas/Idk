'use strict';
// Synth music and effects, no audio files.
const Snd={ctx:null,muted:false,next:0,step:0,last:{},
  init(){if(this.ctx)return this.ctx.resume();const A=window.AudioContext||window.webkitAudioContext;if(A){this.ctx=new A();setInterval(()=>this.tick(),60)}},
  tone(freq,dur,type,vol,when,slide){const c=this.ctx;if(!c||this.muted)return;const t=when||c.currentTime,o=c.createOscillator(),g=c.createGain();
    o.type=type;o.frequency.setValueAtTime(freq,t);if(slide)o.frequency.exponentialRampToValueAtTime(slide,t+dur);
    g.gain.setValueAtTime(vol,t);g.gain.exponentialRampToValueAtTime(.0001,t+dur);o.connect(g).connect(c.destination);o.start(t);o.stop(t+dur)},
  fx(n){const now=performance.now();if(now-(this.last[n]||0)<70)return;this.last[n]=now;
    ({hit:()=>this.tone(170,.06,'square',.02,0,70),gem:()=>this.tone(880,.08,'sine',.04,0,1500),
      lvl:()=>[523,659,784,1046].forEach((f,i)=>this.ctx&&this.tone(f,.16,'square',.05,this.ctx.currentTime+i*.08)),
      hurt:()=>this.tone(200,.2,'sawtooth',.06,0,60),boom:()=>this.tone(110,.35,'sawtooth',.08,0,30),
      zap:()=>this.tone(1400,.1,'sawtooth',.025,0,200),shot:()=>this.tone(420,.05,'triangle',.03,0,200)})[n]()},
  tick(){const c=this.ctx;if(!c||this.muted||c.state!=='running')return;
    if(this.next<c.currentTime)this.next=c.currentTime+.05;
    const bass=[55,55,65.4,55,49,49,73.4,65.4],lead=[0,3,7,10,7,3,12,7];
    while(this.next<c.currentTime+.2){const s=this.step++,root=bass[(s>>3)%8];
      if(s%2===0)this.tone(root*(s%8===6?2:1),.2,'sawtooth',.035,this.next);
      if(s%4===0)this.tone(120,.12,'sine',.1,this.next,40);
      if(s%4===2)this.tone(6000,.03,'square',.008,this.next);
      if((s>>5)%2&&s%2===1)this.tone(root*4*Math.pow(2,lead[(s>>1)%8]/12),.14,'square',.016,this.next);
      this.next+=.135}}
};
