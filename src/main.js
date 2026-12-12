import * as THREE from 'three';
import { createSky, createIslands } from './horizon.js';
import { createHills } from './hills.js';
import { createOcean } from './ocean.js';
import { createTrain } from './train.js';
import { createInterior } from './interior.js';
import { createBridge } from './bridge.js';
import { createVillage, islandPosition, ISLAND_SPACING } from './village.js';
import { createWildlife } from './wildlife.js';
import { createSound } from './sound.js';
import { makeCamera } from './camera.js';

const canvas = document.querySelector('#world');
const audio = document.querySelector('#audio');
const play = document.querySelector('#play');
const fullscreen = document.querySelector('#fullscreen');
const bubble = document.querySelector('#hint');
let hintTimer;
function hint(text) {
  clearTimeout(hintTimer);
  bubble.textContent = text;
  bubble.classList.toggle('shown', Boolean(text));
  hintTimer = setTimeout(() => bubble.classList.remove('shown'),3200);
}
function toggle(button,state,label) {
  button.title = label;
  button.setAttribute('aria-pressed',state);
  button.setAttribute('aria-label',label);
}

async function start() {
  const renderer = new THREE.WebGLRenderer({canvas,antialias:true,powerPreference:'high-performance'});
  const scene = new THREE.Scene();
  scene.fog = new THREE.FogExp2(0xc4e9fc,.004);
  const sunlight = new THREE.DirectionalLight(0xfff1dc,2.15);
  sunlight.position.set(65,85,45);
  scene.add(new THREE.HemisphereLight(0xfffaff,0xafe5ff,1.85), sunlight);
  const sky = await createSky();
  const train = createTrain();
  const cabin = createInterior();
  const shore = createHills();
  const ocean = createOcean();
  const bridge = createBridge();
  const islands = createIslands();
  const birds = createWildlife();
  const village = createVillage();
  const farVillage = village.clone();
  scene.add(sky.group,ocean.group,islands.group,shore.group,bridge.group,train.group,cabin.group,
    birds.group,village,farVillage);
  cabin.group.visible = false;
  let sound;
  let audible = false;
  let paused = false;
  const rig = makeCamera(canvas,cabin,hint,mode => {
    cabin.group.visible = mode === 'cabin';
    document.body.classList.toggle('indoors',cabin.group.visible);
    train.group.visible = !cabin.group.visible;
    sound?.setCabin(cabin.group.visible);
  });
  const {camera} = rig;
  let resolution = Math.min(devicePixelRatio,1.7);
  function resize() {
    const ratio = Math.min(resolution,Math.sqrt(3100000 / (innerWidth * innerHeight)));
    renderer.setPixelRatio(ratio);
    renderer.setSize(innerWidth,innerHeight,false);
    camera.aspect = innerWidth / innerHeight;
    camera.updateProjectionMatrix();
  }
  resize();
  window.addEventListener('resize',resize);

  function syncSound() {
    sound?.setActive(audible && !paused && !document.hidden);
  }
  if (!window.AudioContext) audio.remove();
  audio.onclick = () => {
    sound ??= createSound();
    audible = !audible;
    sound.setCabin(cabin.group.visible);
    toggle(audio,audible,audible ? '关闭环境声' : '开启环境声');
    syncSound();
  };
  play.onclick = () => {
    paused = !paused;
    toggle(play,paused,paused ? '继续旅程' : '暂停旅程');
    syncSound();
  };
  if (!document.fullscreenEnabled) fullscreen.remove();
  fullscreen.onclick = async () => {
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else await document.documentElement.requestFullscreen();
    } catch { hint('浏览器未允许全屏显示'); }
  };
  document.addEventListener('fullscreenchange', () => {
    const full = Boolean(document.fullscreenElement);
    toggle(fullscreen,full,full ? '退出全屏' : '全屏');
  });
  function cleanView() {
    document.body.classList.toggle('clean');
    if (document.activeElement instanceof HTMLElement) document.activeElement.blur();
  }
  let lastTap;
  canvas.addEventListener('pointerdown', event => { lastTap = [event.clientX,event.clientY]; });
  canvas.addEventListener('click', event => {
    if (lastTap && Math.hypot(event.clientX-lastTap[0],event.clientY-lastTap[1]) < 5) cleanView();
  });
  document.addEventListener('keydown', e => {
    if (e.altKey || e.ctrlKey || e.metaKey || e.repeat) return;
    if (e.code === 'KeyH') cleanView();
    if (e.code === 'Escape') document.body.classList.remove('clean');
    if (e.code === 'Space' && e.target.tagName !== 'BUTTON') {
      e.preventDefault();
      play.click();
    }
  });
  let last, elapsed = 0, frames = 0, sample = 0;
  document.addEventListener('visibilitychange', () => {
    last = undefined;
    syncSound();
  });
  function frame(now) {
    const dt = last === undefined ? 0 : Math.min((now - last) / 1000,.1);
    last = now;
    if (!paused) elapsed += dt;
    const trainX = elapsed * 7.5;
    rig.update(elapsed,trainX,dt);
    const center = rig.mode === 'free' ? camera.position.x : trainX;
    train.group.position.set(trainX,4.5,0);
    train.update(elapsed);
    if (cabin.group.visible) {
      cabin.group.position.copy(train.group.position);
      cabin.update(elapsed);
    }
    bridge.update(center);
    shore.update(elapsed,center);
    sky.update(elapsed);
    islands.update(center);
    village.position.copy(islandPosition(center));
    farVillage.position.copy(village.position);
    farVillage.position.x += village.position.x > center ? -ISLAND_SPACING : ISLAND_SPACING;
    birds.update(elapsed,trainX);
    ocean.update(elapsed,trainX,village.position);
    sunlight.intensity = 2.13 + .14 * Math.sin(elapsed * .22);
    sunlight.position.z = 45 + 10 * Math.sin(elapsed * .14);
    renderer.render(scene,camera);
    if (!document.body.classList.contains('ready')) document.body.classList.add('ready');
    // Reduce shading cost on displays where full resolution stalls animation.
    if (resolution > .9 && !document.hidden && frames++ > 5) {
      sample += dt;
      if (frames === 56) {
        if (sample > 1.9) {
          resolution = Math.max(.9,resolution * .78);
          resize();
        }
        frames = 0;
        sample = 0;
      }
    }
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}
start().catch(error => {
  console.error(error);
  document.body.classList.add('ready');
  document.querySelector('#error').hidden = false;
});
