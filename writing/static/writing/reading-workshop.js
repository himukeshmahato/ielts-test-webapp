(function(){
"use strict";
const $=id=>document.getElementById(id);
if(!$("rw-data"))return;
const data=JSON.parse($("rw-data").textContent),prefix="ielts-reading-workshop-v1:"+data.user,progressKey=prefix+":progress";
let progress={};
try{const p=JSON.parse(localStorage.getItem(progressKey)||"{}");if(p&&typeof p==="object"&&!Array.isArray(p))progress=p;}catch(e){}
const rk=(key,id)=>key+":"+id, record=(key,id)=>progress[rk(key,id)]||{};
const state=(key,id)=>{const p=record(key,id);return p.done?"done":p.wrong?"wrong":p.started?"started":"new";};
const labels={done:"Correct",wrong:"Needs retry",started:"In progress",new:"Not started"};
function href(key,id){const u=new URL(data.home_url,location.origin);u.searchParams.set("skill",key);if(id)u.searchParams.set("exercise",id);return u.pathname+u.search;}
function saveProgress(){try{localStorage.setItem(progressKey,JSON.stringify(progress));return true;}catch(e){return false;}}
function el(tag,text,cls){const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n;}
document.querySelectorAll("[data-rw-skill]").forEach(card=>{
 const key=card.dataset.rwSkill,meta=data.cards.find(x=>x.key===key);
 const done=Object.entries(progress).filter(([k,v])=>k.startsWith(key+":")&&v&&v.done).length;
 card.querySelector("progress").value=done;card.querySelector("[data-rw-progress]").textContent=done+" / "+meta.count;
});
if($("rw-resume")){
 const recent=Object.entries(progress).filter(([k,p])=>p&&p.started&&data.cards.some(c=>k.startsWith(c.key+":"))).sort((a,b)=>(b[1].updated||0)-(a[1].updated||0));
 const target=recent.find(([k,p])=>!p.done)||recent[0];
 if(target){const [key,id]=target[0].split(":");$("rw-resume-title").textContent=data.cards.find(c=>c.key===key).title;$("rw-resume-note").textContent=(target[1].title||"Recent exercise")+" · "+(target[1].done?"Revisit a correct exercise":"Continue your recent practice");$("rw-resume").href=href(key,id);$("rw-resume").textContent="Continue practice →";}
}
const list=Array.from(document.querySelectorAll("[data-rw-exercise]"));
if(list.length){
 let page=0;const size=30;
 function filter(reset=false){
  if(reset)page=0;
  const term=$("rw-search").value.trim().toLowerCase(),part=$("rw-part").value,filterValue=$("rw-status-filter").value;
  const matched=list.filter(row=>{
   const s=state(data.key,row.dataset.rwExercise),label=row.querySelector("[data-rw-state]");label.dataset.value=s;label.textContent=labels[s];
   return row.dataset.search.toLowerCase().includes(term)&&(!part||row.dataset.part===part)&&(filterValue==="all"||s===filterValue);
  });
  const pages=Math.max(1,Math.ceil(matched.length/size));page=Math.max(0,Math.min(page,pages-1));
  const visible=new Set(matched.slice(page*size,(page+1)*size));list.forEach(row=>row.hidden=!visible.has(row));
  $("rw-list-count").textContent=matched.length+" of "+list.length+" exercises";
  $("rw-page-label").textContent="Page "+(page+1)+" of "+pages;$("rw-page-prev").disabled=page===0;$("rw-page-next").disabled=page+1>=pages;$("rw-empty").hidden=!!matched.length;
  const target=matched.find(r=>["started","wrong"].includes(state(data.key,r.dataset.rwExercise)))||matched.find(r=>state(data.key,r.dataset.rwExercise)==="new")||matched[0];
  $("rw-continue").hidden=!target;if(target){$("rw-continue").href=target.href;$("rw-continue").textContent="Open exercise →";}
 }
 ["rw-search","rw-part","rw-status-filter"].forEach(id=>$(id).addEventListener(id==="rw-search"?"input":"change",()=>filter(true)));
 $("rw-page-prev").addEventListener("click",()=>{page--;filter();});
 $("rw-page-next").addEventListener("click",()=>{page++;filter();});
 filter();return;
}
if(!data.exercise)return;
const key=rk(data.key,data.exercise),draftKey=prefix+":draft:"+key,form=$("rw-answer-form");
let draft={answer:data.mode==="multi"?[]:"",marked:[],attempts:0,result:null,done:false,elapsed:0};
try{const d=JSON.parse(localStorage.getItem(draftKey)||"null");if(d&&typeof d==="object"&&!Array.isArray(d))draft={...draft,...d};}catch(e){}
if(data.mode==="multi"&&!Array.isArray(draft.answer))draft.answer=[];
if(data.mode!=="multi"&&typeof draft.answer!=="string")draft.answer="";
const marks=Array.from(document.querySelectorAll("[data-mark]")),paras=Array.from(document.querySelectorAll("[data-paragraph]"));
let selected=new Set(Array.isArray(draft.marked)?draft.marked.filter(i=>Number.isInteger(i)&&i>=0&&i<data.paragraph_count):[]);
const originals=paras.map(p=>p.querySelector(".rw-text").textContent);
let busy=false,review=null,elapsed=Math.min(data.seconds,Math.max(0,Number(draft.elapsed)||0)),running=null;
function readAnswer(){
 if(data.mode==="choice")return (form.querySelector('input[name="answer"]:checked')||{}).value||"";
 if(data.mode==="multi")return Array.from(form.querySelectorAll('input[name="answer"]:checked')).map(x=>x.value);
 return $("rw-answer").value;
}
function writeAnswer(value){
 if(data.mode==="multi"||data.mode==="choice")form.querySelectorAll('input[name="answer"]').forEach(x=>x.checked=Array.isArray(value)?value.includes(x.value):value===x.value);
 else $("rw-answer").value=typeof value==="string"?value:"";
}
function used(){return Math.min(data.seconds,elapsed+(running===null?0:(Date.now()-running)/1000));}
function stopTimer(){elapsed=used();running=null;}
function drawClock(){
 const rest=Math.max(0,Math.ceil(data.seconds-used()));
 $("rw-clock").textContent=String(Math.floor(rest/60)).padStart(2,"0")+":"+String(rest%60).padStart(2,"0");
 if(rest===0){elapsed=data.seconds;running=null;$("rw-timer").textContent="Time up";$("rw-timer").disabled=true;}
 else{$("rw-timer").textContent=running!==null?"Pause":elapsed?"Resume timer":"Start timer";$("rw-timer").disabled=false;}
}
function save(){
 draft.answer=readAnswer();draft.marked=Array.from(selected).sort((a,b)=>a-b);draft.elapsed=used();
 const started=!!draft.attempts||!!draft.marked.length||(Array.isArray(draft.answer)?draft.answer.length>0:!!draft.answer.trim())||draft.elapsed>0;
 if(started)progress[key]={title:data.title,started:true,done:!!draft.done,wrong:!!draft.result&&draft.result.correct===false,attempts:draft.attempts,updated:Date.now()};
 else delete progress[key];
 try{localStorage.setItem(draftKey,JSON.stringify(draft));$("rw-save-status").textContent=saveProgress()?"Saved in this browser":"Browser storage unavailable";}catch(e){$("rw-save-status").textContent="Browser storage unavailable";}
}
function renderMarks(){
 marks.forEach(b=>{const i=Number(b.dataset.mark),checked=selected.has(i);b.setAttribute("aria-pressed",String(checked));b.textContent=checked?"Marked ✓":"Mark evidence";b.disabled=!!review||busy;paras[i].dataset.marked=String(checked);});
 $("rw-mark-summary").textContent=selected.size?"Marked: "+Array.from(selected).sort((a,b)=>a-b).map(i=>"Paragraph "+String.fromCharCode(65+i)).join(", "):"No evidence marked (optional).";
}
marks.forEach(b=>b.addEventListener("click",()=>{if(review||busy)return;const i=Number(b.dataset.mark);if(selected.has(i))selected.delete(i);else selected.add(i);renderMarks();save();}));
$("rw-timer").addEventListener("click",()=>{if(running!==null){stopTimer();save();}else if(elapsed<data.seconds)running=Date.now();drawClock();});
setInterval(drawClock,250);
$("rw-font").addEventListener("change",()=>{$("rw-passage").dataset.size=$("rw-font").value;});
$("rw-find").addEventListener("input",()=>{
 const term=$("rw-find").value.trim().toLowerCase();let count=0;
 paras.forEach((p,i)=>{
  const target=p.querySelector(".rw-text"),text=originals[i],lower=text.toLowerCase();target.replaceChildren();
  if(!term){target.textContent=text;return;}
  let pos=0,at;
  while((at=lower.indexOf(term,pos))>=0){target.append(document.createTextNode(text.slice(pos,at)),el("mark",text.slice(at,at+term.length)));pos=at+term.length;count++;}
  target.append(document.createTextNode(text.slice(pos)));
 });
 $("rw-find-count").textContent=term?count+" text match"+(count===1?"":"es"):"";
});
function showResult(result){
 review=result;$("rw-result").hidden=false;
 $("rw-result-title").textContent=result.correct?"Correct":"Review your answer";
 $("rw-result-answer").textContent="Expected: "+result.answer.join(data.mode==="multi"?" and ":" / ");
 $("rw-explanation").textContent=result.message+" "+result.explanation;
 const evidence=new Set(result.evidence),links=$("rw-evidence-links");links.replaceChildren();
 paras.forEach((p,i)=>{const yes=evidence.has(i);p.dataset.evidence=String(yes);p.querySelector(".rw-evidence-label").hidden=!yes;
  if(yes){const b=el("button","Go to paragraph "+String.fromCharCode(65+i),"button button-small button-ghost");b.type="button";b.addEventListener("click",()=>p.scrollIntoView({block:"nearest",behavior:"smooth"}));links.append(b);}
 });
 $("rw-evidence-summary").textContent=result.missing_information?"Not Given: the complete passage neither establishes nor contradicts the exact claim. No evidence paragraph is invented.":"Evidence: "+result.evidence_labels.map(x=>"Paragraph "+x).join(", ")+". Read the highlighted text in context.";
 $("rw-evidence-feedback").textContent=result.evidence_match===true?"Your evidence selection matches the answer reference.":result.evidence_match===false?"Your marked evidence differs from the reference. Compare the highlighted paragraph(s); this does not change your answer score.":"";
 form.querySelectorAll('input[name="answer"][type="radio"], input[name="answer"][type="checkbox"]').forEach(input=>{
  const label=input.closest("label");label.dataset.correct=String(result.answer_values.includes(input.value));label.dataset.wrong=String(input.checked&&!result.answer_values.includes(input.value));
 });
 $("rw-retry").hidden=false;renderMarks();
}
function hideResult(){
 review=null;draft.result=null;draft.done=false;$("rw-result").hidden=true;$("rw-retry").hidden=true;
 paras.forEach(p=>{p.dataset.evidence="false";p.querySelector(".rw-evidence-label").hidden=true;});
 form.querySelectorAll(".rw-choice").forEach(label=>{delete label.dataset.correct;delete label.dataset.wrong;});renderMarks();
}
writeAnswer(draft.answer);
form.addEventListener("input",event=>{
 if(data.mode==="multi"&&readAnswer().length>2){event.target.checked=false;$("rw-check-status").textContent="Select exactly two answers.";}
 if(review)hideResult();save();
});
form.addEventListener("submit",async event=>{
 event.preventDefault();if(busy||review)return;
 const submitted=readAnswer(),marked=Array.from(selected).sort((a,b)=>a-b);
 if(data.mode==="multi"?submitted.length!==2:!String(submitted).trim()){$("rw-check-status").textContent=data.mode==="multi"?"Select exactly two answers.":"Enter or select an answer first.";return;}
 stopTimer();drawClock();busy=true;$("rw-check").disabled=true;renderMarks();$("rw-check-status").textContent="Checking answer…";
 try{
  const res=await fetch(data.review_url,{method:"POST",credentials:"same-origin",headers:{"Content-Type":"application/json","X-CSRFToken":form.querySelector('input[name="csrfmiddlewaretoken"]').value,"Accept":"application/json"},body:JSON.stringify({skill:data.key,exercise:data.exercise,answer:submitted,marked})});
  const payload=await res.json();if(!res.ok||!payload.result)throw Error(payload.error||"Unable to check answer.");
  if(JSON.stringify(submitted)!==JSON.stringify(readAnswer())){$("rw-check-status").textContent="Your answer changed. Check the updated response.";return;}
  draft.attempts++;draft.result=payload.result;draft.done=payload.result.correct===true;showResult(payload.result);save();$("rw-check-status").textContent="";
 }catch(e){$("rw-check-status").textContent=e.message||"Checking is temporarily unavailable.";}
 finally{busy=false;$("rw-check").disabled=false;renderMarks();}
});
$("rw-retry").addEventListener("click",()=>{hideResult();selected.clear();writeAnswer(data.mode==="multi"?[]:"");stopTimer();elapsed=0;drawClock();renderMarks();$("rw-check-status").textContent="New attempt. Read, mark evidence and answer again.";save();});
if(draft.result)showResult(draft.result);renderMarks();drawClock();
window.addEventListener("pagehide",()=>{stopTimer();save();});
document.addEventListener("visibilitychange",()=>{if(document.hidden&&running!==null){stopTimer();drawClock();save();}});
})();
