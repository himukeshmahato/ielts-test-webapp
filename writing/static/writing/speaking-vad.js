/* Continuous PCM voice activity detection (WebRTC, local WASM).
   Audio classification and the turn state machine do not depend on speech-to-text. */
(function(root,factory){
  var api=factory(root);
  if(typeof module==='object'&&module.exports)module.exports=api;
  else root.IELTSSpeakingVAD=api;
})(typeof window==='undefined'?globalThis:window,function(root){
  'use strict';
  var RATE=16000, FRAME=320, FRAME_MS=20;
  var tag=root.document&&root.document.currentScript;
  var modelURL=tag&&tag.dataset.model, workletURL=tag&&tag.dataset.worklet;
  var loading=null, worklets=new WeakMap();
  function supported(){
    var Context=root.AudioContext||root.webkitAudioContext;
    return !!(Context&&root.WebAssembly&&modelURL);
  }
  function load(){
    if(!loading)loading=import(modelURL).then(function(m){
      return m.default({wasmBinary:m.embeddedWasm()});
    }).catch(function(error){loading=null;throw error;});
    return loading;
  }
  function prepare(context){
    return load().then(async function(runtime){
      if(context&&context.audioWorklet&&root.AudioWorkletNode&&workletURL){
        var pending=worklets.get(context);
        if(!pending){pending=context.audioWorklet.addModule(workletURL).then(function(){return true;},function(){return false;});worklets.set(context,pending);}
        await pending;
      }
      return runtime;
    });
  }
  // Streaming, fractional box-filter resampling, preserving every audio sample
  // even at 44.1 kHz. The classifier always receives valid 20-ms 16-kHz frames.
  function Resampler(inputRate, callback){
    if(!Number.isFinite(inputRate)||inputRate<8000||inputRate>192000)throw Error('Unsupported microphone sample rate');
    var ratio=inputRate/RATE, remaining=ratio, total=0, frame=new Int16Array(FRAME), offset=0;
    this.push=function(samples){
      for(var i=0;i<samples.length;i++){
        var value=Number.isFinite(samples[i])?Math.max(-1,Math.min(1,samples[i])):0, weight=1;
        while(weight>1e-8){
          var take=Math.min(weight,remaining);
          total+=value*take;remaining-=take;weight-=take;
          if(remaining<1e-8){
            var out=Math.max(-1,Math.min(1,total/ratio));
            frame[offset++]=Math.round(out*(out<0?32768:32767));
            remaining=ratio;total=0;
            if(offset===FRAME){callback(frame);offset=0;}
          }
        }
      }
    };
  }
  function classifier(runtime, mode){
    var ptr=runtime._fvad_new(), buffer=0;
    if(!ptr)throw Error('Could not allocate WebRTC detector');
    try{
      buffer=runtime._malloc(FRAME*2);
      if(!buffer||runtime._fvad_set_sample_rate(ptr,RATE)!==0||runtime._fvad_set_mode(ptr,mode===3?3:2)!==0)throw Error('Could not initialise WebRTC detector');
    }catch(e){if(buffer)runtime._free(buffer);runtime._fvad_free(ptr);throw e;}
    return {
      process:function(pcm){
        if(!ptr||pcm.length!==FRAME)throw Error('Invalid VAD frame');
        runtime.HEAP16.set(pcm,buffer>>1);
        var result=runtime._fvad_process(ptr,buffer,FRAME);
        if(result!==0&&result!==1)throw Error('Speech classification failed');
        return result===1;
      },
      close:function(){if(ptr){runtime._free(buffer);runtime._fvad_free(ptr);ptr=0;}}
    };
  }
  // Only actual classified audio frames advance the end-of-answer countdown.
  // Missing frames, recognizer callbacks and question timers cannot fabricate silence.
  function turn(seconds){
    var limit=Math.max(2,Number(seconds)||3)*1000;
    var window=[], resumed=[], seen=false, quiet=0, pending=0, done=false;
    return {
      push:function(voice){
        if(done)return {complete:true,hasSpeech:true,quietMs:quiet,remaining:0,voice:false};
        window.push(!!voice);if(window.length>25)window.shift();
        resumed.push(!!voice);if(resumed.length>5)resumed.shift();
        var votes=resumed.filter(Boolean).length;
        if(!seen&&window.filter(Boolean).length>=12){
          seen=true;quiet=0;pending=0;
        }else if(seen){
          if(votes>=3){quiet=0;pending=0;}
          else if(voice){pending=100;quiet+=FRAME_MS;}
          else{quiet+=FRAME_MS;pending=Math.max(0,pending-FRAME_MS);}
          if(quiet>=limit&&!pending)done=true;
        }
        return {complete:done,hasSpeech:seen,quietMs:quiet,
          remaining:Math.max(0,Math.ceil((limit-quiet)/1000)),voice:votes>=3||!!voice};
      },
      reset:function(){window=[];resumed=[];seen=false;quiet=0;pending=0;done=false;}
    };
  }
  async function attach(context, stream, onFrame, onFailure, mode){
    var runtime=await prepare(context), detector=classifier(runtime,mode), stopped=false;
    var input, node, mute, processor, type='';
    var failed=false;
    function fail(error){
      if(failed||stopped)return;failed=true;
      if(onFailure)onFailure(error);
    }
    var resampler=new Resampler(context.sampleRate,function(frame){
      if(stopped||failed)return;
      try{
        var voice=detector.process(frame), sum=0;
        for(var i=0;i<frame.length;i++){var n=frame[i]/32768;sum+=n*n;}
        onFrame({voice:voice,level:Math.min(1,Math.sqrt(sum/frame.length)*3),durationMs:FRAME_MS});
      }catch(e){fail(e);}
    });
    function close(){
      if(stopped)return;stopped=true;
      if(node&&node.port){node.port.onmessage=null;try{node.port.close();}catch(_){}}
      if(processor)processor.onaudioprocess=null;
      [input,node,processor,mute].forEach(function(n){if(n)try{n.disconnect();}catch(_){}});
      detector.close();
    }
    try{
      input=context.createMediaStreamSource(stream);
      mute=context.createGain();mute.gain.value=0;
      var useWorklet=worklets.has(context)&&await worklets.get(context);
      if(useWorklet){
        try{
          node=new root.AudioWorkletNode(context,'ielts-pcm-vad',{numberOfInputs:1,numberOfOutputs:1,outputChannelCount:[1],channelCount:1,channelCountMode:'explicit'});
          node.port.onmessage=function(event){if(event.data&&event.data.samples)resampler.push(event.data.samples);};
          node.onprocessorerror=fail;input.connect(node);node.connect(mute);type='audio-worklet';
        }catch(e){if(node)try{node.disconnect();}catch(_){};node=null;}
      }
      if(!node){
        if(!context.createScriptProcessor)throw Error('Continuous audio processing is unavailable');
        processor=context.createScriptProcessor(1024,1,1);
        processor.onaudioprocess=function(event){if(!stopped)resampler.push(event.inputBuffer.getChannelData(0));};
        input.connect(processor);processor.connect(mute);type='script-processor';
      }
      mute.connect(context.destination);
      return {close:close,type:type};
    }catch(e){close();throw e;}
  }
  return {supported:supported,prepare:prepare,attach:attach,Resampler:Resampler,classifier:classifier,turn:turn,FRAME_MS:FRAME_MS};
});
