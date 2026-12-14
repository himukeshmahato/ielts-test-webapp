(function(){
"use strict";
const $=id=>document.getElementById(id);
if(!$("lw-data"))return;
const data=JSON.parse($("lw-data").textContent),prefix="ielts-listening-workshop-v1:"+data.user,progressKey=prefix+":progress";
let progress={};
try{const p=JSON.parse(localStorage.getItem(progressKey)||"{}");if(p&&typeof p==="object"&&!Array.isArray(p))progress=p;}catch(e){}
const rk=(key,id)=>key+":"+id, record=(key,id)=>progress[rk(key,id)]||{};
const state=(key,id)=>{const p=record(key,id);return p.done?"done":p.wrong?"wrong":p.started?"started":"new";};
const labels={done:"Correct / reviewed",wrong:"Needs retry",started:"In progress",new:"Not started"};
function href(key,id){const u=new URL(data.home_url,location.origin);u.searchParams.set("skill",key);if(id)u.searchParams.set("exercise",id);return u.pathname+u.search;}
function saveProgress(){try{localStorage.setItem(progressKey,JSON.stringify(progress));return true;}catch(e){return false;}}
function el(tag,text,cls){const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n;}
document.querySelectorAll("[data-lw-skill]").forEach(card=>{
 const key=card.dataset.lwSkill,meta=data.cards.find(x=>x.key===key);
 const done=Object.entries(progress).filter(([k,v])=>k.startsWith(key+":")&&v&&v.done).length;
 card.querySelector("progress").value=done;card.querySelector("[data-lw-progress]").textContent=done+" / "+meta.count;
});
if($("lw-resume")){
 const recent=Object.entries(progress).filter(([k,p])=>p&&p.started&&data.cards.some(c=>k.startsWith(c.key+":"))).sort((a,b)=>(b[1].updated||0)-(a[1].updated||0));
 const target=recent.find(([k,p])=>!p.done)||recent[0];
 if(target){const [key,id]=target[0].split(":");$("lw-resume-title").textContent=data.cards.find(c=>c.key===key).title;$("lw-resume-note").textContent=(target[1].title||"Recent exercise")+" · "+(target[1].done?"Revisit a reviewed clip":"Continue your recent practice");$("lw-resume").href=href(key,id);$("lw-resume").textContent="Continue practice →";}
}
const list=Array.from(document.querySelectorAll("[data-lw-exercise]"));
if(list.length){
 let page=0;const size=30;
 function filter(reset=false){
  if(reset)page=0;
  const term=$("lw-search").value.trim().toLowerCase(),part=$("lw-part").value,filterValue=$("lw-status-filter").value;
  const matched=list.filter(row=>{
   const s=state(data.key,row.dataset.lwExercise),label=row.querySelector("[data-lw-state]");label.dataset.value=s;label.textContent=labels[s];
   return row.dataset.search.toLowerCase().includes(term)&&(!part||row.dataset.part===part)&&(filterValue==="all"||s===filterValue);
  });
  const pages=Math.max(1,Math.ceil(matched.length/size));page=Math.max(0,Math.min(page,pages-1));
  const visible=new Set(matched.slice(page*size,(page+1)*size));list.forEach(row=>row.hidden=!visible.has(row));
  $("lw-list-count").textContent=matched.length+" of "+list.length+" exercises";
  $("lw-page-label").textContent="Page "+(page+1)+" of "+pages;$("lw-page-prev").disabled=page===0;$("lw-page-next").disabled=page+1>=pages;$("lw-empty").hidden=!!matched.length;
  const target=matched.find(r=>["started","wrong"].includes(state(data.key,r.dataset.lwExercise)))||matched.find(r=>state(data.key,r.dataset.lwExercise)==="new")||matched[0];
  $("lw-continue").hidden=!target;if(target){$("lw-continue").href=target.href;$("lw-continue").textContent="Open exercise →";}
 }
 ["lw-search","lw-part","lw-status-filter"].forEach(id=>$(id).addEventListener(id==="lw-search"?"input":"change",()=>filter(true)));
 $("lw-page-prev").addEventListener("click",()=>{page--;filter();});
 $("lw-page-next").addEventListener("click",()=>{page++;filter();});
 filter();return;
}
if(!data.exercise)return;
const key=rk(data.key,data.exercise),draftKey=prefix+":draft:"+key;
let draft={answer:data.mode==="multi"?[]:"",plays:0,attempts:0,result:null,done:false,once:false};
try{const d=JSON.parse(localStorage.getItem(draftKey)||"null");if(d&&typeof d==="object"&&!Array.isArray(d))draft={...draft,...d};}catch(e){}
if(data.mode==="multi"&&!Array.isArray(draft.answer))draft.answer=[];
if(data.mode!=="multi"&&typeof draft.answer!=="string")draft.answer="";
let busy=false,playGeneration=0,playing=false,paused=false,currentUtterance=null,watchdog=null,review=null,recording=false,recordBusy=false,recordGeneration=0,mediaRecorder=null,mediaStream=null,recordURL=null;
const synth=window.speechSynthesis,play=$("lw-play"),pause=$("lw-pause"),stop=$("lw-stop"),rate=$("lw-rate"),voice=$("lw-voice"),once=$("lw-once"),audioStatus=$("lw-audio-status"),audioProgress=$("lw-audio-progress"),form=$("lw-answer-form"),check=$("lw-check");
function readAnswer(){
 if(data.mode==="shadow")return "review";
 if(data.mode==="choice")return (form.querySelector('input[name="answer"]:checked')||{}).value||"";
 if(data.mode==="multi")return Array.from(form.querySelectorAll('input[name="answer"]:checked')).map(x=>x.value);
 return $("lw-answer").value;
}
function writeAnswer(value){
 if(data.mode==="shadow")return;
 if(data.mode==="multi"||data.mode==="choice"){form.querySelectorAll('input[name="answer"]').forEach(x=>x.checked=Array.isArray(value)?value.includes(x.value):value===x.value);}
 else $("lw-answer").value=typeof value==="string"?value:"";
}
function save(){
 draft.answer=readAnswer();draft.once=once.checked;
 const started=!!draft.plays||!!draft.attempts||(Array.isArray(draft.answer)?!!draft.answer.length:data.mode!=="shadow"&&!!draft.answer.trim())||!!draft.done;
 if(started)progress[key]={title:data.title,started:true,done:!!draft.done,wrong:!!draft.result&&draft.result.correct===false,attempts:draft.attempts,updated:Date.now()};
 else delete progress[key];
 try{localStorage.setItem(draftKey,JSON.stringify(draft));$("lw-save-status").textContent=saveProgress()?"Saved in this browser":"Browser storage unavailable";}catch(e){$("lw-save-status").textContent="Browser storage unavailable";}
}
function updateAudio(){
 $("lw-play-count").textContent=draft.plays+" play"+(draft.plays===1?"":"s");
 play.disabled=playing||recording||recordBusy||(once.checked&&draft.plays>0&&!review);
 pause.disabled=!playing;stop.disabled=!playing;pause.textContent=paused?"Resume":"Pause";
 rate.disabled=playing||once.checked;voice.disabled=playing;
 once.disabled=playing||draft.plays>0||recording;
 $("lw-evidence").disabled=playing||recording||recordBusy;
 if($("lw-record"))$("lw-record").disabled=playing||recording||recordBusy;
}
function stopPlayback(message){
 playGeneration++;clearTimeout(watchdog);watchdog=null;playing=false;paused=false;currentUtterance=null;
 if(synth){try{synth.cancel();if(synth.paused)synth.resume();}catch(e){}}
 if(message)audioStatus.textContent=message;updateAudio();
}
function voices(){
 if(!synth)return;
 const selected=voice.value,all=synth.getVoices().filter(v=>/^en(?:-|$)/i.test(v.lang));
 voice.replaceChildren(new Option("Browser default",""));
 all.forEach(v=>voice.add(new Option(v.name+" ("+v.lang+")",v.voiceURI)));
 if(all.some(v=>v.voiceURI===selected))voice.value=selected;
}
if(synth){voices();if(synth.addEventListener)synth.addEventListener("voiceschanged",voices);}
function playLines(lines,countPlay){
 if(recording||recordBusy)return;
 if(!synth||!window.SpeechSynthesisUtterance){audioStatus.textContent="Audio playback is unavailable in this browser. Try another browser with English speech voices.";return;}
 if(countPlay&&once.checked&&draft.plays>0&&!review)return;
 stopPlayback();const generation=playGeneration;
 const available=synth.getVoices().filter(v=>/^en(?:-|$)/i.test(v.lang));
 const selected=available.find(v=>v.voiceURI===voice.value),english=available.filter(v=>/^en-GB/i.test(v.lang)),pool=english.length?english:available;
 let i=0;const speakerMap=new Map();audioProgress.max=lines.length;audioProgress.value=0;playing=true;paused=false;updateAudio();
 let counted=false;
 function next(){
  if(generation!==playGeneration)return;
  if(i>=lines.length){stopPlayback("Playback complete.");audioProgress.value=lines.length;return;}
  const line=lines[i];if(!speakerMap.has(line.speaker))speakerMap.set(line.speaker,speakerMap.size);
  const u=new SpeechSynthesisUtterance(line.text);currentUtterance=u;u.lang="en-GB";u.rate=once.checked?1:Number(rate.value);
  const chosen=selected||pool[speakerMap.get(line.speaker)%Math.max(1,pool.length)];if(chosen){u.voice=chosen;u.lang=chosen.lang;}
  u.onstart=()=>{if(generation!==playGeneration)return;if(countPlay&&!counted){counted=true;draft.plays++;save();updateAudio();}audioStatus.textContent="Playing clip · "+(i+1)+" / "+lines.length;};
  u.onend=()=>{if(generation!==playGeneration)return;clearTimeout(watchdog);if(countPlay&&!counted){counted=true;draft.plays++;save();}i++;audioProgress.value=i;next();};
  u.onerror=()=>{if(generation!==playGeneration)return;stopPlayback("Audio could not play. Try another voice or replay.");};
  // Avoid an indefinitely stuck player when the browser voice service fails.
  watchdog=setTimeout(()=>{if(generation===playGeneration&&!paused)stopPlayback("Audio did not complete. Try another voice or replay.");},Math.max(20000,line.text.length*180));
  try{synth.speak(u);}catch(e){stopPlayback("Audio is unavailable. Try another English voice.");}
 }
 next();
}
play.addEventListener("click",()=>playLines(data.script,true));
pause.addEventListener("click",()=>{if(!synth||!playing)return;try{if(paused){synth.resume();paused=false;clearTimeout(watchdog);const gen=playGeneration;watchdog=setTimeout(()=>{if(gen===playGeneration&&!paused)stopPlayback("Audio did not complete. Try replaying.");},120000);audioStatus.textContent="Resumed.";}else{synth.pause();paused=true;clearTimeout(watchdog);audioStatus.textContent="Paused.";}}catch(e){stopPlayback("Could not pause playback.");}updateAudio();});
stop.addEventListener("click",()=>stopPlayback("Playback stopped."));
once.checked=!!draft.once;once.addEventListener("change",()=>{if(once.checked)rate.value="1";else rate.value="0.85";save();updateAudio();});if(once.checked)rate.value="1";
function showResult(result){
 review=result;$("lw-result").hidden=false;
 $("lw-result-title").textContent=result.correct===null?"Compare your recording":result.correct?"Correct":"Review your answer";
 $("lw-result-answer").textContent=result.correct===null?"Model sentence: "+result.answer.join(" / "):"Expected: "+result.answer.join(data.mode==="multi"?" and ":" / ");
 $("lw-explanation").textContent=result.message+" "+result.explanation;
 const diff=$("lw-diff");diff.replaceChildren();diff.hidden=!Array.isArray(result.alignment);
 if(!diff.hidden){
  result.alignment.forEach(word=>{const span=el("span",undefined,"lw-word");span.dataset.status=word.status;
   if(word.status==="changed"){span.append(el("s",word.given),el("span","→ "+word.expected));}
   else span.textContent=word.status==="missed"?"+"+word.expected:word.status==="extra"?word.given:word.expected;
   span.title=word.status;diff.append(span);
  });
 }
 const transcript=$("lw-transcript");transcript.replaceChildren();
 result.script.forEach((line,i)=>{
  const box=el("div",undefined,"lw-transcript-line");box.dataset.evidence=String(i===result.evidence);
  box.append(el("strong",line.speaker+(i===result.evidence?" · Answer evidence":"")),el("p",line.text));
  const b=el("button","▶ Replay line","button button-small button-ghost");b.type="button";b.addEventListener("click",()=>playLines([line],false));box.append(b);transcript.append(box);
 });
 $("lw-retry").hidden=false;updateAudio();
}
$("lw-evidence").addEventListener("click",()=>{if(review&&review.script[review.evidence])playLines([review.script[review.evidence]],false);});
function hideResult(){review=null;$("lw-result").hidden=true;$("lw-retry").hidden=true;draft.result=null;draft.done=false;updateAudio();}
writeAnswer(draft.answer);
form.addEventListener("input",()=>{
 if(data.mode==="multi"){const checked=Array.from(form.querySelectorAll('input[name="answer"]:checked'));if(checked.length>2){checked[checked.length-1].checked=false;$("lw-check-status").textContent="Select exactly two answers.";}}
 if(review)hideResult();save();
});
form.addEventListener("submit",async event=>{
 event.preventDefault();if(busy||recording||recordBusy)return;
 const submitted=readAnswer();
 if(data.mode==="multi"?submitted.length!==2:!String(submitted).trim()){$("lw-check-status").textContent=data.mode==="multi"?"Select exactly two answers.":"Enter or select an answer first.";return;}
 if(review&&JSON.stringify(submitted)===JSON.stringify(draft.answer))return;
 stopPlayback();busy=true;check.disabled=true;$("lw-check-status").textContent="Checking answer…";
 try{
  const response=await fetch(data.review_url,{method:"POST",credentials:"same-origin",headers:{"Content-Type":"application/json","X-CSRFToken":form.querySelector('input[name="csrfmiddlewaretoken"]').value,"Accept":"application/json"},body:JSON.stringify({skill:data.key,exercise:data.exercise,answer:submitted})});
  const payload=await response.json();if(!response.ok||!payload.result)throw Error(payload.error||"Unable to check answer.");
  if(JSON.stringify(submitted)!==JSON.stringify(readAnswer())){$("lw-check-status").textContent="Your answer changed. Check the updated answer.";return;}
  draft.attempts++;draft.result=payload.result;draft.done=payload.result.correct===true;showResult(payload.result);save();$("lw-check-status").textContent="";
 }catch(e){$("lw-check-status").textContent=e.message||"Checking is temporarily unavailable.";}
 finally{busy=false;check.disabled=false;}
});
$("lw-retry").addEventListener("click",()=>{stopPlayback("Ready to try again.");hideResult();draft.plays=0;writeAnswer(data.mode==="multi"?[]:"");$("lw-check-status").textContent="New attempt. Listen and answer again.";save();updateAudio();});
if(data.mode==="shadow"){
 const rec=$("lw-record"),recStop=$("lw-record-stop"),recStatus=$("lw-record-status"),audio=$("lw-recording");
 function release(){if(mediaStream)mediaStream.getTracks().forEach(t=>t.stop());mediaStream=null;}
 rec.addEventListener("click",async()=>{
  if(recording||recordBusy)return;
  stopPlayback();if(!navigator.mediaDevices||!navigator.mediaDevices.getUserMedia||!window.MediaRecorder){recStatus.textContent="Recording is not available in this browser. You can still repeat aloud and self-review.";return;}
  recordBusy=true;const gen=++recordGeneration;updateAudio();recStatus.textContent="Requesting microphone…";
  try{
   const stream=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:true,noiseSuppression:true,autoGainControl:false}});
   if(gen!==recordGeneration){stream.getTracks().forEach(t=>t.stop());return;}
   mediaStream=stream;const chunks=[];mediaRecorder=new MediaRecorder(stream);
   mediaRecorder.ondataavailable=e=>{if(e.data.size)chunks.push(e.data);};
   mediaRecorder.onerror=()=>{release();recording=false;recStop.disabled=true;updateAudio();recStatus.textContent="Recording failed. Try again.";};
   mediaRecorder.onstop=()=>{release();recording=false;recStop.disabled=true;updateAudio();if(gen!==recordGeneration)return;if(chunks.length){if(recordURL)URL.revokeObjectURL(recordURL);recordURL=URL.createObjectURL(new Blob(chunks,{type:mediaRecorder.mimeType||chunks[0].type}));audio.src=recordURL;audio.hidden=false;recStatus.textContent="Recording ready. Listen back and compare.";}else recStatus.textContent="No recording was captured.";};
   mediaRecorder.start(250);recording=true;recStop.disabled=false;recStatus.textContent="Recording… repeat the model aloud.";
  }catch(e){release();recStatus.textContent="Microphone unavailable. Allow access or repeat aloud without recording.";}
  finally{recordBusy=false;updateAudio();}
 });
 recStop.addEventListener("click",()=>{if(mediaRecorder&&mediaRecorder.state==="recording")mediaRecorder.stop();});
 $("lw-shadow-done").addEventListener("click",()=>{if(!review)return;draft.done=true;save();$("lw-check-status").textContent="Self-review saved. No pronunciation score has been assigned.";});
 window.addEventListener("pagehide",()=>{recordGeneration++;if(mediaRecorder&&mediaRecorder.state!=="inactive")mediaRecorder.stop();release();if(recordURL)URL.revokeObjectURL(recordURL);});
}
if(draft.result)showResult(draft.result);
updateAudio();
window.addEventListener("pagehide",()=>{stopPlayback();save();});
document.addEventListener("visibilitychange",()=>{if(document.hidden&&playing)stopPlayback("Playback stopped when leaving this tab.");});
})();
