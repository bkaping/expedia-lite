class PcmCapture extends AudioWorkletProcessor {
 constructor(){super();this.buffer=new Int16Array(1024);this.offset=0}
 process(inputs){const samples=inputs[0]?.[0];if(samples)for(const value of samples){this.buffer[this.offset++]=Math.max(-32768,Math.min(32767,Math.round(value*32767)));if(this.offset===1024){this.port.postMessage(this.buffer.buffer);this.buffer=new Int16Array(1024);this.offset=0}}return true}
}
registerProcessor('pcm-capture',PcmCapture)
