import {ref, computed, watch, onMounted, onUnmounted, nextTick} from 'vue';
import './functional-training.css';

// A schedule is a sequence of positive-length phases; the final rest is
// deliberately configurable because 10 × (90 s + 30 s) includes ten rests.
export type FunctionalSettings = {warmupMinutes:number, exerciseSeconds:number, restSeconds:number, rounds:number, cooldownMinutes:number, exercisesEnabled:boolean, exercises:string, sound:boolean, soundVolume:number, restAfterLast:boolean};
type Phase = {kind:string, name:string, durationSeconds:number, round?:number, exercise?:string};
export const functionalDefaults: FunctionalSettings = {warmupMinutes:5, exerciseSeconds:90, restSeconds:30, rounds:10, cooldownMinutes:5, exercisesEnabled:false, exercises:'Aufstehen und Hinsetzen vom stabilen Stuhl\nWandliegestütze\nMarschieren am Platz\nLangsames Knieheben\nWadenheben', sound:true, soundVolume:100, restAfterLast:true};

function numberInRange(value:any, min:number, max:number, integer=false): number {
 const n=Number(value);
 if(value==='' || value===null || !Number.isFinite(n) || n<min || n>max || (integer && !Number.isInteger(n))) throw new Error('Bitte gültige Zeiten und eine Rundenzahl zwischen 1 und 100 eingeben.');
 return n;
}
export function buildFunctionalPhases(settings:FunctionalSettings): Phase[] {
 const warmup=Math.round(numberInRange(settings.warmupMinutes,0,120)*60);
 const work=numberInRange(settings.exerciseSeconds,1,7200,true);
 const rest=numberInRange(settings.restSeconds,0,7200,true);
 const rounds=numberInRange(settings.rounds,1,100,true);
 const cooldown=Math.round(numberInRange(settings.cooldownMinutes,0,120)*60);
 const names=String(settings.exercises||'').split(/\r?\n/).map(x=>x.trim()).filter(Boolean).slice(0,100);
 if(settings.exercisesEnabled && !names.length) throw new Error('Bitte mindestens eine Übung eintragen oder den reinen Timer wählen.');
 const result:Phase[]=[];
 if(warmup)result.push({kind:'warmup',name:'Aufwärmen',durationSeconds:warmup});
 for(let round=1;round<=rounds;round++){
  const exercise=settings.exercisesEnabled ? names[(round-1)%names.length] : '';
  result.push({kind:'work',name:'Übung',durationSeconds:work,round,...(exercise?{exercise}:{})});
  if(rest && (round<rounds || settings.restAfterLast))result.push({kind:'rest',name:'Pause',durationSeconds:rest,round});
 }
 if(cooldown)result.push({kind:'cooldown',name:'Cool-down',durationSeconds:cooldown});
 return result;
}
export function functionalPhaseAt(phases:Phase[], elapsedMs:number) {
 const elapsed=Math.max(0,Number.isFinite(elapsedMs)?elapsedMs:0);
 const total=phases.reduce((sum,p)=>sum+p.durationSeconds*1000,0);
 let offset=0;
 for(let index=0;index<phases.length;index++){
  const end=offset+phases[index].durationSeconds*1000;
  if(elapsed<end)return {phase:phases[index],index,remainingMs:end-elapsed,totalRemainingMs:total-elapsed,complete:false};
  offset=end;
 }
 return {phase:null,index:phases.length,remainingMs:0,totalRemainingMs:0,complete:true};
}
function readSettings():FunctionalSettings {
 try { const saved=JSON.parse(localStorage.getItem('functional-timer-settings')||'{}'); const value={...functionalDefaults,...saved}; if(typeof value.soundVolume!=='number'||!Number.isFinite(value.soundVolume)||value.soundVolume<0||value.soundVolume>100)value.soundVolume=functionalDefaults.soundVolume; buildFunctionalPhases(value); return value; }
 catch { return {...functionalDefaults}; }
}
const timeText=(ms:number)=>{const s=Math.max(0,Math.ceil(ms/1000));return `${String(Math.floor(s/60)).padStart(2,'0')}:${String(s%60).padStart(2,'0')}`;};

