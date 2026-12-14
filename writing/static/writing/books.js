(() => {
"use strict";
const $=id=>document.getElementById(id), root=$("book-workspace");
if(!root)return;
const {storage,skill,mode,book,test}=root.dataset, simulation=mode==="simulation";
const A=window.IeltsAssets, packKey=root.dataset.pack, testKey=book+"-"+test;
const assetKey=path=>packKey+":asset:"+path, mediaUrls=[];
const sourceStatus=$("studio-source-status");
function sourceMessage(message){if(sourceStatus)sourceStatus.textContent=message}
function objectUrl(blob){const url=URL.createObjectURL(blob);mediaUrls.push(url);return url}
const fields=[...root.querySelectorAll("[data-question],[data-save]")], notes=$("book-notes"), keyBox=$("book-key");
let draft={};try{draft=JSON.parse(localStorage.getItem(storage)||"{}")||{}}catch(_){}
const task=$("book-task");if(task && ["both","1","2"].includes(draft.task))task.value=draft.task;
let entry=null;
try{entry=JSON.parse(localStorage.getItem(root.dataset.pack)||"{}").tests?.[book+"-"+test]||null}catch(_){}
const defaults=skill==="writing"?entry?.writing:skill==="speaking"?{speaking_prompt:entry?.speaking?.prompt}:null;
if(entry?.[skill])$("book-pack-status").textContent="Private study pack available for this test.";
else $("book-pack-status").textContent="No imported content for this test; use the original PDF.";
if(entry?.pages?.[skill])$("book-page").value=entry.pages[skill];
let started=Number(draft.started)||0, finished=!!draft.finished, baseMinutes=Number(root.dataset.minutes);
function minutes(){return task?(task.value==="1"?20:task.value==="2"?40:60):baseMinutes}
function fieldKey(f){return f.dataset.question||f.name}
fields.forEach(f=>{
 if(!f.value && typeof draft.fields?.[fieldKey(f)]==="string")f.value=draft.fields[fieldKey(f)];
 if(!f.value && typeof defaults?.[fieldKey(f)]==="string")f.value=defaults[fieldKey(f)];
});
if(notes)notes.value=draft.notes||"";
if(keyBox)keyBox.value=draft.key||entry?.[skill]?.key||"";
if($("studio-key-ready"))$("studio-key-ready").textContent=keyBox?.value?"Imported answer key is ready. Click Mark answers after finishing.":"No machine-readable key is installed for this test. Paste the original key to mark answers.";
function save(){
 try{
 localStorage.setItem(storage,JSON.stringify({fields:Object.fromEntries(fields.map(f=>[fieldKey(f),f.value])),notes:notes?.value||"",key:keyBox?.value||"",started,finished,task:task?.value}));
 $("book-save-status").textContent="Local draft saved.";
 }catch(_){$("book-save-status").textContent="Local storage unavailable; keep this tab open."}
}
function refresh(){
 const qs=fields.filter(f=>f.dataset.question);
 if($("book-count"))$("book-count").textContent=qs.filter(f=>f.value.trim()).length+"/40";
 qs.forEach(f=>{const chip=$("book-chip-"+f.dataset.question);if(chip)chip.classList.toggle("done",!!f.value.trim())});
 fields.filter(f=>f.dataset.count).forEach(f=>{$(f.dataset.count).textContent=(f.value.trim()?f.value.trim().split(/\s+/).length:0)+" words ("+(f.dataset.count.endsWith("1")?150:250)+" minimum)"});
}
if($("book-chips"))fields.filter(f=>f.dataset.question).forEach(f=>{
 const a=document.createElement("a");a.id="book-chip-"+f.dataset.question;a.href="#"+f.id;a.textContent=f.dataset.question;a.addEventListener("click",()=>f.focus());$("book-chips").append(a);
});
function finish(){
 finished=true;
 if(simulation)fields.filter(f=>f.name?.startsWith("essay_task")).forEach(f=>f.readOnly=true);
 if($("book-review")){$("book-review").hidden=false;fields.filter(f=>f.dataset.question).forEach(f=>f.readOnly=simulation)}
 if($("book-player"))$("book-player").pause();
 $("book-start").disabled=true;$("book-start").textContent="Finished";save();
}
function tick(){
 const elapsed=started?Math.max(0,Math.floor((Date.now()-started)/1000)):0;
 if($("book-time-used"))$("book-time-used").value=elapsed;
 const sec=simulation?Math.max(0,minutes()*60-elapsed):elapsed;
 $("book-timer").textContent=Math.floor(sec/60)+":"+String(sec%60).padStart(2,"0");
 if(simulation&&started&&sec===0&&!finished){finish();if($("book-ai-form"))$("book-save-status").textContent="Time is up. Submit your saved response for feedback."}
}
$("book-start").addEventListener("click",()=>{if(!started){started=Date.now();save()}$("book-start").disabled=true;tick()});
if(started)$("book-start").disabled=true;
if(finished)finish();
if(task){
 const syncTask=()=>{$("book-writing1").hidden=task.value==="2";$("book-writing2").hidden=task.value==="1";tick();save()};
 task.addEventListener("change",()=>{if(started&&!finished){task.value=draft.task||"both";return}draft.task=task.value;syncTask()});syncTask();
 if(started)task.disabled=true;
 $("book-start").addEventListener("click",()=>{task.disabled=true});
 $("book-ai-form").addEventListener("submit",()=>{task.disabled=false;save()});
}
root.addEventListener("input",()=>{refresh();save()});refresh();tick();setInterval(tick,1000);
$("book-reset").addEventListener("click",()=>{if(confirm("Clear your saved responses, key and timer for this workspace?")){try{localStorage.removeItem(storage)}catch(_){}location.reload()}});
let pdfUrl=null;
function goPage(){
 if(!pdfUrl)return;
 const page=Math.max(1,Math.min(3000,Number($("book-page").value)||1));
 const url=pdfUrl+"#page="+page;
 $("book-frame").src=url;$("book-frame").hidden=false;$("book-pdf-hint").hidden=true;
 $("book-pdf-open").href=url;$("book-pdf-open").hidden=false;
}
function openPdf(f){
 if(pdfUrl)URL.revokeObjectURL(pdfUrl);pdfUrl=URL.createObjectURL(f);
 if($("studio-question-image"))$("studio-question-image").hidden=true;
 goPage();
}
const pdfKey=root.dataset.pack+":"+book;
function pdfDb(){
 return new Promise((resolve,reject)=>{
  if(!window.indexedDB)return reject(Error("Local PDF storage unavailable."));
  const req=indexedDB.open("ielts-private-pdfs",1);
  req.onupgradeneeded=()=>req.result.createObjectStore("pdfs");
  req.onsuccess=()=>resolve(req.result);req.onerror=()=>reject(req.error);
 });
}
async function pdfStore(action,file){
 const db=await pdfDb();
 return new Promise((resolve,reject)=>{
  const tx=db.transaction("pdfs",action==="get"?"readonly":"readwrite"), store=tx.objectStore("pdfs");
  const req=action==="get"?store.get(pdfKey):action==="put"?store.put(file,pdfKey):store.delete(pdfKey);
  let result;req.onsuccess=()=>{result=req.result};tx.oncomplete=()=>{db.close();resolve(result)};tx.onerror=()=>{db.close();reject(tx.error)};tx.onabort=()=>{db.close();reject(tx.error)};
 });
}
let userSelected=false, packedPdf=false, imageBlobs={};
async function showWritingImage(which){
 const img=$("studio-question-image");if(!img||!imageBlobs[which])return;
 img.src=objectUrl(imageBlobs[which]);img.hidden=false;$("book-frame").hidden=true;
 document.querySelectorAll("[data-writing-image]").forEach(b=>b.classList.toggle("button-ghost",b.dataset.writingImage!==which));
}
(async function restorePaper(){
 try{
  if(A&&entry?.[skill]?.pdf){
   const blob=await A.get(assetKey(entry[skill].pdf));
   if(blob&&!userSelected){packedPdf=true;$("book-page").value=1;openPdf(blob);sourceMessage("Installed question paper · ready");}
  }
  if(!packedPdf){
   const blob=await pdfStore("get");
   if(blob&&!userSelected){openPdf(blob);sourceMessage("Saved Cambridge book · ready");}
   else if(!userSelected){sourceMessage("No question paper installed");$("studio-source-settings").open=true;}
  }
  if(packedPdf&&skill==="writing"&&A&&!userSelected){
   for(const which of ["task1","task2"]){const path=entry.writing[which+"_image"];if(path){const blob=await A.get(assetKey(path));if(blob)imageBlobs[which]=blob}}
   if(imageBlobs.task1&&imageBlobs.task2){
    $("studio-image-tabs").hidden=false;$("studio-extract-writing").hidden=false;
    showWritingImage(task?.value==="2"?"task2":"task1");
    document.querySelectorAll("[data-writing-image]").forEach(b=>b.addEventListener("click",()=>showWritingImage(b.dataset.writingImage)));
    task?.addEventListener("change",()=>showWritingImage(task.value==="2"?"task2":"task1"));
   }
  }
  if(A&&entry?.[skill]?.key_pdf&&$("studio-answer-key-pdf")){
   const blob=await A.get(assetKey(entry[skill].key_pdf));
   if(blob){$("studio-answer-key-pdf").href=objectUrl(blob);$("studio-answer-key-pdf").hidden=false}
  }
 }catch(e){sourceMessage("Could not restore installed content; open source settings.");$("studio-source-settings").open=true;}
})();
$("book-pdf").addEventListener("change",async e=>{
 const f=e.target.files[0];if(!f)return;userSelected=true;packedPdf=false;
 if($("studio-image-tabs"))$("studio-image-tabs").hidden=true;if($("studio-extract-writing"))$("studio-extract-writing").hidden=true;
 $("book-page").value=entry?.pages?.[skill]||$("book-page").defaultValue||1;openPdf(f);sourceMessage("Local source PDF opened");
 if($("book-remember-pdf").checked){try{await pdfStore("put",f)}catch(e){$("book-save-status").textContent="Could not remember PDF (storage limit); current PDF remains open."}}
});
$("book-forget-pdf").addEventListener("click",async()=>{try{await pdfStore("delete");$("book-save-status").textContent="Saved PDF removed. Open PDF remains available until you leave."}catch(e){$("book-save-status").textContent="Could not remove saved PDF."}});
$("book-page-go").addEventListener("click",goPage);
["book-key-page","book-task2-page"].forEach(id=>$(id)?.addEventListener("click",()=>{
 if(simulation&&!finished&&id==="book-key-page"){alert("Finish the test before opening the answer key.");return}
 if(packedPdf&&id==="book-key-page"){if($("studio-answer-key-pdf")?.href)window.open($("studio-answer-key-pdf").href,"_blank","noopener");else alert("The installed skill paper does not contain its key. Import the key separately.");return}
 if(packedPdf&&id==="book-task2-page"){if(imageBlobs.task2)showWritingImage("task2");else{$("book-page").value=2;goPage()}return}
 $("book-page").value=$(id).dataset.page;goPage()
}));
const player=$("book-player"), track=$("book-track");let audioUrls=[], played=new Set(), position=0, correcting=false;
function selectTrack(i){
 if(!audioUrls[i])return;position=0;player.src=audioUrls[i];track.value=String(i);
}
if(player){
 const audioKey=packKey+":audio:"+testKey;
 function audioState(message){$("studio-audio-ready").textContent=message}
 function loadAudio(fs){
  if(!fs?.length)return;
  player.pause();audioUrls.forEach(URL.revokeObjectURL);played.clear();track.replaceChildren();
  audioUrls=fs.map(f=>URL.createObjectURL(f));
  fs.forEach((f,i)=>{const o=document.createElement("option");o.value=i;o.textContent=f.name||"Track "+(i+1);track.append(o)});
  selectTrack(0);audioState(fs.length+" saved track"+(fs.length===1?"":"s")+" · ready");
  if($("book-audio-status"))$("book-audio-status").textContent="Recording ready. Press Play to start.";
 }
 let selectedAudio=false;
 if(A)A.get(audioKey).then(fs=>{if(fs?.length&&!selectedAudio)loadAudio(fs);else if(!selectedAudio){audioState("No recording installed");$("studio-audio-settings").open=true}}).catch(()=>audioState("Saved recording unavailable"));
 $("book-audio").addEventListener("change",async e=>{
  if(simulation&&played.size)return;selectedAudio=true;const fs=[...e.target.files];loadAudio(fs);
  if(fs.length&&A&&$("studio-remember-audio").checked)try{await A.put(audioKey,fs)}catch(e){audioState("Playback ready, but browser could not save audio")}
 });
 $("studio-forget-audio").addEventListener("click",async()=>{if(A){await A.remove(audioKey);audioState("Saved recording removed. Current recording stays open.")}});
 const videoKey=packKey+":youtube:"+testKey;
 function showVideo(id){
  $("studio-youtube-box").hidden=!id||simulation;
  $("studio-youtube").src=id&&!simulation?"https://www.youtube-nocookie.com/embed/"+id:"about:blank";
  if(id)$("studio-youtube-url").value="https://www.youtube.com/watch?v="+id;
 }
 try{showVideo(localStorage.getItem(videoKey))}catch(_){}
 $("studio-youtube-save").addEventListener("click",()=>{
  const id=A?.youtubeId($("studio-youtube-url").value);
  if(!id){audioState("Enter a valid HTTPS YouTube video URL.");return}
  localStorage.setItem(videoKey,id);showVideo(id);audioState(simulation?"Video saved; open Practice mode to play it.":"Authorized video saved for this test.");
 });
 $("studio-youtube-clear").addEventListener("click",()=>{localStorage.removeItem(videoKey);$("studio-youtube-url").value="";showVideo(null);audioState("Video removed.")});
 track.addEventListener("change",()=>selectTrack(Number(track.value)));
 $("book-audio-start")?.addEventListener("click",()=>{
   if(finished||!audioUrls.length){$("book-audio-status").textContent="Select the correct recording first.";return}
   player.play().catch(()=>{$("book-audio-status").textContent="This audio file could not be played."});
 });
 $("book-volume")?.addEventListener("input",e=>{player.volume=Number(e.target.value)});
 player.addEventListener("play",()=>{
  if(simulation&&(finished||played.has(track.value))){player.pause();return}
  if(simulation){track.disabled=true;$("book-audio").disabled=true;$("book-audio-start").disabled=true;$("book-audio-status").textContent="Playing track "+(Number(track.value)+1)+" of "+audioUrls.length;if(!started)$("book-start").click()}
 });
 player.addEventListener("timeupdate",()=>{if(!player.seeking&&!correcting)position=player.currentTime});
 player.addEventListener("seeking",()=>{if(simulation&&Math.abs(player.currentTime-position)>1){correcting=true;player.currentTime=position}});
 player.addEventListener("seeked",()=>{correcting=false});
 player.addEventListener("ratechange",()=>{if(simulation&&player.playbackRate!==1)player.playbackRate=1});
 player.addEventListener("ended",()=>{
  played.add(track.value);
  if(simulation&&!finished&&Number(track.value)+1<audioUrls.length){selectTrack(Number(track.value)+1);player.play().catch(()=>{$("book-audio-start").disabled=false;$("book-audio-status").textContent="Press Play to continue to the next track."})}
  else if(simulation){$("book-audio-status").textContent="Recording finished."}
 });
}
function normalize(v){
 return String(v||"").normalize("NFKC").toLowerCase().trim().replace(/not\s*given/g,"not given").replace(/\s+/g," ").replace(/[’‘]/g,"'");
}
function variants(s){
 return String(s).split(/\s*\/\s*/).flatMap(x=>{
  const m=x.match(/^(.*?)\(([^()]*)\)(.*)$/);
  if(!m)return [normalize(x)];
  return [...variants(m[1]+m[3]),...variants(m[1]+m[2]+m[3])];
 }).filter(Boolean);
}
function parseKey(text){
 const lines=text.split(/\r?\n/).map(x=>x.trim()).filter(Boolean), expected={}, pairs=[];
 let next=1;
 for(const line of lines){
  let m=line.match(/^(\d{1,2})\s*&\s*(\d{1,2})\s*[:.)-]\s*(.+)$/);
  if(m){
   const nums=[Number(m[1]),Number(m[2])], values=m[3].split(/\s*,\s*/);
   if(values.length!==2||nums[1]!==nums[0]+1||nums[0]<1||nums[1]>40||nums.some(n=>n in expected))throw Error("Invalid pair: "+line);
   nums.forEach((n,i)=>expected[n]=values[i]);pairs.push(nums);next=nums[1]+1;continue;
  }
  m=line.match(/^(\d{1,2})[.):\t]\s*(.+)$/);
  const n=m?Number(m[1]):next, value=m?m[2]:line;
  if(n<1||n>40||n in expected)throw Error("Invalid or duplicate question "+n);
  expected[n]=value;next=n+1;
 }
 if(Object.keys(expected).length!==40)throw Error("Exactly 40 answer positions are required; found "+Object.keys(expected).length+".");
 return {expected,pairs};
}
function match(g,e){const x=normalize(g);return !!x&&variants(e).includes(x)}
function bandFor(raw){
 const boundaries=skill==="reading"?[39,37,35,33,30,27,23,19,15,13,10,8,6,4]:[39,37,35,32,30,26,23,18,16,13,10,8,6,4];
 const i=boundaries.findIndex(x=>raw>=x);
 return i===-1?(raw===0?0:2):9-i*.5;
}
$("book-submit")?.addEventListener("click",()=>{if(!simulation||confirm("Finish and reveal the answer review?"))finish()});
$("book-key-file")?.addEventListener("change",async e=>{
 try{
  const f=e.target.files[0];if(!f||f.size>2000000)throw Error("Select a JSON file under 2 MB.");
  const parsed=JSON.parse(await f.text()), entry=parsed.tests?.[book+"-"+test]?.[skill]??parsed;
  const text=typeof entry==="string"?entry:Array.isArray(entry)?entry.join("\n"):entry.key;
  if(typeof text!=="string")throw Error("No matching answer key in this pack.");
  parseKey(text);keyBox.value=text;save();$("book-score").textContent="Answer key imported.";
 }catch(err){$("book-score").textContent=err.message}
});
$("book-mark")?.addEventListener("click",()=>{
 try{
  const {expected,pairs}=parseKey(keyBox.value), given=Object.fromEntries(fields.filter(f=>f.dataset.question).map(f=>[Number(f.dataset.question),f.value]));
  const ok=Object.fromEntries(Object.keys(expected).map(n=>[n,match(given[n],expected[n])]));
  for(const [a,b] of pairs){const direct=Number(match(given[a],expected[a]))+Number(match(given[b],expected[b])), reverse=Number(match(given[a],expected[b]))+Number(match(given[b],expected[a]));
   if(reverse>direct){ok[a]=match(given[a],expected[b]);ok[b]=match(given[b],expected[a])}}
  const raw=Object.values(ok).filter(Boolean).length, out=$("book-solutions");out.replaceChildren();
  for(let n=1;n<=40;n++){
   const row=document.createElement("div");row.className="book-review-row "+(ok[n]?"good":"bad");
   const pair=pairs.find(p=>p.includes(n));[n+(ok[n]?" ✓":" ✗"),given[n]||"(blank)",pair?pair.map(k=>expected[k]).join(", ")+" (either order)":expected[n]].forEach(v=>{const span=document.createElement("span");span.textContent=v;row.append(span)});out.append(row);
  }
  $("book-score").textContent=raw+"/40 correct · estimated Academic band "+bandFor(raw).toFixed(1)+". Check any permitted variants against your book.";
  try{localStorage.setItem(packKey+":result:"+testKey+":"+skill,JSON.stringify({raw,band:bandFor(raw)}))}catch(_){}
  save();
 }catch(err){$("book-score").textContent=err.message}
});
$("studio-extract-writing")?.addEventListener("click",async()=>{
 const btn=$("studio-extract-writing"), status=$("studio-extract-status");
 if(!imageBlobs.task1||!imageBlobs.task2)return;
 if(!confirm("Send the two original task images to your configured Gemini service to read the questions and chart data? Review the extracted text before marking."))return;
 btn.disabled=true;status.textContent="Reading original task images…";
 try{
  const data=await Promise.all(["task1","task2"].map(which=>new Promise((resolve,reject)=>{const r=new FileReader();r.onload=()=>resolve(String(r.result).split(",")[1]);r.onerror=reject;r.readAsDataURL(imageBlobs[which])})));
  const resp=await fetch("/books/read-writing-images/",{method:"POST",headers:{"Content-Type":"application/json","X-CSRFToken":root.querySelector("[name=csrfmiddlewaretoken]").value},body:JSON.stringify({images:data})});
  const result=await resp.json();if(!resp.ok)throw Error(result.error||"Image reading failed.");
  for(const name of ["prompt1","prompt2","chart_data"]){const field=root.querySelector("[name="+name+"]");if(field&&typeof result[name]==="string")field.value=result[name]}
  save();status.textContent="Extracted. Review the prompt and chart values against the original image; AI may misread details.";
 }catch(e){status.textContent=e.message}finally{btn.disabled=false}
});
let speakingClock=null;
function speechTimer(seconds){
 clearInterval(speakingClock);const end=Date.now()+seconds*1000;
 const update=()=>{const left=Math.max(0,Math.ceil((end-Date.now())/1000));$("book-speaking-clock").textContent=left?Math.floor(left/60)+":"+String(left%60).padStart(2,"0"):"Time up";if(!left)clearInterval(speakingClock)};
 update();speakingClock=setInterval(update,250);
}
$("book-prep")?.addEventListener("click",()=>speechTimer(60));
$("book-long-turn")?.addEventListener("click",()=>speechTimer(120));
$("book-read-prompt")?.addEventListener("click",()=>{if("speechSynthesis" in window){speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(root.querySelector("[name=speaking_prompt]").value);u.lang="en-GB";speechSynthesis.speak(u)}});
let recorder=null,stream=null,recordUrl=null,recognition=null;
$("book-record")?.addEventListener("click",async()=>{
 const button=$("book-record"), status=$("book-record-status");
 if(recorder?.state==="recording"){recorder.stop();recognition?.stop();return}
 button.disabled=true;
 try{
  stream=await navigator.mediaDevices.getUserMedia({audio:true});
  recorder=new MediaRecorder(stream);const chunks=[];
  recorder.ondataavailable=e=>{if(e.data.size)chunks.push(e.data)};
  recorder.onstop=()=>{
   stream.getTracks().forEach(t=>t.stop());
   if(recordUrl)URL.revokeObjectURL(recordUrl);recordUrl=URL.createObjectURL(new Blob(chunks,{type:recorder.mimeType}));
   $("book-recording").src=recordUrl;$("book-recording").hidden=false;
   const a=$("book-download-recording");a.href=recordUrl;a.download=recorder.mimeType.includes("mp4")?"speaking-response.mp4":"speaking-response.webm";a.hidden=false;
   button.textContent="Record another response";status.textContent="Recording ready for playback.";save();
  };
  recorder.start();button.textContent="Stop recording";status.textContent="Recording...";
  const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
  if(SR){recognition=new SR();recognition.lang="en-GB";recognition.continuous=true;recognition.onresult=e=>{for(let i=e.resultIndex;i<e.results.length;i++)if(e.results[i].isFinal)$("book-speaking-answer").value+=" "+e.results[i][0].transcript;save()};try{recognition.start()}catch(_){}}
 }catch(_){stream?.getTracks().forEach(t=>t.stop());status.textContent="Recording unavailable. You can type the transcript."}
 finally{button.disabled=false}
});
window.addEventListener("pagehide",()=>{stream?.getTracks().forEach(t=>t.stop());if(pdfUrl)URL.revokeObjectURL(pdfUrl);audioUrls.forEach(URL.revokeObjectURL);if(recordUrl)URL.revokeObjectURL(recordUrl);mediaUrls.forEach(URL.revokeObjectURL);});
})();
