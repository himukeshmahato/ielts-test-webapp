(function(){
"use strict";
const $=id=>document.getElementById(id);
if(!$("ww-data"))return;
const data=JSON.parse($("ww-data").textContent), prefix="ielts-writing-workshop-v1:"+data.user, progressKey=prefix+":progress";
let store={};
try{const parsed=JSON.parse(localStorage.getItem(progressKey)||"{}");if(parsed&&typeof parsed==="object"&&!Array.isArray(parsed))store=parsed;}catch(e){}
const recordKey=(key,ident)=>key+":"+ident;
const records=()=>Object.entries(store).filter(([k,p])=>p&&typeof p==="object"&&k.includes(":"));
function persist(){try{localStorage.setItem(progressKey,JSON.stringify(store));return true;}catch(e){return false;}}
function state(key,ident){const p=store[recordKey(key,ident)];return p&&p.reviewed?"done":p&&p.started?"started":"new";}
function href(key,ident){const url=new URL(data.home_url,location.origin);url.searchParams.set("skill",key);if(ident)url.searchParams.set("exercise",ident);return url.pathname+url.search;}
function node(tag,txt,cls){const el=document.createElement(tag);if(txt!==undefined)el.textContent=txt;if(cls)el.className=cls;return el;}
function updateCatalogue(){
 const taskCards=data.cards.filter(c=>c.task===data.task);
 document.querySelectorAll("[data-skill-card]").forEach(card=>{
  const key=card.dataset.skillCard,meta=taskCards.find(c=>c.key===key);
  if(!meta)return;
  const done=records().filter(([k,p])=>k.startsWith(key+":")&&p.reviewed).length;
  card.querySelector("progress").value=done;
  card.querySelector("[data-skill-progress]").textContent=done+" / "+meta.count;
 });
 if($("ww-task-total")){
  const done=records().filter(([k,p])=>taskCards.some(c=>k.startsWith(c.key+":"))&&p.reviewed).length;
  $("ww-task-total").textContent=done+" reviewed / "+taskCards.reduce((sum,c)=>sum+c.count,0)+" exercises";
 }
 if($("ww-resume-link")){
  const recent=records().filter(([k,p])=>p.started&&taskCards.some(c=>k.startsWith(c.key+":"))).sort((a,b)=>(b[1].updated||0)-(a[1].updated||0));
  const next=recent.find(([k,p])=>!p.reviewed)||recent[0];
  if(next){
   const [key,id]=next[0].split(":");const meta=taskCards.find(c=>c.key===key);
   $("ww-resume-title").textContent=meta.title;
   $("ww-resume-note").textContent=(next[1].title||"Your recent practice")+" · "+(next[1].reviewed?"Revisit your work":"Resume your latest draft");
   $("ww-resume-link").href=href(key,id);$("ww-resume-link").textContent="Continue practice →";
  }
 }
}
updateCatalogue();
const list=Array.from(document.querySelectorAll("[data-exercise]"));
if(list.length){
 function filter(){
  const term=$("ww-search").value.trim().toLowerCase(),kind=$("ww-kind").value,selected=$("ww-status").value;let count=0;
  list.forEach(row=>{
   const s=state(data.key,row.dataset.exercise);row.hidden=!(row.dataset.title.toLowerCase().includes(term)&&(!kind||kind===row.dataset.kind)&&(selected==="all"||selected===s));
   const label=row.querySelector("[data-state]");label.dataset.value=s;label.textContent=s==="done"?"Reviewed":s==="started"?"In progress":"Not started";
   if(!row.hidden)count++;
  });
  $("ww-list-count").textContent=count+" of "+list.length+" exercises";$("ww-empty").hidden=!!count;
  const visible=list.filter(r=>!r.hidden),target=visible.find(r=>state(data.key,r.dataset.exercise)==="started")||visible.find(r=>state(data.key,r.dataset.exercise)==="new")||visible[0];
  const button=$("ww-continue");button.hidden=!target;
  if(target){button.href=target.href;button.textContent=state(data.key,target.dataset.exercise)==="started"?"Continue exercise →":"Open exercise →";}
 }
 ["ww-search","ww-kind","ww-status"].forEach(id=>$(id).addEventListener(id==="ww-search"?"input":"change",filter));
 filter();return;
}
if(!data.exercise)return;
const rk=recordKey(data.key,data.exercise),draftKey=prefix+":draft:"+rk,answer=$("ww-answer"),status=$("ww-saved"),clock=$("ww-clock"),pause=$("ww-pause");
let draft={answer:"",elapsed:0,history:[],reviewedAnswer:"",checks:[],ai:null};
try{const d=JSON.parse(localStorage.getItem(draftKey)||"null");if(d&&typeof d==="object"&&!Array.isArray(d)){draft={...draft,...d};}}catch(e){}
if(typeof draft.answer!=="string")draft.answer="";
if(!Array.isArray(draft.history))draft.history=[];
if(!Array.isArray(draft.checks))draft.checks=[];
let elapsed=Math.min(data.seconds,Math.max(0,Number(draft.elapsed)||0)),startedAt=null,paused=false,busy=false,saveTimeout=null;
answer.value=draft.answer;
const checks=Array.from(document.querySelectorAll("[data-review-check]"));
checks.forEach(c=>c.checked=draft.checks.includes(c.value));
function currentElapsed(){return Math.min(data.seconds,elapsed+(startedAt===null?0:(Date.now()-startedAt)/1000));}
function drawClock(){const remaining=Math.max(0,Math.ceil(data.seconds-currentElapsed()));clock.textContent=String(Math.floor(remaining/60)).padStart(2,"0")+":"+String(remaining%60).padStart(2,"0");
 if(remaining===0){elapsed=data.seconds;startedAt=null;pause.disabled=true;$("ww-timer-note").textContent="Time is up. Continue writing or review your response.";}else pause.disabled=false;
 pause.textContent=paused?"Resume":"Pause";
}
function stopClock(){elapsed=currentElapsed();startedAt=null;}
function setClock(){if(startedAt===null&&!paused&&elapsed<data.seconds)startedAt=Date.now();drawClock();}
function persistDraft(){
 draft.answer=answer.value;draft.elapsed=currentElapsed();draft.checks=checks.filter(c=>c.checked).map(c=>c.value);
 const p={...(store[rk]||{}),title:data.title,started:!!draft.answer.trim()||!!draft.history.length,reviewed:!!draft.answer.trim()&&draft.reviewedAnswer===draft.answer,updated:Date.now()};
 if(p.started)store[rk]=p;else delete store[rk];
 try{localStorage.setItem(draftKey,JSON.stringify(draft));const ok=persist();status.textContent=ok?"Saved in this browser":"Browser storage unavailable";}catch(e){status.textContent="Browser storage unavailable";}
}
function saveSoon(){status.textContent="Saving draft…";clearTimeout(saveTimeout);saveTimeout=setTimeout(persistDraft,200);}
function countWords(){$("ww-words").textContent=answer.value.trim().split(/\s+/).filter(Boolean).length+" words";}
function showModel(){$("ww-model").hidden=false;}
function renderHistory(){
 const panel=$("ww-history"),target=$("ww-history-list");target.replaceChildren();
 draft.history.slice().reverse().forEach(item=>{
  if(!item||typeof item.answer!=="string")return;
  const detail=node("details",undefined,"ww-history-row");
  const date=Number.isFinite(item.at)?new Date(item.at).toLocaleString():"Earlier review";
  detail.append(node("summary",date+" · "+item.answer.trim().split(/\s+/).filter(Boolean).length+" words"),node("p",item.answer,"ww-pre"));
  if(item.ai&&typeof item.ai.summary==="string")detail.append(node("p","AI: "+item.ai.summary));
  target.append(detail);
 });panel.hidden=!target.children.length;
}
function renderAI(review,submitted){
 const panel=$("ww-ai");
 if(!review||typeof review.summary!=="string")return;
 $("ww-ai-summary").textContent=review.summary;
 const labels={met:"Meets target",partly:"Partly meets target",needs_work:"Needs improvement",unreviewed:"Not assessed"};
 const checkPanel=$("ww-ai-checks");checkPanel.replaceChildren();
 (review.checks||[]).forEach(item=>{
  const line=node("div",undefined,"ww-ai-check");line.append(node("strong",item.criterion),node("p",labels[item.status]||"Not assessed","ww-ai-label"),node("p",item.reason));checkPanel.append(line);
 });
 const annotations=$("ww-ai-annotated"),corrections=$("ww-ai-corrections");annotations.replaceChildren();corrections.replaceChildren();
 const spans=[];
 (review.corrections||[]).forEach(item=>{
  if(typeof item.original!=="string"||!item.original)return;
  const start=submitted.indexOf(item.original);if(start<0)return;
  const end=start+item.original.length;
  if(!spans.some(s=>start<s.end&&end>s.start))spans.push({start,end});
  const row=node("div",undefined,"ww-correction");
  row.append(node("p","Original: "+item.original),node("p","Better: "+item.replacement),node("p",item.reason,"muted"));
  corrections.append(row);
 });
 if(spans.length){
  annotations.append(node("h4","Your response with corrections marked"));const marked=node("p",undefined,"ww-annotated");let last=0;
  spans.sort((a,b)=>a.start-b.start).forEach(s=>{marked.append(document.createTextNode(submitted.slice(last,s.start)),node("mark",submitted.slice(s.start,s.end)));last=s.end;});
  marked.append(document.createTextNode(submitted.slice(last)));annotations.append(marked);
 }
 if(corrections.children.length)corrections.prepend(node("h4","Specific corrections"));
 $("ww-ai-improved").textContent=review.improved_answer||"";
 $("ww-ai-next").textContent=review.next_step?"Next step: "+review.next_step:"";
 panel.hidden=false;
}
function invalidateReview(){
 if(draft.reviewedAnswer!==answer.value){checks.forEach(c=>c.checked=false);$("ww-review-status").textContent="";}
 if(draft.ai&&draft.ai.answer!==answer.value){$("ww-ai").hidden=true;$("ww-feedback-status").textContent="";}
}
answer.addEventListener("input",()=>{countWords();setClock();invalidateReview();saveSoon();});
checks.forEach(c=>c.addEventListener("change",saveSoon));
pause.addEventListener("click",()=>{if(startedAt!==null){stopClock();paused=true;}else{paused=false;if(answer.value.trim())setClock();}drawClock();persistDraft();});
$("ww-reset").addEventListener("click",()=>{elapsed=0;startedAt=null;paused=false;drawClock();$("ww-timer-note").textContent="Timer starts when you begin typing. You can keep writing after time expires.";persistDraft();});
$("ww-model-button").addEventListener("click",()=>{showModel();$("ww-model").scrollIntoView({block:"nearest",behavior:"smooth"});});
$("ww-complete").addEventListener("click",()=>{
 if(!answer.value.trim()){$("ww-review-status").textContent="Write your own response first.";answer.focus();return;}
 if(!checks.every(c=>c.checked)){$("ww-review-status").textContent="Compare your response with the model and complete the checklist.";return;}
 stopClock();paused=true;drawClock();draft.reviewedAnswer=answer.value;
 if(!draft.history.length||draft.history[draft.history.length-1].answer!==answer.value){
  draft.history.push({answer:answer.value,at:Date.now(),ai:draft.ai&&draft.ai.answer===answer.value?draft.ai.review:null});
  draft.history=draft.history.slice(-8);
 }
 persistDraft();renderHistory();$("ww-review-status").textContent="Reviewed and saved. You can revise this answer or go to the next exercise.";
});
$("ww-feedback").addEventListener("click",async()=>{
 if(busy)return;
 const submitted=answer.value;
 if(!submitted.trim()){$("ww-feedback-status").textContent="Write your answer before requesting feedback.";answer.focus();return;}
 if(draft.ai&&draft.ai.answer===submitted){renderAI(draft.ai.review,submitted);showModel();$("ww-feedback-status").textContent="Showing saved feedback.";return;}
 stopClock();paused=true;drawClock();persistDraft();busy=true;$("ww-feedback").disabled=true;
 $("ww-feedback-status").textContent="Reviewing your response with your configured AI provider…";
 try{
  const token=$("ww-form").querySelector('input[name="csrfmiddlewaretoken"]').value;
  const response=await fetch(data.review_url,{method:"POST",credentials:"same-origin",headers:{"Content-Type":"application/json","X-CSRFToken":token,"Accept":"application/json"},body:JSON.stringify({skill:data.key,exercise:data.exercise,answer:submitted})});
  const result=await response.json();
  if(!response.ok||!result.review)throw Error(result.error||"AI review is unavailable.");
  draft.ai={answer:submitted,review:result.review};
  if(answer.value===submitted){renderAI(result.review,submitted);showModel();$("ww-feedback-status").textContent="Review complete. Compare, revise and save your answer.";}
  else $("ww-feedback-status").textContent="Feedback arrived for your previous text. Request feedback again for the revised answer.";
  persistDraft();
 }catch(e){$("ww-feedback-status").textContent=e.message||"AI review is unavailable. Use the model answer.";showModel();}
 finally{busy=false;$("ww-feedback").disabled=false;}
});
if(draft.ai&&draft.ai.answer===answer.value){renderAI(draft.ai.review,answer.value);showModel();}
if(draft.reviewedAnswer&&draft.reviewedAnswer===answer.value){showModel();$("ww-review-status").textContent="This response has been reviewed and saved.";}
if(draft.answer.trim()&&elapsed>0)paused=true;
countWords();drawClock();renderHistory();
setInterval(drawClock,250);
window.addEventListener("pagehide",()=>{clearTimeout(saveTimeout);stopClock();persistDraft();});
document.addEventListener("visibilitychange",()=>{if(document.hidden&&startedAt!==null){stopClock();paused=true;drawClock();persistDraft();}});
})();
