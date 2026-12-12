import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const LENGTH = 17;
const WIDTH = 3.2;
const ROOF = 4.16;
const CONTACT_BAR_Y = 5.55; // Contact wire is 5.60 m above the rail head.
const CAR_PITCH = 17.5;
const PIXELS_PER_METER = 160;
const SIDE_CENTER = 8.6;
const CAB_CENTER = 19;
const INK = '#122f40';
const BRASS = '#ffcb71';

// Paint in meters, measured down from the roof. One shared atlas keeps small
// details legible at close range without adding meshes for window frames etc.
function paintLivery() {
  const canvas = document.createElement('canvas');
  canvas.width = 3328;
  canvas.height = 576;
  const ctx = canvas.getContext('2d', { willReadFrequently: true });
  ctx.scale(PIXELS_PER_METER, PIXELS_PER_METER);

  function panel(x, y, w, h, color, radius = 0) {
    ctx.fillStyle = color;
    if (!radius) return ctx.fillRect(x, y, w, h);
    ctx.beginPath();
    ctx.roundRect(x, y, w, h, radius);
    ctx.fill();
  }

  function gradient(y, h, ...colors) {
    const g = ctx.createLinearGradient(0, y, 0, y + h);
    colors.forEach((color, index) => g.addColorStop(index / (colors.length - 1), color));
    return g;
  }

  function line(x0, y0, x1, y1, width, color) {
    ctx.strokeStyle = color;
    ctx.lineWidth = width;
    ctx.beginPath();
    ctx.moveTo(x0, y0);
    ctx.lineTo(x1, y1);
    ctx.stroke();
  }

  function label(text, x, y, size, color) {
    ctx.fillStyle = color;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.font = '700 ' + size + 'px "Noto Sans CJK JP", "Yu Gothic", sans-serif';
    ctx.fillText(text, x, y);
  }

  function paintBase(width) {
    const start = -width / 2;
    panel(start, 0, width, 3.42, '#fff0ce');
    panel(start, 0, width, 0.34, gradient(0, 0.34, '#e3e7df', '#b4c3be', '#6f898a'));
    panel(start, 0.31, width, 0.04, '#435959');
    panel(start, 0.35, width, 0.06, '#a29979');
    panel(start, 0.41, width, 0.05, '#e0d7b9');
    panel(start, 2.06, width, 1.4, gradient(2.06, 1.4, '#078f8a', '#037d7c', '#00636b'));
    panel(start, 2.06, width, 0.065, '#fcb65b');
    panel(start, 2.13, width, 0.016, '#ffefbf');
    panel(start, 2.19, width, 0.024, '#ffc66d');
    panel(start, 3.11, width, 0.01, '#38a298');
    panel(start, 3.15, width, 0.018, '#004e54');
    panel(start, 3.28, width, 0.1, '#203d48');
  }

  function windowPane(cx, top, width, height, seed, cab = false, wiper = false) {
    const x = cx - width / 2;
    panel(x - 0.024, top + 0.028, width + 0.048, height, '#9c9985', 0.1);
    panel(x, top, width, height, '#142d39', 0.095);
    panel(x + 0.022, top + 0.024, width - 0.044, height - 0.048, '#64858c', 0.075);
    ctx.save();
    ctx.beginPath();
    ctx.roundRect(x + 0.035, top + 0.035, width - 0.07, height - 0.07, 0.06);
    ctx.clip();
    panel(x, top, width, height, gradient(top, height, '#0b2339', '#1c425b', '#387e9a', '#173f55'));
    const end = top + height;
    if (!cab) {
      // A second row of glazing and shaded seat backs visible inside the cabin.
      panel(x, top + 0.39, width, 0.53, gradient(top + 0.39, 0.53, '#416579', '#87c6d0', '#44778b'));
      panel(x + width * 0.55, top + 0.38, 0.055, 0.6, '#25495a');
      for (let i = 0; i < Math.ceil(width / 0.46); i++) {
        const seatX = x + i * 0.46 - 0.05;
        panel(seatX, end - 0.32, 0.4, 0.35, '#183b50', 0.1);
        panel(seatX + 0.08, end - 0.33, 0.24, 0.13, '#739197', 0.03);
      }
      if (seed % 3 === 0) {
        const passenger = x + width * (seed === 3 ? 0.72 : 0.36);
        const head = end - (seed === 0 ? 0.63 : 0.56);
        panel(passenger - 0.105, head, 0.21, 0.265, '#233f52', 0.1);
        panel(passenger - 0.19, head + 0.22, 0.38, 0.55, '#233f52', 0.13);
        if (seed === 3) {
          panel(passenger - 0.18, head + 0.034, 0.36, 0.048, '#ffe6ae', 0.02);
          panel(passenger - 0.12, head - 0.04, 0.24, 0.1, '#e0bd83', 0.035);
        }
      }
    } else {
      panel(x, end - 0.15, width, 0.2, '#182e3b');
      panel(x, top, width, 0.14, '#0f2839');
    }
    const reflection = x + ((seed * 0.37) % 1) * width;
    line(reflection + 0.35, top, reflection - 0.45, end, 0.19, '#aeebff26');
    line(reflection + 0.56, top, reflection - 0.24, end, 0.055, '#d3fbff38');
    line(x, top + 0.09, x + width, top + 0.09, 0.01, '#a0c5cf88');
    if (wiper) {
      line(cx - 0.23, end, cx + 0.15, end - 0.6, 0.025, '#172632');
      line(cx - 0.24, end - 0.4, cx + 0.3, end - 0.66, 0.023, '#172632');
    }
    ctx.restore();
  }

  function passengerDoor(x) {
    panel(x - 0.745, 0.47, 1.49, 2.81, INK, 0.055);
    panel(x - 0.72, 0.5, 1.44, 2.74, '#f5e6c7', 0.04);
    panel(x - 0.72, 2.06, 1.44, 1.18, '#007271');
    panel(x - 0.72, 2.06, 1.44, 0.06, BRASS);
    panel(x - 0.72, 2.19, 1.44, 0.024, BRASS);
    panel(x - 0.019, 0.5, 0.038, 2.74, INK);
    panel(x - 0.74, 3.21, 1.48, 0.06, '#9aaba3');
    for (const side of [-1, 1]) {
      windowPane(x + side * 0.35, 0.73, 0.54, 1.2, 1);
      panel(x + side * 0.095 - 0.026, 2.3, 0.052, 0.19, '#a3b6ab', 0.015);
    }
    panel(x - 0.16, 0.4, 0.32, 0.063, '#b84d30', 0.02);
  }

  ctx.save();
  ctx.translate(SIDE_CENTER, 0);
  paintBase(17.1);
  for (const x of [-5.72, 5.72]) passengerDoor(x);
  for (let i = 0; i < 7; i++) {
    const center = (i - 3) * 1.36;
    windowPane(center, 0.69, 1.25, 1.265, i);
    panel(center - 0.61, 1, 1.22, 0.045, '#2b4d58');
    panel(center - 0.61, 1.005, 1.22, 0.016, '#a9bcb3');
    panel(center, 1.035, 0.03, 0.88, '#325364');
  }
  for (const side of [-1, 1]) {
    const x = 7.06 * side;
    windowPane(x, 0.69, 0.89, 1.26, 4, true);
    windowPane(7.89 * side, 0.69, 0.57, 1.26, 5, true);
    for (const edge of [-1, 1]) {
      panel(x + edge * 0.51, 0.55, 0.019, 2.7, '#274454');
    }
    panel(x - 0.51, 0.55, 1.04, 0.018, '#274454');
    panel(x - 0.4 * side, 2.27, 0.044, 0.27, '#bbc6b8');
    panel(x - 0.31, 2.9, 0.62, 0.1, '#345964', 0.03);
    panel(4.28 * side - 0.38, 0.431, 0.76, 0.195, '#233740', 0.04);
    label('海　岸', 4.28 * side, 0.524, 0.134, '#fff0c5');
  }
  panel(-0.99, 2.47, 1.98, 0.31, '#006468', 0.1);
  label('S E A S I D E    1 0 6', 0, 2.62, 0.144, '#ffe0a2');
  ctx.restore();

  ctx.save();
  ctx.translate(CAB_CENTER, 0);
  paintBase(3.3);
  for (const side of [-1, 1]) {
    windowPane(0.925 * side, 0.815, 0.86, 1.16, 2 + side, true, true);
    panel(0.44 * side - 0.018, 0.46, 0.036, 2.8, '#2d5051');
  }
  windowPane(0, 0.81, 0.71, 1.175, 1, true);
  panel(-0.52, 0.385, 1.04, 0.39, '#7f826e', 0.06);
  panel(-0.49, 0.41, 0.98, 0.34, '#193039', 0.04);
  label('海　岸', 0, 0.57, 0.247, '#fff6d1');
  label('106', 0.98, 2.99, 0.146, '#ffe2ab');
  // Circular wave headmark on the emergency door.
  ctx.save();
  ctx.translate(0, 2.64);
  panel(-0.345, -0.345, 0.69, 0.69, BRASS, 0.345);
  panel(-0.316, -0.316, 0.632, 0.632, '#144660', 0.316);
  panel(-0.125, -0.225, 0.25, 0.25, '#ffba5c', 0.125);
  for (let i = 0; i < 3; i++) {
    const y = i * 0.071 + 0.01;
    ctx.beginPath();
    ctx.moveTo(-0.245, y);
    ctx.bezierCurveTo(-0.04, y - 0.105, 0.02, y + 0.105, 0.245, y);
    ctx.lineWidth = 0.032;
    ctx.strokeStyle = '#efffef';
    ctx.stroke();
  }
  ctx.restore();
  ctx.restore();

  const map = new THREE.CanvasTexture(canvas);
  map.colorSpace = THREE.SRGBColorSpace;
  map.anisotropy = 4;
  return map;
}

