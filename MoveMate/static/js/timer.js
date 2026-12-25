(()=>{const $=i=>document.getElementById(i),el=$('time'),ring=$('ring'),mins=$('mins'),fin=$('finish'),ins=$('instr');if(!el)return;
const TXT={stand:'Stand with your legs apart, put a hand on your hip. Stretch the other arm over your head to the side.',floor:'Lie on your back, hug your knees to your chest, then slowly extend your legs and breathe deeply.'};
let total=Math.max(1,+mins.value)*60,rem=total,end=0,iv=null,saved=false;ins.textContent=TXT[CFG.stype]||TXT.stand;
const fmt=s=>String(Math.floor(s/60)).padStart(2,'0')+':'+String(s%60).padStart(2,'0');
const draw=()=>{el.textContent=fmt(rem);ring.style.setProperty('--v',100*(total-rem)/total)};
const stop=()=>{clearInterval(iv);iv=null};
function tick(){rem=Math.max(0,Math.ceil((end-Date.now())/1000));draw();if(!rem){stop();done()}}
function start(){if(iv||rem<=0)return;end=Date.now()+rem*1000;iv=setInterval(tick,250);if(window.Notification&&Notification.permission==='default'&&CFG.browser)Notification.requestPermission()}
function done(){toast('Break time! Stand up and stretch.');fin.classList.remove('d-none');
 if(CFG.browser&&window.Notification&&Notification.permission==='granted')new Notification('MoveMate',{body:'Time for a movement break!'});
 if(CFG.sound){try{const c=new AudioContext(),o=c.createOscillator();o.connect(c.destination);o.frequency.value=528;o.start();o.stop(c.currentTime+.4)}catch(e){}}}
function reset(){stop();total=Math.max(1,+mins.value||1)*60;rem=total;saved=false;fin.classList.add('d-none');draw()}
$('start').onclick=start;$('pause').onclick=()=>{if(iv){tick();stop()}};$('reset').onclick=reset;mins.onchange=reset;
$('skip').onclick=()=>{reset();toast('Break skipped')};
$('postpone').onclick=()=>{if(iv){end+=3e5;total+=300;tick()}else{if(!rem)total=0;rem+=300;total+=300;fin.classList.add('d-none');draw()}toast('Postponed 5 minutes')};
document.addEventListener('visibilitychange',()=>{if(iv)tick()});
fin.onclick=async()=>{if(saved)return;saved=true;try{await api('/api/breaks/complete',{minutes:Math.max(1,Math.round(total/60))});toast('Break saved!')}catch(e){saved=false;toast(e.message,false)}};
window.loadTimer=(m,auto,t,name)=>{mins.value=m;reset();ins.textContent=TXT[t]||TXT.stand;$('rname').textContent=name||'';if(auto)start();ring.scrollIntoView({behavior:'smooth',block:'center'})};
draw()})();