export const FunctionalTraining = {
 props:['powerSettings'], emits:['open-settings'],
 setup(){
  const settings=ref<FunctionalSettings>(readSettings()), clockElement=ref<HTMLElement|null>(null);
  const phases=ref<Phase[]>([]), elapsed=ref(0), status=ref('idle'), error=ref(''), audioMessage=ref(''), wakeMessage=ref('');
  let startedAt=0, carriedMs=0, interval:ReturnType<typeof setInterval>|null=null, lastIndex=-1, lastSecond=-1, context:any=null, wake:any=null, wakeGeneration=0, mounted=true;
  const running=computed(()=>status.value==='running');
  const locked=computed(()=>status.value==='running'||status.value==='paused');
  const preview=computed(()=>{try{return buildFunctionalPhases(settings.value);}catch{return [] as Phase[];}});
  const scheduled=computed(()=>locked.value||status.value==='done'?phases.value:preview.value);
  const current=computed(()=>functionalPhaseAt(scheduled.value,elapsed.value));
  const totalMs=computed(()=>scheduled.value.reduce((sum,p)=>sum+p.durationSeconds*1000,0));
  const percent=computed(()=>totalMs.value?Math.min(100,Math.max(0,elapsed.value/totalMs.value*100)):0);
  watch(settings,(value)=>{if(status.value==='done')reset();try{localStorage.setItem('functional-timer-settings',JSON.stringify(value));}catch{}},{deep:true});
  function beep(kind='change'){
   if(!settings.value.sound||!settings.value.soundVolume||!context||context.state!=='running')return;
   try{const osc=context.createOscillator(),gain=context.createGain(),now=context.currentTime;osc.type='sine';osc.frequency.value=kind==='done'?880:kind==='count'?600:760;gain.gain.setValueAtTime(.0001,now);gain.gain.exponentialRampToValueAtTime(.12*Math.max(0,Math.min(100,settings.value.soundVolume))/100,now+.015);gain.gain.exponentialRampToValueAtTime(.0001,now+(kind==='done'?.45:.16));osc.connect(gain);gain.connect(context.destination);osc.start(now);osc.stop(now+(kind==='done'?.46:.17));}catch{audioMessage.value='Ton konnte nicht abgespielt werden.';}
  }
  async function enableAudio(){
   if(!settings.value.sound){audioMessage.value='Ton ist ausgeschaltet.';return;}
   if(!settings.value.soundVolume){audioMessage.value='Signallautstärke steht auf 0 %.';return;}
   try{const Audio=(window as any).AudioContext||(window as any).webkitAudioContext;if(!Audio){audioMessage.value='Dieser Browser unterstützt den Timer-Ton nicht.';return;}if(!context)context=new Audio();await context.resume();if(context.state!=='running'){audioMessage.value='Ton konnte nicht aktiviert werden. Bitte Lautstärke und Browser prüfen.';return;}audioMessage.value='Ton aktiviert.';beep('change');}catch{audioMessage.value='Ton konnte nicht aktiviert werden. Bitte Lautstärke und Browser prüfen.';}
  }
  async function releaseWake(){wakeGeneration++;const lock=wake;wake=null;if(lock)try{await lock.release();}catch{}}
  async function requestWake(){
   if(!running.value||document.visibilityState==='hidden')return;
   const api=(navigator as any).wakeLock;
   if(!api?.request){wakeMessage.value='Bildschirm-Wachhalten wird von diesem Browser nicht unterstützt.';return;}
   const generation=++wakeGeneration;
   try{const lock=await api.request('screen');if(!running.value||!mounted||generation!==wakeGeneration){await lock.release();return;}wake=lock;wakeMessage.value='Bildschirm bleibt während des Timers nach Möglichkeit eingeschaltet.';lock.addEventListener('release',()=>{if(wake===lock){wake=null;if(running.value)wakeMessage.value='Bildschirm-Wachhalten wurde beendet; der Bildschirm kann sich abschalten.';}});}
   catch{wakeMessage.value='Bildschirm konnte nicht wach gehalten werden.';}
  }
  function clearTimer(){if(interval){clearInterval(interval);interval=null;}}
  function tick(){
   if(!running.value)return;
   elapsed.value=Math.min(totalMs.value,carriedMs+Math.max(0,performance.now()-startedAt));
   const next=current.value;
   if(next.complete){clearTimer();status.value='done';beep('done');void releaseWake();return;}
   const seconds=Math.ceil(next.remainingMs/1000);
   if(next.index!==lastIndex){if(lastIndex>=0)beep('change');lastIndex=next.index;lastSecond=seconds;}
   else if(seconds!==lastSecond){if(seconds<=3&&seconds>0)beep('count');lastSecond=seconds;}
  }
  function start(){
   try{phases.value=buildFunctionalPhases(settings.value);}catch(e:any){error.value=e.message;return;}
   error.value='';elapsed.value=0;carriedMs=0;lastIndex=-1;lastSecond=-1;status.value='running';startedAt=performance.now();
   void enableAudio();void requestWake();tick();clearTimer();interval=setInterval(tick,200);
   void nextTick(()=>clockElement.value?.scrollIntoView({block:'start',behavior:'smooth'}));
  }
  function pause(){if(!running.value)return;tick();if(!running.value)return;carriedMs=elapsed.value;status.value='paused';clearTimer();void releaseWake();}
  function resume(){if(status.value!=='paused')return;status.value='running';startedAt=performance.now();void enableAudio();void requestWake();tick();clearTimer();interval=setInterval(tick,200);}
  function reset(){clearTimer();void releaseWake();status.value='idle';elapsed.value=0;carriedMs=0;lastIndex=-1;lastSecond=-1;error.value='';}
  function visibility(){if(document.visibilityState==='visible'&&running.value){tick();if(running.value&&!wake)void requestWake();}}
  onMounted(()=>document.addEventListener('visibilitychange',visibility));
  onUnmounted(()=>{mounted=false;clearTimer();void releaseWake();document.removeEventListener('visibilitychange',visibility);if(context)void context.close();});
  return {settings,status,error,audioMessage,wakeMessage,running,locked,current,totalMs,percent,timeText,start,pause,resume,reset,enableAudio,clockElement};
 },
 template:`<section class="functional-training" aria-label="Funktionales Training">
  <div class="functional-intro card"><div><p class="eyebrow">DEIN INTERVALL-TIMER</p><h2>Funktionales Training</h2><p>Trainiere mit eigenen Zeiten und optionalen Übungsideen. Der Timer ist unabhängig vom Daum.</p><p v-if="powerSettings?.available&&powerSettings?.enabled" class="functional-warning">Die Daum-Abschaltautomatik ist eingeschaltet: Nach 5 Minuten ohne Daum-LAN fährt der Pi herunter, auch während dieses Timers. Du kannst sie in den <button class="text-button" @click="$emit('open-settings')">Einstellungen</button> ausschalten.</p></div></div>
  <section v-if="!locked" class="card functional-options"><h3>Dein Ablauf</h3><div class="functional-fields">
   <label>Aufwärmen (Minuten)<input aria-label="Aufwärmen in Minuten" type="number" min="0" max="120" step="0.5" v-model.number="settings.warmupMinutes" :disabled="locked"></label>
   <label>Übung (Sekunden)<input aria-label="Übung in Sekunden" type="number" min="1" max="7200" step="1" v-model.number="settings.exerciseSeconds" :disabled="locked"></label>
   <label>Pause (Sekunden)<input aria-label="Pause in Sekunden" type="number" min="0" max="7200" step="1" v-model.number="settings.restSeconds" :disabled="locked"></label>
   <label>Runden<input aria-label="Anzahl Runden" type="number" min="1" max="100" step="1" v-model.number="settings.rounds" :disabled="locked"></label>
   <label>Cool-down (Minuten)<input aria-label="Cool-down in Minuten" type="number" min="0" max="120" step="0.5" v-model.number="settings.cooldownMinutes" :disabled="locked"></label>
  </div><label class="functional-checkbox"><input type="checkbox" v-model="settings.restAfterLast" :disabled="locked"> Pause auch nach der letzten Übung</label>
   <label class="functional-checkbox"><input type="checkbox" v-model="settings.exercisesEnabled" :disabled="locked"> Übungen vorschlagen</label>
   <div v-if="settings.exercisesEnabled" class="functional-exercises"><label>Übungen – eine pro Zeile<textarea aria-label="Übungen – eine pro Zeile" v-model="settings.exercises" maxlength="4000" rows="5" :disabled="locked"></textarea></label><p>Die Vorschläge wechseln pro Runde. Du kannst sie frei ändern.</p></div>
   <p v-else>Reiner Timer – ohne vorgegebene Übungen.</p><p v-if="!locked">Gesamtdauer: <strong>{{timeText(totalMs)}}</strong></p><p v-if="error" class="alert" role="alert">{{error}}</p>
  </section>
  <section ref="clockElement" class="functional-clock card" :class="['phase-'+(current.phase?.kind||status),{'timer-active':locked}]" aria-label="Intervall-Timer">
   <p class="eyebrow">{{status==='idle'?'BEREIT':status==='paused'?'PAUSIERT':status==='done'?'ABGESCHLOSSEN':'JETZT'}}</p>
   <h2>{{status==='done'?'Training abgeschlossen':current.phase?.name||'Timer einstellen'}}</h2><p class="functional-round" v-if="current.phase?.round">Runde {{current.phase.round}} von {{settings.rounds}}</p>
   <p class="functional-exercise-name" v-if="current.phase?.exercise">{{current.phase.exercise}}</p>
   <div class="functional-time" aria-label="Verbleibende Zeit">{{timeText(current.remainingMs)}}</div><p>Gesamt verbleibend {{timeText(current.totalRemainingMs)}}</p>
   <div class="functional-progress" role="progressbar" aria-label="Trainingsfortschritt" :aria-valuenow="Math.round(percent)" aria-valuemin="0" aria-valuemax="100"><span :style="{width:percent+'%'}"></span></div>
   <div class="functional-actions"><button v-if="status==='idle'||status==='done'" class="button primary" @click="start">Timer starten</button><button v-if="status==='running'" class="button secondary" @click="pause">Timer pausieren</button><button v-if="status==='paused'" class="button primary" @click="resume">Timer fortsetzen</button><button v-if="status!=='idle'" class="button secondary" @click="reset">Timer zurücksetzen</button></div>
   <div class="functional-sound"><label class="functional-checkbox"><input type="checkbox" v-model="settings.sound" @change="enableAudio"> Signaltöne</label><button class="button secondary" :disabled="!settings.sound" @click="enableAudio">Ton testen</button><label class="functional-volume">Signallautstärke {{settings.soundVolume}} % <input type="range" min="0" max="100" step="5" v-model.number="settings.soundVolume" :disabled="!settings.sound" aria-label="Signallautstärke" @change="enableAudio"></label><span role="status">{{audioMessage}}</span></div>
   <p class="functional-note">Der Ton kommt von diesem Gerät: Startest du den Timer auf dem Handy, ertönt er dort. Wenn du nichts hörst, prüfe die Gerätelautstärke und den Lautlos-Modus. Bei gesperrtem Bildschirm oder im Hintergrund können Töne verzögert sein.</p><p v-if="wakeMessage" class="functional-note">{{wakeMessage}}</p>
  </section>
 </section>`
};