// Sweep the same horizontal profile around all four walls. Adjacent halves of
// each corner meet on their 45° normals; the eaves curve into the roof.
function coachShell(map) {
  const vertices = [], normals = [], uv = [], indices = [];
  const profile = [
    [0.82, 0.085, -0.65], [0.91, 0.015, -0.26], [1.08, 0, 0],
    [3.79, 0, 0], [3.91, 0.009, 0.12], [4.01, 0.046, 0.57],
    [4.1, 0.155, 1.01], [4.15, 0.34, 1.46], [ROOF, 0.52, Math.PI / 2],
  ];
  const radius = 0.32;
  const samples = [-1, 1].flatMap(side => Array.from({ length: 5 }, (_, i) => ({
    side, angle: (side === -1 ? i - 4 : i) * Math.PI / 16,
  })));
  for (let wall = 0; wall < 4; wall++) {
    const sideWall = wall % 2 === 0;
    const half = (sideWall ? LENGTH : WIDTH) / 2;
    const distance = (sideWall ? WIDTH : LENGTH) / 2;
    const center = sideWall ? SIDE_CENTER : CAB_CENTER;
    const yaw = wall * Math.PI / 2;
    const cos = Math.cos(yaw), sin = Math.sin(yaw);
    const start = vertices.length / 3;
    profile.forEach(([y, inset, tilt], row) => {
      samples.forEach(({ side, angle }, col) => {
        const x = side * (half - radius - inset) + Math.sin(angle) * radius;
        const z = distance - inset - (1 - Math.cos(angle)) * radius;
        vertices.push(x * cos + z * sin, y, z * cos - x * sin);
        normals.push(Math.sin(yaw + angle) * Math.cos(tilt),
          Math.sin(tilt), Math.cos(yaw + angle) * Math.cos(tilt));
        uv.push((center + x) * PIXELS_PER_METER / map.image.width,
          1 - (ROOF - y) * PIXELS_PER_METER / map.image.height);
        if (row && col) {
          const right = start + row * samples.length + col;
          const below = right - samples.length;
          indices.push(below - 1, below, right, below - 1, right, right - 1);
        }
      });
    });
  }
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(vertices, 3));
  geometry.setAttribute('normal', new THREE.Float32BufferAttribute(normals, 3));
  geometry.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geometry.setIndex(indices);
  return geometry;
}

