/**
 * Zero-dependency Procedural Web Audio Japanese Ambient Soundscape:
 * - Soft spring breeze + gentle reflective canal water murmur (bandpass pink noise)
 * - Subtle distant waterfall rush
 * - Delicate Japanese Hirajoshi pentatonic glass wind-chime (Furin) pings!
 */
export function createAmbientAudio() {
  let ctx = null;
  let masterGain = null;
  let active = false;
  let chimeTimer = null;

  function init() {
    if (ctx) return;
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtx) return;
    ctx = new AudioCtx();
    masterGain = ctx.createGain();
    masterGain.gain.value = 0.0;
    masterGain.connect(ctx.destination);

    // Generate 3-second seamless pink noise buffer for water & breeze
    const bufSize = ctx.sampleRate * 3;
    const buffer = ctx.createBuffer(1, bufSize, ctx.sampleRate);
    const data = buffer.getChannelData(0);
    let b0 = 0, b1 = 0, b2 = 0;
    for (let i = 0; i < bufSize; i++) {
      const white = Math.random() * 2 - 1;
      b0 = 0.997 * b0 + white * 0.029;
      b1 = 0.985 * b1 + white * 0.032;
      b2 = 0.950 * b2 + white * 0.048;
      data[i] = (b0 + b1 + b2 + white * 0.02) * 0.35;
    }

    // 1. Canal water murmur layer
    const waterSrc = ctx.createBufferSource();
    waterSrc.buffer = buffer;
    waterSrc.loop = true;
    const waterFilter = ctx.createBiquadFilter();
    waterFilter.type = 'bandpass';
    waterFilter.frequency.value = 620;
    waterFilter.Q.value = 0.9;
    const waterGain = ctx.createGain();
    waterGain.gain.value = 0.14;
    waterSrc.connect(waterFilter).connect(waterGain).connect(masterGain);
    waterSrc.start();

    // 2. Soft spring breeze layer with slow LFO sway
    const windSrc = ctx.createBufferSource();
    windSrc.buffer = buffer;
    windSrc.loop = true;
    const windFilter = ctx.createBiquadFilter();
    windFilter.type = 'lowpass';
    windFilter.frequency.value = 340;
    const windGain = ctx.createGain();
    windGain.gain.value = 0.12;
    const lfo = ctx.createOscillator();
    lfo.frequency.value = 0.14;
    const lfoGain = ctx.createGain();
    lfoGain.gain.value = 130;
    lfo.connect(lfoGain).connect(windFilter.frequency);
    lfo.start();
    windSrc.connect(windFilter).connect(windGain).connect(masterGain);
    windSrc.start();

    // 3. Occasional delicate glass Furin wind chime (Hirajoshi pentatonic frequencies)
    const chimeNotes = [1174.66, 1318.51, 1567.98, 1760.0, 2093.0, 2349.32];
    const playChime = () => {
      if (!active || !ctx || ctx.state !== 'running') return;
      const now = ctx.currentTime;
      const freq = chimeNotes[Math.floor(Math.random() * chimeNotes.length)];

      const osc1 = ctx.createOscillator();
      const osc2 = ctx.createOscillator();
      const g = ctx.createGain();
      osc1.type = 'sine';
      osc2.type = 'triangle';
      osc1.frequency.value = freq;
      osc2.frequency.value = freq * 2.71; // realistic glass bell overtone

      g.gain.setValueAtTime(0.0001, now);
      g.gain.exponentialRampToValueAtTime(0.055, now + 0.015);
      g.gain.exponentialRampToValueAtTime(0.0001, now + 2.4);

      osc1.connect(g);
      osc2.connect(g);
      g.connect(masterGain);
      osc1.start(now);
      osc2.start(now);
      osc1.stop(now + 2.5);
      osc2.stop(now + 2.5);
    };

    chimeTimer = window.setInterval(() => {
      if (active && Math.random() < 0.62) playChime();
    }, 3400);
  }

  function toggle() {
    init();
    if (!ctx) return false;
    active = !active;
    if (ctx.state === 'suspended') ctx.resume();
    masterGain.gain.cancelScheduledValues(ctx.currentTime);
    masterGain.gain.setTargetAtTime(active ? 0.85 : 0.0, ctx.currentTime, 0.25);
    return active;
  }

  function dispose() {
    if (chimeTimer) clearInterval(chimeTimer);
    if (ctx) ctx.close().catch(() => {});
  }

  return { toggle, isActive: () => active, dispose };
}
