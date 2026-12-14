(() => {
"use strict";
function db(){
 return new Promise((resolve,reject)=>{
  if(!window.indexedDB){reject(Error("Local browser storage is unavailable."));return}
  const req=indexedDB.open("ielts-private-pdfs",1);
  req.onupgradeneeded=()=>{if(!req.result.objectStoreNames.contains("pdfs"))req.result.createObjectStore("pdfs")};
  req.onsuccess=()=>resolve(req.result);req.onerror=()=>reject(req.error||Error("Could not open browser storage."));
 });
}
async function transaction(action,fn){
 const database=await db();
 return new Promise((resolve,reject)=>{
  let tx;try{tx=database.transaction("pdfs",action)}catch(e){database.close();reject(e);return}
  let result;
  tx.oncomplete=()=>{database.close();resolve(result)};
  tx.onerror=tx.onabort=()=>{database.close();reject(tx.error||Error("Storage transaction failed."))};
  try{fn(tx.objectStore("pdfs"),v=>{result=v})}catch(e){try{tx.abort()}catch(_){}database.close();reject(e)}
 });
}
const get=key=>transaction("readonly",(s,done)=>{const r=s.get(key);r.onsuccess=()=>done(r.result)});
const put=(key,value)=>transaction("readwrite",s=>{s.put(value,key)});
const putAll=entries=>transaction("readwrite",s=>{for(const [key,value] of entries)s.put(value,key)});
const remove=key=>transaction("readwrite",s=>{s.delete(key)});
function index(key){try{const x=JSON.parse(localStorage.getItem(key)||"{}");return x&&typeof x.tests==="object"&&!Array.isArray(x.tests)&&x.tests?x:{tests:{}}}catch(_){return {tests:{}}}}
function validTests(data){return data&&data.tests&&typeof data.tests==="object"&&!Array.isArray(data.tests)&&Object.keys(data.tests).every(k=>/^(?:[1-9]|1[0-9]|2[01])-[1-4]$/.test(k))}
function mergeIndex(key,data){
 if(!validTests(data))throw Error("Invalid study pack manifest.");
 const old=index(key), merged={...old.tests};
 for(const [id,v] of Object.entries(data.tests)){
  if(!v||typeof v!=="object"||Array.isArray(v))throw Error("Invalid test entry "+id);
  const prior=merged[id]||{}, next={...prior,...v};
  for(const skill of ["listening","reading","writing","speaking","pages"])if(v[skill])next[skill]={...(prior[skill]||{}),...v[skill]};
  merged[id]=next;
 }
 localStorage.setItem(key,JSON.stringify({schema:2,tests:merged}));return merged;
}
const allowedPath=/^assets\/b(?:0[1-9]|1[0-9]|2[01])\/t[1-4]\/(?:listening|reading|writing|speaking|listening-key|reading-key)\.pdf$|^assets\/b(?:0[1-9]|1[0-9]|2[01])\/t[1-4]\/task[12]\.jpg$/;
function mime(path){return path.endsWith(".pdf")?"application/pdf":path.endsWith(".jpg")?"image/jpeg":"application/json"}
async function readPack(file,progress){
 if(!file||file.size<30||file.size>900000000)throw Error("Choose a prepared ZIP below 900 MB.");
 const assets=new Map();let offset=0,manifest=null;
 const decoder=new TextDecoder("utf-8",{fatal:true});
 while(offset+30<=file.size){
  const header=new DataView(await file.slice(offset,offset+30).arrayBuffer()), sig=header.getUint32(0,true);
  if(sig===0x02014b50||sig===0x06054b50)break;
  if(sig!==0x04034b50)throw Error("Not a supported study ZIP.");
  const flags=header.getUint16(6,true),method=header.getUint16(8,true);
  const size=header.getUint32(18,true),plain=header.getUint32(22,true),nl=header.getUint16(26,true),xl=header.getUint16(28,true);
  if((flags&9)||method!==0||size!==plain||nl>512||size>80000000)throw Error("Use the original prepared ZIP without recompressing or encrypting it.");
  const name=decoder.decode(await file.slice(offset+30,offset+30+nl).arrayBuffer());
  const start=offset+30+nl+xl,end=start+size;if(end>file.size)throw Error("Incomplete ZIP.");
  if(name==="manifest.json"){
   if(manifest||size>2000000)throw Error("Invalid manifest.");
   manifest=JSON.parse(await file.slice(start,end).text());
  }else if(allowedPath.test(name)){
   if(assets.has(name))throw Error("Duplicate asset.");
   assets.set(name,file.slice(start,end,mime(name)));
  }else if(name!=="README.txt")throw Error("Unexpected file in prepared pack: "+name);
  offset=end;
  if(assets.size>600)throw Error("Too many files in study pack.");
  if(assets.size%25===0)progress?.("Reading pack · "+assets.size+" files");
 }
 if(!validTests(manifest)||!Object.keys(manifest.tests).length)throw Error("No valid tests in the pack.");
 for(const [id,v] of Object.entries(manifest.tests)){
  const [book,test]=id.split("-"), prefix="assets/b"+book.padStart(2,"0")+"/t"+test+"/";
  for(const skill of ["listening","reading","writing","speaking"]){
   if(!v[skill]||v[skill].pdf!==prefix+skill+".pdf"||!assets.has(v[skill].pdf))throw Error("Missing "+id+" "+skill+" question paper.");
   for(const field of ["key_pdf","task1_image","task2_image"]){
    const path=v[skill][field];
    if(path&&(!path.startsWith(prefix)||!allowedPath.test(path)||!assets.has(path)))throw Error("Invalid reference: "+path);
   }
  }
 }
 return {manifest,assets};
}
async function install(key,file,progress){
 const {manifest,assets}=await readPack(file,progress);
 progress?.("Saving "+assets.size+" files to this browser…");
 await putAll([...assets].map(([path,blob])=>[key+":asset:"+path,blob]));
 return mergeIndex(key,manifest);
}
function youtubeId(value){
 try{
  const u=new URL(value);if(u.protocol!=="https:")return null;
  let id=null;
  if(u.hostname==="youtu.be")id=u.pathname.split("/")[1];
  else if(["youtube.com","www.youtube.com","m.youtube.com","www.youtube-nocookie.com"].includes(u.hostname))id=u.pathname==="/watch"?u.searchParams.get("v"):u.pathname.startsWith("/embed/")?u.pathname.split("/")[2]:null;
  return /^[A-Za-z0-9_-]{11}$/.test(id||"")?id:null;
 }catch(_){return null}
}
window.IeltsAssets={get,put,putAll,remove,index,mergeIndex,install,youtubeId};
})();