function equipment() {
  const parts = [];
  const yAxis = new THREE.Vector3(0, 1, 0);
  const dark = '#223646', steel = '#4c6168', edge = '#97aead';
  const chassis = '#152a35';

  function add(shape, x, y, z, tint) {
    const geometry = shape.toNonIndexed();
    const color = new THREE.Color(tint);
    const colors = new Float32Array(geometry.attributes.position.count * 3);
    for (let i = 0; i < colors.length; i += 3) color.toArray(colors, i);
    geometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));
    parts.push(geometry.translate(x, y, z));
  }
  function box(x, y, z, length, height, width, color) {
    add(new THREE.BoxGeometry(length, height, width), x, y, z, color);
  }
  function bar(start, end, radius, color) {
    const a = new THREE.Vector3(...start);
    const b = new THREE.Vector3(...end);
    const center = a.clone().lerp(b, 0.5);
    const shape = new THREE.CylinderGeometry(radius, radius, a.distanceTo(b), 8);
    shape.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(yAxis, b.sub(a).normalize()));
    add(shape, center.x, center.y, center.z, color);
  }

  for (let car = 0; car < 3; car++) {
    const x = -LENGTH / 2 - CAR_PITCH * car;
    box(x, 4.13, 0, 15.96, 0.06, 2.16, '#e4e6db');
    box(x, 0.83, 0, 16.86, 0.23, 3.04, dark);
    box(x, 0.65, 0, 16.2, 0.28, 2.35, chassis);
    for (const side of [-1, 1]) {
      box(x, 3.847, 1.605 * side, 16.54, 0.07, 0.064, '#778d8d');
      box(x, 0.909, 1.575 * side, 16.54, 0.056, 0.068, '#164350');
      for (const door of [-5.72, 5.72]) {
        box(x + door, 0.77, 1.53 * side, 1.53, 0.09, 0.32, steel);
        box(x + door, 0.8, 1.67 * side, 1.53, 0.05, 0.04, edge);
      }
    }
    // Bogies and axle boxes.
    for (const bogie of [-5.58, 5.58]) {
      const bx = x + bogie;
      box(bx, 0.51, 0, 3.48, 0.38, 2.07, chassis);
      for (const side of [-1, 1]) {
        box(bx, 0.455, side * 1.085, 3.2, 0.185, 0.17, steel);
        box(bx, 0.52, side * 1.12, 0.89, 0.4, 0.28, dark);
        for (const axle of [-1.1, 1.1]) {
          const wx = bx + axle;
          const wheel = new THREE.CylinderGeometry(0.412, 0.412, 0.18, 16);
          add(wheel.rotateX(Math.PI / 2), wx, 0.412, side * 0.721, '#21333b');
          box(wx, 0.41, side * 1.135, 0.47, 0.32, 0.2, dark);
          bar([wx, 0.41, side * 1.24], [wx, 0.41, side * 1.285], 0.115, edge);
        }
      }
    }
    for (let i = 0; i < 5; i++) {
      const px = x + (i - 2) * 1.45;
      box(px, 0.49, 0, 1.31, 0.49, 2.16, i % 2 ? dark : steel);
      for (const side of [-1, 1]) {
        box(px, 0.5, 1.09 * side, 1.04, 0.13, 0.04, dark);
      }
    }
    // Ducts and fans sit above the curved roof.
    for (const pos of [-1.6, 3.3]) {
      const fan = x + pos;
      box(fan, 4.2, 0, 2.68, 0.15, 1.89, '#7d9496');
      box(fan, 4.34, 0, 2.5, 0.2, 1.75, '#c9d0c9');
      for (const offset of [-0.62, 0.62]) {
        add(new THREE.CylinderGeometry(0.46, 0.5, 0.085, 12), fan + offset, 4.45, 0, '#62767a');
        for (let i = -2; i <= 2; i++) {
          box(fan + offset, 4.494, i * 0.15, 0.82, 0.025, 0.046, edge);
        }
      }
      for (const side of [-1, 1]) {
        box(fan, 4.33, 0.878 * side, 1.98, 0.09, 0.03, '#62767a');
      }
    }
    box(x, 4.19, -0.92, 14.9, 0.06, 0.07, edge);
    if (car < 2) {
      const connector = x - CAR_PITCH / 2;
      box(connector, 2.19, 0, 0.6, 2.75, 2.5, dark);
      for (let i = -1; i <= 1; i++) {
        box(connector + 0.15 * i, 2.2, 0, 0.082, 2.8, 2.54, steel);
      }
    }
    if (car !== 1) {
      const mount = x - 5.44;
      box(mount, 4.23, 0, 2.74, 0.16, 1.26, '#5c6b67');
      for (const side of [-1, 1]) {
        const z = side * 0.46;
        for (const direction of [-1, 1]) {
          const knee = [mount + direction * 1.14, 4.99, z];
          bar([mount + direction * 0.37, 4.32, z], knee, 0.047, dark);
          bar(knee, [mount + direction * 0.19, CONTACT_BAR_Y, z], 0.043, dark);
        }
      }
      for (const side of [-1, 1]) {
        const p = mount + side * 0.19;
        bar([p, CONTACT_BAR_Y, -0.93], [p, CONTACT_BAR_Y, 0.93], 0.041, dark);
        for (const sign of [-1, 1]) {
          bar([p, CONTACT_BAR_Y, sign * 0.93], [p, CONTACT_BAR_Y - 0.11, sign * 1.12], 0.032, dark);
        }
      }
    }
  }

  for (const end of [-1, 1]) {
    const nose = end === 1 ? 0 : -2 * CAR_PITCH - LENGTH;
    box(nose - end * 0.13, 0.75, 0, 0.55, 0.27, 2.88, '#435969');
    box(nose + end * 0.16, 0.78, 0, 0.07, 0.06, 2.79, edge);
    box(nose - end * 0.15, 0.44, 0, 0.3, 0.44, 2.56, '#38505e');
    box(nose + end * 0.18, 0.68, 0, 0.56, 0.28, 0.31, chassis);
    box(nose + end * 0.41, 0.68, 0, 0.15, 0.4, 0.51, '#253444');
    for (const side of [-1, 1]) {
      const z = 1.063 * side;
      const lamp = (radius, distance, color, y) => {
        const lens = new THREE.CylinderGeometry(radius, radius, 0.075, 16);
        add(lens.rotateZ(Math.PI / 2), nose + distance * end, y, z, color);
      };
      lamp(0.208, 0.026, '#153949', 1.77);
      lamp(0.175, 0.076, '#efc375', 1.77);
      lamp(0.143, 0.108, end === 1 ? '#fff5bc' : '#7b8d87', 1.77);
      lamp(0.086, 0.055, end === 1 ? '#a43f34' : '#ff2e29', 1.38);
      bar([nose + 0.05 * end, 1.03, 0.426 * side],
        [nose + 0.05 * end, 1.79, 0.426 * side], 0.024, '#d7e3cd');
    }
  }
  const geometry = mergeGeometries(parts);
  parts.forEach(part => part.dispose());
  return geometry;
}

