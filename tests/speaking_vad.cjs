/* Test the actual vendored WASM model and continuous turn state machine. */
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const {pathToFileURL} = require("node:url");
const V = require("../writing/static/writing/speaking-vad.js");
const repeat = (turn, value, count) => Array.from({length:count}, () => turn.push(value));
async function main() {
  const model = await import(pathToFileURL(path.resolve("writing/static/writing/vendor/fvad.mjs")).href);
  const runtime = await model.default({wasmBinary:model.embeddedWasm()});
  let vad = V.classifier(runtime);
  assert.equal(vad.process(new Int16Array(320)),false,"zero PCM is not speech");
  vad.close();
  for (const rate of [16000,44100,48000]) {
    let count=0;const resampler=new V.Resampler(rate,pcm=>{assert.equal(pcm.length,320);count++;});
    const input=new Float32Array(rate);
    for(let i=0;i<input.length;i+=127)resampler.push(input.subarray(i,i+127));
    assert.equal(count,50,"one second gives fifty frames at "+rate);
  }
  let t=V.turn(3);
  assert.ok(repeat(t,false,1000).every(x=>!x.hasSpeech&&!x.complete),"initial silence never advances");
  assert.ok(repeat(t,true,50).every(x=>!x.complete),"speech never advances");
  assert.ok(repeat(t,false,100).every(x=>!x.complete),"two-second pause retained");
  assert.ok(repeat(t,true,35).every(x=>!x.complete),"resumed answer cancels countdown");
  assert.ok(repeat(t,false,149).every(x=>!x.complete),"no early advance");
  assert.ok(repeat(t,false,6).at(-1).complete,"three seconds of classified silence advances");
  t=V.turn(5);repeat(t,true,30);assert.ok(repeat(t,false,200).every(x=>!x.complete),"long turn preserves four-second pause");
  assert.ok(repeat(t,false,55).at(-1).complete,"five-second long-turn threshold");
  t=V.turn(3);repeat(t,true,1);assert.ok(repeat(t,false,300).every(x=>!x.complete),"single impulsive frame ignored");
  // Real PCM, synthesized locally in CI, with a natural mid-answer pause.
  const wav=fs.readFileSync("tests/fixtures/vad-microphone.wav");
  let p=12, rate=0, data;
  while(p+8<=wav.length){const kind=wav.toString("ascii",p,p+4),size=wav.readUInt32LE(p+4);if(kind==="fmt ")rate=wav.readUInt32LE(p+12);if(kind==="data"){data=wav.subarray(p+8,p+8+size);break;}p+=8+size+(size%2);}
  assert.ok(data&&rate);
  const signal=new Float32Array(data.length/2);
  for(let i=0;i<signal.length;i++)signal[i]=data.readInt16LE(i*2)/32768;
  vad=V.classifier(runtime);
  t=V.turn(3);
  let n=0, positives=0, firstSpeech=null, firstEnd=null, early=0, tail=0;
  const rs=new V.Resampler(rate,pcm=>{
    n++;const voiced=vad.process(pcm);if(voiced)positives++;
    const state=t.push(voiced);
    if(n<=50&&state.hasSpeech)early++;
    if(state.hasSpeech&&firstSpeech===null)firstSpeech=n*20;
    if(state.complete&&firstEnd===null)firstEnd=n*20;
    if(n*20>signal.length/rate*1000-1500&&voiced)tail++;
  });
  for(let i=0;i<signal.length;i+=127)rs.push(signal.subarray(i,i+127));
  vad.close();
  assert.equal(early,0,"synthetic microphone starts with actual silence");
  assert.ok(positives>50&&firstSpeech!==null,"WASM recognizes actual speech PCM");
  assert.ok(firstEnd!==null&&firstEnd>signal.length/rate*1000-5000,"completion occurs after final spoken sentence, not mid-answer");
  assert.ok(tail<10,"silent tail classified as silence");
  // Quiet fan-like background must settle to non-speech after model warm-up.
  vad=V.classifier(runtime);
  let noise=1,voiceCount=0;
  for(let j=0;j<300;j++){
    const f=new Int16Array(320);
    for(let i=0;i<f.length;i++){noise=(noise*1664525+1013904223)>>>0;f[i]=Math.round(100*Math.sin((j*320+i)*2*Math.PI*120/16000)+((noise/4294967296)*2-1)*45);}
    if(vad.process(f)&&j>=100)voiceCount++;
  }
  vad.close();assert.ok(voiceCount<20,"quiet fan-like noise is not continuous speech");
  console.log(JSON.stringify({actualWebRTCWasm:true,frames:n,voicedFrames:positives,firstSpeechMs:firstSpeech,firstAnswerEndMs:firstEnd,backgroundVoicedFrames:voiceCount,resamplerRates:[16000,44100,48000],turnRegression:"passed"}));
}
main().catch(e=>{console.error(e);process.exitCode=1;});
