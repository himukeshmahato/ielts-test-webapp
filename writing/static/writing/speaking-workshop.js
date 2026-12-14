(function(){
"use strict";
const $=id=>document.getElementById(id);
if(!$("sw-data"))return;
const data=JSON.parse($("sw-data").textContent),prefix="ielts-speaking-workshop-v1:"+data.user,progressKey=prefix+":progress";
let progress={};
try{const p=JSON.parse(localStorage.getItem(progressKey)||"{}");if(p&&typeof p==="object"&&!Array.isArray(p))progress=p;}catch(e){}
const rk=(key,id)=>key+":"+id, record=(key,id)=>progress[rk(key,id)]||{};
const state=(key,id)=>{const p=record(key,id);return p.done?"done":p.wrong?"wrong":p.started?"started":"new";};
const labels={done:"Reviewed",wrong:"Needs retry",started:"In progress",new:"Not started"};
function href(key,id){const u=new URL(data.home_url,location.origin);u.searchParams.set("skill",key);if(id)u.searchParams.set("exercise",id);return u.pathname+u.search;}
function saveProgress(){try{localStorage.setItem(progressKey,JSON.stringify(progress));return true;}catch(e){return false;}}
function el(tag,text,cls){const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n;}
document.querySelectorAll("[data-sw-skill]").forEach(card=>{
 const key=card.dataset.swSkill,meta=data.cards.find(x=>x.key===key);
 const done=Object.entries(progress).filter(([k,v])=>k.startsWith(key+":")&&v&&v.done).length;
 card.querySelector("progress").value=done;card.querySelector("[data-sw-progress]").textContent=done+" / "+meta.count;
});
if($("sw-resume")){
 const recent=Object.entries(progress).filter(([k,p])=>p&&p.started&&data.cards.some(c=>k.startsWith(c.key+":"))).sort((a,b)=>(b[1].updated||0)-(a[1].updated||0));
 const target=recent.find(([k,p])=>!p.done)||recent[0];
 if(target){const [key,id]=target[0].split(":");$("sw-resume-title").textContent=data.cards.find(c=>c.key===key).title;$("sw-resume-note").textContent=(target[1].title||"Recent exercise")+" · "+(target[1].done?"Revisit a reviewed exercise":"Continue your recent practice");$("sw-resume").href=href(key,id);$("sw-resume").textContent="Continue practice →";}
}
const list=Array.from(document.querySelectorAll("[data-sw-exercise]"));
if(list.length){
 let page=0;const size=30;
 function filter(reset=false){
  if(reset)page=0;
  const term=$("sw-search").value.trim().toLowerCase(),filterValue=$("sw-status-filter").value;
  const matched=list.filter(row=>{
   const s=state(data.key,row.dataset.swExercise),label=row.querySelector("[data-sw-state]");label.dataset.value=s;label.textContent=labels[s];
   return row.dataset.search.toLowerCase().includes(term)&&(filterValue==="all"||s===filterValue);
  });
  const pages=Math.max(1,Math.ceil(matched.length/size));page=Math.max(0,Math.min(page,pages-1));
  const visible=new Set(matched.slice(page*size,(page+1)*size));list.forEach(row=>row.hidden=!visible.has(row));
  $("sw-list-count").textContent=matched.length+" of "+list.length+" exercises";
  $("sw-page-label").textContent="Page "+(page+1)+" of "+pages;$("sw-page-prev").disabled=page===0;$("sw-page-next").disabled=page+1>=pages;$("sw-empty").hidden=!!matched.length;
  const target=matched.find(r=>["started","wrong"].includes(state(data.key,r.dataset.swExercise)))||matched.find(r=>state(data.key,r.dataset.swExercise)==="new")||matched[0];
  $("sw-continue").hidden=!target;if(target){$("sw-continue").href=target.href;$("sw-continue").textContent="Open exercise →";}
 }
 ["sw-search","sw-status-filter"].forEach(id=>$(id).addEventListener(id==="sw-search"?"input":"change",()=>filter(true)));
 $("sw-page-prev").addEventListener("click",()=>{page--;filter();});
 $("sw-page-next").addEventListener("click",()=>{page++;filter();});
 filter();return;
}
if(!data.exercise)return;
const key=rk(data.key,data.exercise),draftKey=prefix+":draft:"+key,answer=$("sw-answer"),notes=$("sw-notes"),startBtn=$("sw-record"),finish=$("sw-finish"),status=$("sw-record-status"),audio=$("sw-audio");
let draft={answer:"",notes:"",clip:null,reviewed:false,checks:[],history:[],ai:null,attempts:0};
try{const d=JSON.parse(localStorage.getItem(draftKey)||"null");if(d&&typeof d==="object"&&!Array.isArray(d))draft={...draft,...d};}catch(e){}
if(typeof draft.answer!=="string")draft.answer="";
if(!Array.isArray(draft.checks))draft.checks=[];
if(!Array.isArray(draft.history))draft.history=[];
answer.value=draft.answer;if(notes)notes.value=typeof draft.notes==="string"?draft.notes:"";
const checks=Array.from(document.querySelectorAll("[data-sw-check]"));checks.forEach(c=>c.checked=draft.checks.includes(c.value));
let phase="loading",endAt=0,prepEnd=0,busyAI=false,clip=null,interim="",disposed=false,voiceGeneration=0,voicing=false,utterance=null,accepting=null;
const recorder=window.IELTSSpeakingRecorder&&window.IELTSSpeakingRecorder.create({
 sessionKey:prefix+":"+key,
 onLevel:v=>$("sw-meter").value=v,
 onState:event=>{
  if(disposed)return;
  if(event.state==="requesting")status.textContent="Allow microphone access when your browser asks.";
  if(event.state==="recording")status.textContent="Recording your answer…";
  if(event.state==="stopping")status.textContent="Saving recording…";
 },
 onTranscript:event=>{if(!disposed&&["requesting","recording","saving"].includes(phase)){interim=String(event.finalText||"");if(event.interimText)status.textContent="Recording · "+event.interimText;}},
 onError:event=>{if(!disposed)status.textContent=event.message||"Recording needs attention.";},
 onClip:captured=>{if(!disposed&&["requesting","recording","saving"].includes(phase))acceptClip(captured,true).catch(()=>{phase="idle";refresh();status.textContent="Audio captured, but playback could not be loaded.";});}
});
const support=recorder?recorder.supported():{recording:false,transcription:false};
function save(){
 draft.answer=answer.value;draft.notes=notes?notes.value:"";draft.checks=checks.filter(c=>c.checked).map(c=>c.value);
 const started=!!draft.answer.trim()||!!draft.notes.trim()||!!draft.clip||!!draft.history.length;
 if(started)progress[key]={title:data.title,started:true,done:!!draft.reviewed,attempts:draft.attempts,updated:Date.now()};else delete progress[key];
 try{localStorage.setItem(draftKey,JSON.stringify(draft));$("sw-saved").textContent=saveProgress()?"Saved in this browser":"Browser storage unavailable";}catch(e){$("sw-saved").textContent="Browser storage unavailable";}
}
function count(){$("sw-words").textContent=answer.value.trim().split(/\s+/).filter(Boolean).length+" words";}
function invalidate(){
 draft.reviewed=false;checks.forEach(c=>c.checked=false);$("sw-review-status").textContent="";
 if(!draft.ai||draft.ai.answer!==answer.value){$("sw-ai").hidden=true;$("sw-feedback-status").textContent="";}
}
answer.addEventListener("input",()=>{invalidate();count();save();});
if(notes)notes.addEventListener("input",save);checks.forEach(c=>c.addEventListener("change",save));
audio.addEventListener("play",()=>{if(phase!=="idle")audio.pause();});
function refresh(){
 const active=phase==="recording",locked=phase!=="idle";
 startBtn.disabled=locked||busyAI||!support.recording;finish.disabled=!(active||phase==="requesting");
 finish.textContent=phase==="requesting"?"Cancel microphone":"Finish recording";startBtn.textContent=clip?"Record again":"Record answer";
 $("sw-clock").dataset.active=String(active);$("sw-listen").disabled=locked||voicing;$("sw-hear-model").disabled=locked||voicing;$("sw-stop-voice").disabled=!voicing;
 $("sw-transcribe").disabled=locked||!support.transcription;$("sw-delete").disabled=locked||busyAI;$("sw-download").disabled=locked;$("sw-complete").disabled=locked||busyAI;
 if($("sw-feedback"))$("sw-feedback").disabled=locked||busyAI;if($("sw-prep"))$("sw-prep").disabled=locked;
 answer.readOnly=locked;if(!active)$("sw-meter").value=0;
}
async function showClip(captured){
 clip=captured&&captured.blob&&captured.blob.size?captured:null;
 if(!clip){audio.removeAttribute("src");$("sw-playback").hidden=true;return;}
 const url=await recorder.objectURL("answer");if(disposed)return;
 if(url){audio.src=url;$("sw-playback").hidden=false;}
 $("sw-clip-info").textContent=Math.round(clip.durationSeconds||0)+" seconds · "+(clip.saved?"Saved on this device":"Available in this tab only; save audio before leaving.");
}
async function acceptClip(captured,fresh){
 if(!captured||!captured.blob||!captured.blob.size)return false;
 const identity=captured.updatedAt||captured.createdAt;
 if(fresh&&draft.clip&&draft.clip.at===identity){if(accepting)await accepting;return true;}
 if(fresh){
  draft.clip={at:identity,seconds:captured.durationSeconds||0,saved:!!captured.saved};
  answer.value=String(captured.finalText||interim||"").slice(0,5000);draft.ai=null;invalidate();draft.attempts++;count();save();
 }
 accepting=showClip(captured);await accepting;accepting=null;
 if(disposed)return true;phase="idle";endAt=0;refresh();
 status.textContent=clip&&clip.saved?"Recording saved. Listen back and review.":"Recording ready. Save the audio file before leaving if browser storage is unavailable.";
 return true;
}
function tick(){
 if(prepEnd){const remaining=Math.max(0,Math.ceil((prepEnd-Date.now())/1000));$("sw-prep-clock").textContent=remaining+"s";if(!remaining)prepEnd=0;}
 if(phase==="recording"){const remaining=Math.max(0,Math.ceil((endAt-Date.now())/1000));$("sw-clock").textContent=remaining+"s";if(!remaining)stopRecording();}
}
setInterval(tick,200);
if($("sw-prep"))$("sw-prep").addEventListener("click",()=>{if(phase!=="idle")return;prepEnd=Date.now()+data.prep*1000;$("sw-prep").textContent="Restart preparation";tick();});
const synth=window.speechSynthesis,voice=$("sw-voice");
function listVoices(){
 if(!synth)return;const selected=voice.value,all=synth.getVoices().filter(v=>/^en(?:-|$)/i.test(v.lang));
 voice.replaceChildren(new Option("Browser default",""));all.forEach(v=>voice.add(new Option(v.name+" ("+v.lang+")",v.voiceURI)));if(all.some(v=>v.voiceURI===selected))voice.value=selected;
}
if(synth){listVoices();if(synth.addEventListener)synth.addEventListener("voiceschanged",listVoices);}
function stopVoice(message){voiceGeneration++;if(synth)synth.cancel();voicing=false;utterance=null;if(message)$("sw-voice-status").textContent=message;refresh();}
function speak(text){
 if(phase!=="idle")return;
 if(!synth||!window.SpeechSynthesisUtterance){$("sw-voice-status").textContent="This browser has no text-to-speech service.";return;}
 audio.pause();stopVoice();const generation=voiceGeneration;utterance=new SpeechSynthesisUtterance(text);
 const selected=synth.getVoices().find(v=>v.voiceURI===voice.value);utterance.lang=selected?selected.lang:"en-GB";if(selected)utterance.voice=selected;utterance.rate=Number($("sw-rate").value);
 voicing=true;refresh();$("sw-voice-status").textContent="Playing model audio…";
 utterance.onend=()=>{if(generation===voiceGeneration)stopVoice("Playback complete.");};utterance.onerror=()=>{if(generation===voiceGeneration)stopVoice("Audio unavailable. Try another English voice.");};
 try{synth.speak(utterance);}catch(e){stopVoice("Playback unavailable.");}
}
$("sw-listen").addEventListener("click",()=>speak([data.prompt,...data.bullets].join(". ")));
$("sw-hear-model").addEventListener("click",()=>speak(data.model));
$("sw-stop-voice").addEventListener("click",()=>stopVoice("Playback stopped."));
startBtn.addEventListener("click",async()=>{
 if(phase!=="idle"||busyAI||!recorder)return;
 if(clip&&!window.confirm("Record a new answer? Previous audio is replaced only when a new recording is captured. Reviewed transcripts remain in history."))return;
 audio.pause();stopVoice();prepEnd=0;interim="";phase="requesting";refresh();$("sw-clock").textContent=data.seconds+"s";
 window.IELTSSpeakingRecorder.prepareLevels();
 try{
  const started=await recorder.start("answer",{transcription:$("sw-transcribe").checked,language:"en-GB",vad:false});
  if(disposed||phase!=="requesting")return;
  if(!started){phase="idle";refresh();return;}
  phase="recording";endAt=Date.now()+data.seconds*1000;refresh();status.textContent="Recording… finish when ready.";tick();
 }catch(e){phase="idle";refresh();status.textContent=e.message||"Microphone unavailable. You can still practise with a transcript.";}
});
async function stopRecording(){
 if(!["recording","requesting"].includes(phase)||!recorder)return;
 phase="saving";endAt=0;refresh();status.textContent="Finishing recording…";
 try{const captured=await recorder.stop();if(captured&&captured.blob&&captured.blob.size){await acceptClip(captured,true);}else{phase="idle";refresh();status.textContent="No new recording captured. Any previous recording has been kept.";}}
 catch(e){phase="idle";refresh();status.textContent="Recording could not be completed. Try again.";}
}
finish.addEventListener("click",stopRecording);
$("sw-download").addEventListener("click",async()=>{if(clip&&recorder)await recorder.download("answer","speaking-"+data.key+"-"+data.exercise);});
$("sw-delete").addEventListener("click",async()=>{
 if(phase!=="idle"||busyAI||!clip||!window.confirm("Delete this saved audio recording? Your transcript and review history will remain."))return;
 phase="saving";refresh();try{if(await recorder.removeClip("answer")){draft.clip=null;invalidate();await showClip(null);save();status.textContent="Recording deleted.";}}finally{phase="idle";refresh();}
});
function showModel(){$("sw-model").hidden=false;}
$("sw-model-button").addEventListener("click",()=>{showModel();$("sw-model").scrollIntoView({block:"nearest"});});
function renderHistory(){
 const panel=$("sw-history-list");panel.replaceChildren();
 draft.history.slice().reverse().forEach(item=>{if(!item||typeof item.answer!=="string")return;const d=el("details",undefined,"sw-history-row");d.append(el("summary",new Date(item.at).toLocaleString()),el("p",item.answer||"Recording self-review (no transcript)","ww-pre"));if(item.summary)d.append(el("p",item.summary,"muted"));panel.append(d);});$("sw-history").hidden=!panel.children.length;
}
function renderAI(result){
 $("sw-ai-summary").textContent=result.summary;
 const labels={met:"Meets target",partly:"Partly meets target",needs_work:"Needs improvement",unreviewed:"Not assessed"};
 const criteria=$("sw-ai-checks"),corrections=$("sw-ai-corrections");criteria.replaceChildren();corrections.replaceChildren();
 (result.checks||[]).forEach(x=>{const row=el("div",undefined,"ww-ai-check");row.append(el("strong",x.criterion),el("p",labels[x.status]||"Not assessed","ww-ai-label"),el("p",x.reason));criteria.append(row);});
 (result.corrections||[]).forEach(x=>{const row=el("div",undefined,"ww-correction");row.append(el("p","Original: "+x.original),el("p","Better: "+x.replacement),el("p",x.reason,"muted"));corrections.append(row);});
 $("sw-ai-improved").textContent=result.improved_answer||"";$("sw-ai-next").textContent=result.next_step?"Next step: "+result.next_step:"";$("sw-ai").hidden=false;showModel();
}
if($("sw-feedback"))$("sw-feedback").addEventListener("click",async()=>{
 if(busyAI||phase!=="idle")return;
 const submitted=answer.value;if(!submitted.trim()){$("sw-feedback-status").textContent="Enter or correct your transcript first.";answer.focus();return;}
 if(draft.ai&&draft.ai.answer===submitted){renderAI(draft.ai.review);return;}
 busyAI=true;refresh();$("sw-feedback-status").textContent="Reviewing the transcript…";
 try{
  const response=await fetch(data.review_url,{method:"POST",credentials:"same-origin",headers:{"Content-Type":"application/json","X-CSRFToken":$("sw-form").querySelector('input[name="csrfmiddlewaretoken"]').value,"Accept":"application/json"},body:JSON.stringify({skill:data.key,exercise:data.exercise,answer:submitted})});
  const payload=await response.json();if(!response.ok||!payload.review)throw Error(payload.error||"Unable to review transcript.");
  if(submitted!==answer.value){$("sw-feedback-status").textContent="Transcript changed. Request feedback again.";return;}
  draft.ai={answer:submitted,review:payload.review};renderAI(payload.review);save();$("sw-feedback-status").textContent="Review complete. Listen back and revise.";
 }catch(e){$("sw-feedback-status").textContent=e.message||"AI review unavailable.";showModel();}
 finally{busyAI=false;refresh();}
});
$("sw-complete").addEventListener("click",()=>{
 if(phase!=="idle"||busyAI)return;
 if(data.kind==="pronunciation"&&!clip){$("sw-review-status").textContent="Record and listen back before completing a pronunciation drill.";return;}
 if(!clip&&!answer.value.trim()){$("sw-review-status").textContent="Record an answer or enter your transcript first.";return;}
 if(!checks.every(c=>c.checked)){$("sw-review-status").textContent="Complete the checklist after comparing your response.";return;}
 draft.reviewed=true;
 const previous=draft.history[draft.history.length-1],identity=clip?draft.clip&&draft.clip.at:null;
 if(!previous||previous.answer!==answer.value||previous.clip!==identity){draft.history.push({at:Date.now(),answer:answer.value,clip:identity,summary:draft.ai&&draft.ai.answer===answer.value?draft.ai.review.summary:""});draft.history=draft.history.slice(-8);}
 save();renderHistory();$("sw-review-status").textContent="Reviewed and saved. Repeat this exercise or choose the next one.";
});
async function restore(){
 try{
  const stored=recorder?await recorder.getClip("answer"):null;if(disposed)return;
  if(stored){const identity=stored.updatedAt||stored.createdAt;if(!draft.clip||draft.clip.at!==identity){await acceptClip(stored,true);}else await showClip(stored);}
  else if(draft.clip){draft.clip=null;invalidate();save();status.textContent="Saved audio is no longer available. Record again or use the transcript.";}
 }catch(e){status.textContent="Recording storage unavailable; practise with a transcript or record again.";}
 finally{phase="idle";refresh();if(!support.recording)status.textContent="Microphone recording is unavailable in this browser. Transcript-only practice remains available.";}
}
if(draft.ai&&draft.ai.answer===answer.value)renderAI(draft.ai.review);
if(draft.reviewed){showModel();$("sw-review-status").textContent="This response has been reviewed and saved.";}
count();renderHistory();refresh();restore();
window.addEventListener("pagehide",()=>{disposed=true;stopVoice();save();if(recorder)recorder.release();});
document.addEventListener("visibilitychange",()=>{if(document.hidden){stopVoice("Playback stopped when leaving this tab.");if(phase==="recording"||phase==="requesting")stopRecording();}});
})();
