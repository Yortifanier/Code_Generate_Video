// Short seamless loops run on the audio clock, independent of WebGL frame rate.
const sampleRate = 24000;
const tau = Math.PI * 2;

function railJoints(context) {
  const buffer = context.createBuffer(1, 3.6 * sampleRate, sampleRate);
  const samples = buffer.getChannelData(0);
  // Slightly different axle pairs, each a damped steel tap over a wooden thud.
  for (const [start, level] of [[.03, .8], [.19, .56], [.95, .45], [1.11, .57],
                                [1.83, .75], [1.99, .6], [2.74, .5], [2.9, .45]]) {
    const offset = Math.round(start * sampleRate);
    for (let i = 0; i < .35 * sampleRate; i++) {
      const t = i / sampleRate;
      const attack = Math.min(1, t / .003);
      const thud = Math.sin(tau * 97 * t) * Math.exp(-26 * t);
      const ring = Math.sin(tau * 754 * t) * Math.exp(-16 * t);
      const tap = (Math.random() - .5) * Math.exp(-115 * t);
      samples[offset + i] = level * attack * (.24 * thud + .033 * ring + .59 * tap);
    }
  }
  return buffer;
}

function windChimes(context) {
  const buffer = context.createBuffer(1, 29 * sampleRate, sampleRate);
  const samples = buffer.getChannelData(0);
  for (const [start, note] of [[4.5, 987.77], [5.04, 1479.98], [5.28, 1318.51],
                               [17.9, 1318.51], [18.7, 987.77]]) {
    const offset = Math.round(start * sampleRate);
    for (let i = 0; i < 3 * sampleRate; i++) {
      const t = i / sampleRate;
      const phase = tau * note * t;
      const strike = Math.min(1, t / .012) * Math.exp(-2.5 * t);
      samples[offset + i] += strike * (.009 * Math.sin(phase) + .002 * Math.sin(2.67 * phase));
    }
  }
  return buffer;
}

export function createSound() {
  const context = new AudioContext();
  const output = context.createGain();
  output.gain.value = 0;
  output.connect(context.destination);

  const coast = context.createBiquadFilter();
  coast.type = 'lowpass';
  coast.frequency.value = 6600;
  coast.Q.value = .2;
  coast.connect(output);
  const rails = context.createGain();
  rails.gain.value = .66;
  rails.connect(output);

  function loop(buffer, destination) {
    const source = context.createBufferSource();
    source.buffer = buffer;
    source.loop = true;
    source.connect(destination);
    source.start();
    return source;
  }

  const noise = context.createBuffer(2, 7.3 * sampleRate, sampleRate);
  for (let channel = 0; channel < 2; channel++) {
    const samples = noise.getChannelData(channel);
    for (let i = 0; i < samples.length; i++) samples[i] = Math.random() * 2 - 1;
  }
  function breeze(hz, level, period, depth, destination, offset) {
    const filter = context.createBiquadFilter();
    filter.type = 'bandpass';
    filter.frequency.value = hz;
    filter.Q.value = .75;
    const gain = context.createGain();
    gain.gain.value = level;
    filter.connect(gain).connect(destination);
    loop(noise, filter).playbackRate.value = offset;

    const surge = context.createOscillator();
    surge.frequency.value = 1 / period;
    const amount = context.createGain();
    amount.gain.value = level * depth;
    surge.connect(amount).connect(gain.gain);
    surge.start();
  }
  breeze(125, .43, 3.6, .12, rails, .77);
  breeze(340, .19, 11.6, .42, coast, .9);
  breeze(1650, .059, 6.3, .75, coast, 1.07);
  loop(railJoints(context), rails);
  loop(windChimes(context), coast);

  let active = false;
  let suspendTimer;
  return {
    setActive(value) {
      clearTimeout(suspendTimer);
      active = value;
      if (active) context.resume();
      output.gain.setTargetAtTime(active ? .65 : 0, context.currentTime, active ? .25 : .04);
      if (!active) {
        suspendTimer = setTimeout(() => {
          if (!active) context.suspend();
        }, 300);
      }
    },
    setCabin(value) {
      coast.frequency.setTargetAtTime(value ? 720 : 6600, context.currentTime, .2);
      rails.gain.setTargetAtTime(value ? 1.04 : .66, context.currentTime, .2);
    },
  };
}
