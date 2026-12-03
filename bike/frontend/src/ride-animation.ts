import {computed} from 'vue';
import './ride-animation.css';

/** A visual response to available telemetry, not a physical route simulation. */
export const RideAnimation = {
 props:['state','online'],
 setup(props:any){
  const live=computed(()=>!!props.online&&!!props.state.running&&!props.state.paused);
  function value(key:string):number|null{
   const metric=props.state.measurements?.[key];
   if(!live.value||!metric?.available||metric.stale||typeof metric.value!=='number'||!Number.isFinite(metric.value)||metric.value<0)return null;
   return metric.value;
  }
  const cadence=computed(()=>value('cadence'));
  const speed=computed(()=>value('speed'));
  const pedaling=computed(()=>cadence.value!==null&&cadence.value>0);
  const moving=computed(()=>speed.value!==null&&speed.value>0);
  const pedalStyle=computed(()=>({'--pedal-duration':(60/Math.max(1,Math.min(200,cadence.value||1)))+'s','animationPlayState':pedaling.value?'running':'paused'}));
  // The wheel animation is illustrative: the bike's speed unit is not yet
  // verified, so it must not be interpreted as a calibrated virtual velocity.
  const motionStyle=computed(()=>({'--wheel-duration':Math.max(.25,Math.min(4,8/Math.max(speed.value||0,1)))+'s','animationPlayState':moving.value?'running':'paused'}));
  const label=computed(()=>{
   if(!props.online)return 'Serververbindung fehlt · keine Live-Animation';
   if(!props.state.running)return 'Trainingsvorschau · keine Live-Animation';
   if(props.state.paused)return 'Pausiert · Animation angehalten';
   if(cadence.value===null&&speed.value===null)return 'Keine aktuellen Bewegungsdaten';
   const pedalingText=cadence.value===null?'Trittfrequenz nicht verfügbar':pedaling.value?'Treten':'Kein Treten gemeldet';
   const speedText=speed.value===null?'Geschwindigkeit nicht verfügbar':moving.value?'Bewegung gemeldet':'Keine Bewegung gemeldet';
   const source=props.state.mode==='demo'?' · Demo, simuliert':props.state.measurements?.speed?.quality==='device_reported_unverified'?' · Geschwindigkeit ungeprüft':'';
   return pedalingText+' · '+speedText+source;
  });
  return {pedalStyle,motionStyle,label};
 },
 template:`<svg class="landscape" viewBox="0 0 900 390" preserveAspectRatio="xMidYMax slice" :aria-label="'Radansicht: '+label" role="img">
  <defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#a1bbab"/><stop offset="1" stop-color="#e5dec1"/></linearGradient><linearGradient id="hill" x2="0" y2="1"><stop stop-color="#3b6b58"/><stop offset="1" stop-color="#153f34"/></linearGradient></defs>
  <rect width="900" height="390" fill="url(#sky)"/><circle cx="720" cy="65" r="40" fill="#f9e2ad"/>
  <path d="M0 210L120 110 220 172 360 70 500 179 650 90 780 161 900 70V390H0Z" fill="#91aa95"/><path d="M0 260L130 171 310 244 460 143 650 235 800 156 900 200V390H0Z" fill="#6e927c"/>
  <path d="M0 290Q180 195 400 270T900 250V390H0Z" fill="url(#hill)"/><path d="M0 385Q260 250 900 345" fill="none" stroke="#d7c8a0" stroke-width="70"/><path d="M0 385Q260 250 900 345" fill="none" stroke="#ecdfbb" stroke-width="2" stroke-dasharray="26 24" class="road" :style="motionStyle"/>
  <g v-for="x in [60,130,745,820]" :key="x" :transform="'translate('+x+',240)'" fill="#244c3c"><path d="M0 0L-16 36H16ZM0 17L-21 52H21Z"/><path d="M-3 40H3V65H-3Z"/></g>
  <g transform="translate(410,245)"><ellipse cx="32" cy="99" rx="100" ry="9" fill="#102c24" opacity=".16"/>
   <g v-for="x in [-34,97]" :key="x" :transform="'translate('+x+',55)'"><g class="wheel" :style="motionStyle"><circle r="39" fill="#c6c4a5" stroke="#17392f" stroke-width="6"/><path d="M-35 0H35M0-35V35M-25-25L25 25M-25 25L25-25" stroke="#52695a" stroke-width="1.5"/></g></g>
   <path d="M-34 55L0-4 38 55H-34L24 7H74L97 55M38 55L74 7 67-14H84M-10-6H13" fill="none" stroke="#f28d4f" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"/>
   <path class="rider-leg rider-leg-back" :style="pedalStyle" d="M8-15L33 8 26 55" fill="none" stroke="#53665b" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>
   <g class="rider-crank" :style="pedalStyle"><circle cx="38" cy="55" r="4" fill="#203c30"/><path d="M26 55H50M22 55H30M46 55H54" stroke="#203c30" stroke-width="4" stroke-linecap="round"/></g>
   <path d="M4-9L19-48 59-57 77-20" fill="none" stroke="#eeceac" stroke-width="12" stroke-linecap="round"/><path d="M16-45L48-63 61-49" fill="none" stroke="#faf0dc" stroke-width="23" stroke-linejoin="round"/><circle cx="65" cy="-81" r="12" fill="#eeceac"/><path d="M50-84Q56-103 78-88" stroke="#e08047" stroke-width="9" fill="none"/>
   <path class="rider-leg rider-leg-front" :style="pedalStyle" d="M8-15L20 13 50 55" fill="none" stroke="#1c322b" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
 </svg><div class="ride-motion-status" role="status">{{label}}</div>`
};
