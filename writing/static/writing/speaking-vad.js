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
  // Speech is not just a loud signal. Measure energy across speech bands
  // after a gentle high-pass filter, and compare with the actual room profile.
  // These features are used only for turn-taking; the recorded audio is unchanged.
  function featureExtractor(){
    var prev=0, hp=0, lo=0, mid=0, hi=0;
    var aHP=Math.exp(-2*Math.PI*85/RATE);
    var aLo=1-Math.exp(-2*Math.PI*400/RATE);
    var aMid=1-Math.exp(-2*Math.PI*1500/RATE);
    var aHi=1-Math.exp(-2*Math.PI*3800/RATE);
    return function(pcm){
      var powers=[0,0,0,0], total=0;
      for(var i=0;i<pcm.length;i++){
        var x=pcm[i]/32768; total+=x*x;
        hp=aHP*(hp+x-prev);prev=x;
        lo+=aLo*(hp-lo);mid+=aMid*(hp-mid);hi+=aHi*(hp-hi);
        var b0=lo,b1=mid-lo,b2=hi-mid,b3=hp-hi;
        powers[0]+=b0*b0;powers[1]+=b1*b1;powers[2]+=b2*b2;powers[3]+=b3*b3;
      }
      var bands=powers.map(function(p){return Math.sqrt(p/pcm.length);});
      return {bands:bands, energy:voiceEnergy(bands), level:Math.min(1,Math.sqrt(total/pcm.length)*3)};
    };
  }
  function voiceEnergy(bands){
    return Math.sqrt(.65*bands[0]*bands[0]+bands[1]*bands[1]+bands[2]*bands[2]+.35*bands[3]*bands[3]);
  }
  function percentile(values,fraction){
    var sorted=values.filter(function(v){return Number.isFinite(v)&&v>=0;}).slice().sort(function(a,b){return a-b;});
    return sorted.length?sorted[Math.min(sorted.length-1,Math.floor((sorted.length-1)*fraction))]:0;
  }
  function noiseProfile(frames, speechFrames){
    var usable=frames.filter(function(f){return f&&Array.isArray(f.bands)&&f.bands.length===4&&f.bands.every(Number.isFinite);});
    if(usable.length<30)return null;
    var floors=[0,1,2,3].map(function(i){return Math.max(.00012,percentile(usable.map(function(f){return f.bands[i];}),.85));});
    return {bands:floors, speechLevel:percentile((speechFrames||[]).map(function(f){return f.energy;}),.65)};
  }
  function noiseGate(profile){
    var floor=profile&&Array.isArray(profile.bands)&&profile.bands.length===4&&profile.bands.every(function(x){return Number.isFinite(x)&&x>=0;})?profile.bands.map(function(x){return Math.max(.00012,x);}):[.00025,.00025,.00025,.00025];
    var reference=profile&&Number.isFinite(profile.speechLevel)?profile.speechLevel:0;
    var recent=[], count=0, stationary=false;
    function process(frame, rawVoice){
      var bands=frame.bands, energy=frame.energy;
      if(!Array.isArray(bands)||bands.length!==4||!bands.every(Number.isFinite)||!Number.isFinite(energy))return {voice:false,noise:false};
      recent.push(frame);if(recent.length>60)recent.shift();count++;
      var baseline=voiceEnergy(floor);
      // Learn a newly arrived steady background, but only when its spectral
      // shape and amplitude remain stable and it is below the calibrated voice.
      // Never raise the floor simply because speech has continued for a while.
      if(recent.length===60&&count%10===0){
        var levels=recent.map(function(f){return f.energy;});
        var low=percentile(levels,.1), high=percentile(levels,.9);
        var stable=high<=Math.max(.0005,low*1.30);
        var candidate=[0,1,2,3].map(function(i){return Math.max(.00012,percentile(recent.map(function(f){return f.bands[i];}),.85));});
        for(var i=0;i<4;i++){
          var bandLevels=recent.map(function(f){return f.bands[i];});
          var bandLow=percentile(bandLevels,.1),bandHigh=percentile(bandLevels,.9);
          if(candidate[i]>.15*high&&bandHigh>Math.max(.00035,bandLow*1.55))stable=false;
        }
        var ceiling=Math.max(.004,baseline*2.5,reference*.75);
        stationary=stable&&high<=ceiling;
        if(stationary){
          floor=floor.map(function(v,i){return Math.max(.00012,candidate[i],v*.97);});
          baseline=voiceEnergy(floor);
        }
      }
      var ratios=bands.map(function(v,i){return v/(floor[i]+.00012);});
      var above=energy>=Math.max(.0010,baseline*1.45+.00028);
      var shape=Math.max(ratios[1],ratios[2])>=1.5 ||
          (ratios[0]>=2.2&&Math.max(ratios[1],ratios[2],ratios[3])>=1.25);
      var voice=!!rawVoice&&above&&shape;
      // A genuine new onset must be allowed immediately even if the preceding
      // window was stationary. A stationary result only updates the floor.
      return {voice:voice,noise:!voice&&(!!rawVoice||energy>Math.max(.001,baseline*.65)),
              energy:energy,noiseLevel:baseline,stationary:stationary};
    }
    return {process:process,profile:function(){return {bands:floor.slice(),speechLevel:reference};}};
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
        resumed.push(!!voice);if(resumed.length>10)resumed.shift();
        var votes=resumed.filter(Boolean).length;
        if(!seen&&window.filter(Boolean).length>=12){
          seen=true;quiet=0;pending=0;
        }else if(seen){
          if(votes>=5){quiet=0;pending=0;}
          else {
            quiet+=FRAME_MS;
            // A lone click or brief noise spike must not keep delaying the
            // transition. Give a plausible resumed voice only a bounded grace.
            if(quiet>=limit){
              if(votes>=2&&pending<120)pending+=FRAME_MS;
              else done=true;
            }
          }
        }
        return {complete:done,hasSpeech:seen,quietMs:quiet,
          remaining:Math.max(0,Math.ceil((limit-quiet)/1000)),voice:votes>=5||!!voice};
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
    var extractFeatures=featureExtractor();
    var resampler=new Resampler(context.sampleRate,function(frame){
      if(stopped||failed)return;
      try{
        var voice=detector.process(frame), features=extractFeatures(frame);
        onFrame({voice:voice,level:features.level,features:features,durationMs:FRAME_MS});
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
  return {supported:supported,prepare:prepare,attach:attach,Resampler:Resampler,classifier:classifier,featureExtractor:featureExtractor,noiseProfile:noiseProfile,noiseGate:noiseGate,turn:turn,FRAME_MS:FRAME_MS};
});