function headlightMap() {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 128;
  const ctx = canvas.getContext('2d', { willReadFrequently: true });
  const gradient = ctx.createRadialGradient(64, 64, 0, 64, 64, 64);
  gradient.addColorStop(0, '#fffee4');
  gradient.addColorStop(0.25, '#ffefb4ef');
  gradient.addColorStop(0.35, '#ffd58885');
  gradient.addColorStop(0.57, '#ff9d4340');
  gradient.addColorStop(1, '#ff8d2300');
  ctx.fillStyle = gradient;
  ctx.fillRect(0, 0, 128, 128);
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  return texture;
}

export function createTrain() {
  const group = new THREE.Group();
  group.name = 'Seaside Express 106';
  const livery = paintLivery();
  const shell = coachShell(livery);
  const coaches = [];
  for (let i = 0; i < 3; i++) {
    coaches.push(shell.clone().translate(-LENGTH / 2 - CAR_PITCH * i, 0, 0));
  }
  const body = new THREE.Mesh(mergeGeometries(coaches), new THREE.MeshLambertMaterial({
    map: livery, emissive: 0xffffff, emissiveMap: livery, emissiveIntensity: 0.18,
  }));
  shell.dispose();
  coaches.forEach(coach => coach.dispose());
  const fittings = new THREE.Mesh(equipment(), new THREE.MeshLambertMaterial({ vertexColors: true }));
  for (const mesh of [body, fittings]) {
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    group.add(mesh);
  }
  const lamps = new THREE.MeshBasicMaterial({
    map: headlightMap(), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false,
  });
  const lens = new THREE.PlaneGeometry(1.35, 1.35).rotateY(Math.PI / 2);
  for (const side of [-1, 1]) {
    const glow = new THREE.Mesh(lens, lamps);
    glow.position.set(0.155, 1.77, 1.063 * side);
    group.add(glow);
  }
  function update(timeSeconds) {
    body.position.y = 0.006 * Math.sin(timeSeconds * 13.4) + 0.003 * Math.sin(timeSeconds * 19);
  }
  return { group, update };
}
