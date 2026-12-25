'use strict';
// Loaded last: guards that have to sit outside every other hook.
const killOnce=kill;kill=function(f){if(!f.dead)killOnce(f)};
const newRunClean=newRun;newRun=function(){document.body.classList.remove('menu','title');newRunClean();joy=null;$('#ui').classList.remove('wide')};
addEventListener('blur',()=>{joy=null;for(const k in keys)keys[k]=0});
// keep a hand-edited or half-written save from breaking the menus
(()=>{const num=(v,d)=>Number.isFinite(v)?v:d;save.coins=Math.max(0,num(save.coins,0));save.unlocked=Math.min(2,num(save.unlocked,0));save.chapter=Math.min(save.unlocked,Math.max(0,num(save.chapter,0)));
  if(!HEROES[save.hero])save.hero=0;if(!DIFF[save.diff])save.diff=0;if(!PETS[save.pet])save.pet='none';save.gear=save.gear.filter(g=>SLOTS[g.slot]&&RAR[g.r]);trimGear();persist()})();
// Android back button: close or pause things before leaving the app
function appBack(){
  if(state==='cheat'){cheatExit();return true}
  if(state==='play'){pauseScreen();return true}
  if(state==='pause'){if(ui.dataset.screen==='paused')resume();return true}
  if(state==='over'){home();return true}
  if(state==='menu'&&navOn!=='Play'){home();return true}
  return false;
}
home();
