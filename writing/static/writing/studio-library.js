(() => {
"use strict";
const root=document.getElementById("studio-library"), A=window.IeltsAssets;if(!root||!A)return;
const key=root.dataset.key,book=root.dataset.book,$=id=>document.getElementById(id);
const status=$("studio-import-status");
function show(message){status.textContent=message}
async function refresh(){
 const tests=A.index(key).tests;
 $("studio-pack-count").textContent=Object.keys(tests).filter(k=>["listening","reading","writing","speaking"].every(s=>tests[k]?.[s]?.pdf)).length;
 const pdf=await A.get(key+":"+book).catch(()=>null);
 $("studio-book-status").textContent=Object.keys(tests).some(k=>k.startsWith(book+"-")&&tests[k]?.writing?.pdf)?"Private test pack installed":pdf?"Book PDF installed · check source page":"Install the prepared study pack or your original PDF once.";
 for(const a of root.querySelectorAll("[data-volume]")){
  const installed=Object.keys(tests).some(k=>k.startsWith(a.dataset.volume+"-")&&tests[k]?.writing?.pdf);
  const dot=a.querySelector(".studio-dot");dot.classList.toggle("ready",installed);dot.setAttribute("aria-label",installed?"Test pack installed":"No indexed pack");
 }
 for(const card of root.querySelectorAll("[data-test]")){
  const id=book+"-"+card.dataset.test,entry=tests[id],state=card.querySelector("[data-test-status]");
  const ready=!!entry?.writing?.pdf;state.textContent=ready?"Ready":pdf?"PDF ready":"Setup needed";state.classList.toggle("ready",ready||!!pdf);
  for(const s of card.querySelectorAll("[data-skill]")){
   const skill=s.dataset.skill,item=entry?.[skill],label=s.querySelector("[data-skill-status]");
   if(item?.pdf)label.textContent=skill==="listening"||skill==="reading"?(item.key?"Paper + answer key":"Paper · key required"):skill==="writing"?"Original task images":"Original speaking prompts";
   else label.textContent=pdf?"Saved book PDF":"Install source";
   try{const result=JSON.parse(localStorage.getItem(key+":result:"+id+":"+skill)||"null");if(result&&typeof result.raw==="number")label.textContent+=" · Last "+result.raw+"/40"}catch(_){}
  }
 }
 $("study-pack-status").textContent=Object.keys(tests).length+" test entries in local index.";
}
function persist(){if(navigator.storage?.persist)navigator.storage.persist().catch(()=>{})}
$("studio-zip").addEventListener("change",async function(){
 const file=this.files[0];if(!file)return;this.disabled=true;persist();
 try{const tests=await A.install(key,file,show);show("Installed successfully · "+Object.keys(tests).length+" test entries. Choose any installed test.");await refresh()}
 catch(e){show("Could not install: "+(e?.message||"Browser storage quota exceeded."))}
 finally{this.disabled=false;this.value=""}
});
$("studio-pdfs").addEventListener("change",async function(){
 const files=[...this.files], entries=[], skipped=[];this.disabled=true;persist();
 for(const file of files){const m=file.name.match(/Cambridge[ _-]*IELTS[ _-]*(\d{1,2})\b/i);if(m&&Number(m[1])>=1&&Number(m[1])<=21&&/\.pdf$/i.test(file.name))entries.push([key+":"+Number(m[1]),file]);else skipped.push(file.name)}
 try{if(!entries.length)throw Error("No recognized Cambridge IELTS book filenames.");await A.putAll(entries);show("Saved "+entries.length+" book PDFs."+ (skipped.length?" Skipped "+skipped.length+" unrecognized filenames.":""));await refresh()}catch(e){show("Could not install PDFs: "+e.message)}finally{this.disabled=false;this.value=""}
});
$("studio-audios").addEventListener("change",async function(){
 const groups=new Map();let skipped=0;this.disabled=true;persist();
 for(const file of this.files){const m=file.name.match(/^b(0?[1-9]|1[0-9]|2[01])-t([1-4])(?:-part([1-4]))?\.(mp3|wav|m4a|ogg|aac)$/i);if(!m){skipped++;continue}const id=Number(m[1])+"-"+m[2],list=groups.get(id)||[];list.push({part:Number(m[3]||0),file});groups.set(id,list)}
 try{
  const entries=[];
  for(const [id,list] of groups){list.sort((a,b)=>a.part-b.part);if(new Set(list.map(x=>x.part)).size!==list.length||list.some(x=>!x.part)&&list.length!==1)throw Error("Ambiguous audio files for "+id);entries.push([key+":audio:"+id,list.map(x=>x.file)])}
  if(!entries.length)throw Error("No matching b19-t1.mp3 filenames.");
  await A.putAll(entries);show("Saved audio for "+entries.length+" tests."+ (skipped?" Skipped "+skipped+" unrecognized files.":""));
 }catch(e){show("Could not save audio: "+e.message)}finally{this.disabled=false;this.value=""}
});
$("study-pack-file").addEventListener("change",async function(){try{const file=this.files[0];if(!file||file.size>2000000)throw Error("Choose a JSON file under 2 MB.");A.mergeIndex(key,JSON.parse(await file.text()));await refresh()}catch(e){$("study-pack-status").textContent="Import failed: "+e.message}});
$("study-pack-clear").addEventListener("click",()=>{if(confirm("Clear the study index? Saved PDF files and recordings stay on this device. Re-import the ZIP to restore the index.")){localStorage.removeItem(key);refresh()}});
if(!Object.keys(A.index(key).tests).length)$("studio-setup").open=true;
refresh().catch(e=>show("Local content status unavailable: "+e.message));
})();