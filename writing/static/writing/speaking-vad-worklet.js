/* PCM transport only. Never routes the microphone to the speakers. */
class IELTSVoiceFrames extends AudioWorkletProcessor {
  constructor(){super();this.buffer=new Float32Array(Math.round(sampleRate/50));this.offset=0;}
  process(inputs,outputs){
    const channel=inputs[0]&&inputs[0][0];
    if(channel){
      for(let i=0;i<channel.length;i++){
        this.buffer[this.offset++]=channel[i];
        if(this.offset===this.buffer.length){
          this.port.postMessage({samples:this.buffer},[this.buffer.buffer]);
          this.buffer=new Float32Array(Math.round(sampleRate/50));this.offset=0;
        }
      }
    }
    // Output stays zero: connected only to keep the graph processing.
    if(outputs[0])for(const out of outputs[0])out.fill(0);
    return true;
  }
}
registerProcessor('ielts-pcm-vad',IELTSVoiceFrames);
