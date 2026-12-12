import * as THREE from 'three';
import { islandPosition } from './village.js';

const { clamp, lerp, damp } = THREE.MathUtils;
const modes = ['follow', 'cabin', 'cinema', 'free'];

// Each shot has its own dolly move in train-relative coordinates. The train
// remains in motion through every cut, including the close water-level pass.
const shots = [
  [[31,14,24], [12,8,17], -12, -7, 5, 5.6, 39, 44],
  [[-17,26,-46], [-56,14,-30], -20, -28, 5, 6, 46, 44],
  [[17,3.1,10], [30,6,9], -2, -6, 6, 6.2, 49, 33],
  [[-42,35,27], [0,20,32], -25, -12, 3.7, 5, 49, 42],
  [[-61,8,15], [-19,11,22], -40, -9, 5.8, 6.7, 45, 48],
];

export function makeCamera(canvas, cabin, hint, modeChanged) {
  const camera = new THREE.PerspectiveCamera(42, 1, .055, 2500);
  const eye = new THREE.Vector3();
  const target = new THREE.Vector3();
  const wanted = {yaw:0, pitch:0, zoom:1};
  const pose = { ...wanted };
  const freeCenter = new THREE.Vector3();
  const drag = new Map();
  const keys = new Set();
  const buttons = [...document.querySelectorAll('nav button')];
  let mode = 'follow';
  let shotStart = 0;
  let clock = 0;
  let trainX = 0;
  function select(next) {
    mode = next;
    shotStart = clock;
    Object.assign(wanted, {yaw:0,pitch:0,zoom:1});
    Object.assign(pose,wanted);
    freeCenter.set(trainX - 12, 5.5, 0);
    for (const button of buttons) button.setAttribute('aria-pressed', button.dataset.mode === mode);
    modeChanged(mode);
    const touch = matchMedia('(pointer: coarse)').matches;
    if (mode === 'free') {
      hint(touch ? '单指环绕 · 双指平移或缩放' : '拖动环绕 · 右键平移 · 滚轮缩放 · WASD 移动');
    } else if (mode === 'cabin') {
      hint('拖动视线，看看窗外');
    } else if (mode === 'cinema') {
      hint('自动运镜 · 轻点画面隐藏或显示界面');
    } else {
      hint('');
    }
  }
  buttons.forEach(button => button.onclick = () => select(button.dataset.mode));
  window.addEventListener('keydown', event => {
    if (event.ctrlKey || event.metaKey || event.altKey) return;
    if (modes[+event.key - 1]) select(modes[+event.key - 1]);
    keys.add(event.code);
  });
  window.addEventListener('keyup', event => keys.delete(event.code));
  window.addEventListener('blur', () => { keys.clear(); drag.clear(); });
  function pan(side,forward) {
    const direction = camera.getWorldDirection(new THREE.Vector3());
    direction.y = 0;
    direction.normalize();
    freeCenter.x += -direction.z * side + direction.x * forward;
    freeCenter.z = clamp(freeCenter.z + direction.x * side + direction.z * forward, -94, 30);
  }
  function zoom(factor) {
    const limits = mode === 'free' ? [.14,3.5] : [.64,1.21];
    wanted.zoom = clamp(wanted.zoom * factor, ...limits);
  }
  canvas.addEventListener('contextmenu', e => e.preventDefault());
  canvas.addEventListener('pointerdown', e => {
    canvas.setPointerCapture(e.pointerId);
    drag.set(e.pointerId, new THREE.Vector2(e.clientX,e.clientY));
  });
  canvas.addEventListener('pointermove', e => {
    const prev = drag.get(e.pointerId);
    if (!prev || mode === 'cinema') return;
    const dx = e.clientX - prev.x, dy = e.clientY - prev.y;
    const speed = 2.35 / Math.min(innerHeight, innerWidth);
    if (drag.size === 2) {
      const other = [...drag.values()].find(v => v !== prev);
      const before = prev.distanceTo(other);
      prev.set(e.clientX,e.clientY);
      zoom(Math.max(8,before) / Math.max(8,prev.distanceTo(other)));
      if (mode === 'free') pan(-dx * speed * 10 * wanted.zoom, dy * speed * 10 * wanted.zoom);
    } else if (mode === 'free' && e.buttons === 2) {
      pan(-dx * speed * 18 * wanted.zoom, dy * speed * 18 * wanted.zoom);
    } else {
      const yawLimit = mode === 'cabin' ? .52 : mode === 'follow' ? .72 : Infinity;
      const pitchLimit = mode === 'cabin' ? .26 : 1.02;
      wanted.yaw = clamp(wanted.yaw - dx * speed, -yawLimit, yawLimit);
      wanted.pitch = clamp(wanted.pitch + dy * speed, -.24, pitchLimit);
    }
    prev.set(e.clientX,e.clientY);
  });
  canvas.addEventListener('lostpointercapture', e => drag.delete(e.pointerId));
  canvas.addEventListener('wheel', e => {
    e.preventDefault();
    if (mode !== 'cinema') zoom(Math.exp(clamp(e.deltaY,-180,180)*.00125));
  }, {passive:false});
  function update(time,x,dt) {
    trainX = x;
    clock = time;
    const portrait = clamp((1.45 - camera.aspect) / .98, 0, 1);
    for (const key in wanted) pose[key] = damp(pose[key],wanted[key],12,dt);
    let fov;
    if (mode === 'cabin') {
      eye.copy(cabin.eye);
      eye.y += Math.sin(time*5) * .008;
      target.copy(cabin.target).sub(eye);
      target.applyAxisAngle(new THREE.Vector3(0,1,0), pose.yaw);
      target.y += pose.pitch * 1.55;
      target.add(eye);
      eye.y += 4.5;
      target.y += 4.5;
      fov = 58 * pose.zoom;
    } else if (mode === 'cinema') {
      const progress = (time - shotStart) / 10;
      const [a,b,x0,x1,y0,y1,lens0,lens1] = shots[Math.floor(progress) % shots.length];
      const phase = progress % 1;
      const t = lerp(phase,THREE.MathUtils.smootherstep(phase,0,1),.36);
      eye.fromArray(a).lerp(new THREE.Vector3(...b),t);
      target.set(lerp(x0,x1,t),lerp(y0,y1,t),0);
      fov = lerp(lens0,lens1,t) + 19 * portrait;
    } else {
      const free = mode === 'free';
      if (free) {
        const speed = dt * 16;
        pan((keys.has('KeyD') - keys.has('KeyA')) * speed,
          (keys.has('KeyW') - keys.has('KeyS')) * speed);
        target.copy(freeCenter);
      } else {
        target.set(lerp(-10,-5,portrait),lerp(7.95,7.3,portrait),0);
      }
      const radius = (free ? 45 : 37.2 - 4 * portrait) * pose.zoom;
      const tilt = clamp((free ? .33 : .077) + pose.pitch,free ? -.06 : -.039,1.42);
      const yaw = (free ? .77 : .89 + .19 * portrait) + pose.yaw;
      eye.setFromSphericalCoords(radius, Math.PI/2 - tilt,yaw).add(target);
      // Keep the camera above the sloping flower bank as it orbits.
      const grass = THREE.MathUtils.smoothstep(eye.z,14,23) * 6.6;
      const canopy = THREE.MathUtils.smoothstep(eye.z,23,31) * 13
        + THREE.MathUtils.smoothstep(eye.z,31,62) * 15;
      eye.y = Math.max(eye.y, grass + canopy + 1.7);
      if (free) {
        const railway = 12.8 * (1 - THREE.MathUtils.smoothstep(Math.abs(eye.z),2.5,7));
        const island = islandPosition(eye.x);
        const lighthouse = 20 * (1 - THREE.MathUtils.smoothstep(
          Math.hypot(eye.x - island.x,(eye.z - island.z) * 1.65),24,39));
        eye.y = Math.max(eye.y, railway, lighthouse);
      }
      fov = (free ? 47 : 40) + 18 * portrait;
    }
    if (mode !== 'free') {
      eye.x += x;
      target.x += x;
    }
    camera.position.copy(eye);
    camera.lookAt(target);
    if (camera.fov !== fov) {
      camera.fov = fov;
      camera.updateProjectionMatrix();
    }
  }
  return {camera, update, get mode() {return mode;}};
}
