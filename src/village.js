import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { wrap } from './horizon.js';

export const ISLAND_SPACING = 540;
export function islandPosition(x) {
  return new THREE.Vector3(wrap(-39,x,ISLAND_SPACING),0,-86);
}
const TAU = Math.PI * 2;
const cream = 0xfff7d9;
const shutters = 0x225967;
const vermilion = 0xf34827;
const gallery = 0x47586a;

export function createVillage() {
  const group = new THREE.Group();
  group.name = 'Lighthouse island';
  const shapes = [];
  let seed = 2729;
  function random() {
    seed = (seed * 16807) % 2147483647;
    return seed / 2147483647;
  }

  function paint(geometry, x, y, z, color) {
    const shape = geometry.index ? geometry.toNonIndexed() : geometry;
    const positions = shape.getAttribute('position');
    const tint = new THREE.Color(color);
    const colors = new Float32Array(positions.count * 3);
    for (let i = 0; i < positions.count; i++) tint.toArray(colors, i * 3);
    shape.setAttribute('color', new THREE.BufferAttribute(colors, 3));
    shapes.push(shape.translate(x, y, z));
  }
  function box(x, y, z, width, height, depth, color, pitch = 0) {
    paint(new THREE.BoxGeometry(width, height, depth).rotateX(pitch), x, y, z, color);
  }
  function clump(x, y, z, width, height, depth, color) {
    const form = new THREE.DodecahedronGeometry(1).rotateY(random() * TAU);
    form.scale(width, height, depth).rotateZ((random() - 0.5) * 0.43);
    paint(form, x, y, z, color);
    // Cool crevices and softly rolled highlights help separate the rocks.
    const { position, normal, color: tint } = form.attributes;
    const point = new THREE.Vector3();
    const scale = new THREE.Vector3(width,height,depth);
    const n = new THREE.Vector3();
    for (let i = 0; i < position.count; i++) {
      point.fromBufferAttribute(position,i).divide(scale).normalize();
      n.fromBufferAttribute(normal,i).lerp(point,.48).normalize();
      normal.setXYZ(i,n.x,n.y,n.z);
      const value = .87 + point.y * .32;
      tint.setXYZ(i,tint.getX(i)*value,tint.getY(i)*value,tint.getZ(i)*(.6 + .43*value));
    }
  }

  // A level keeper's yard sits above a broken skirt of sea rocks.
  const bluff = new THREE.CylinderGeometry(15.6, 22.4, 6, 23).scale(1, 1, 0.56);
  paint(bluff, 0, 1.88, 0, 0x8e9081);
  paint(new THREE.CylinderGeometry(15.7, 16.3, 0.5, 23).scale(1, 1, 0.56),
    0, 4.75, 0, 0x95bd4b);
  const stone = [0x596c70, 0x9c9985, 0x77847d, 0x7a7973];
  const leaves = [0x499047, 0x70b442, 0x97c547, 0x609c3b];
  for (let i = 0; i < 47; i++) {
    const angle = TAU * i / 47;
    const x = Math.sin(angle);
    const z = Math.cos(angle) * 0.56;
    const edge = 20 + random() * 3;
    clump(x * edge, 0.46, z * edge, 2.9, 0.9 + random() * 1.4, 1.9, stone[i % 4]);
    clump(x * 17.4, 2.44, z * 17.4, 3.4, 1.9 + random() * 0.9, 2.35, stone[(i + 2) % 4]);
    const distance = 15.3 + random() * 1.5;
    clump(x * distance, 4.44, z * distance, 2.88, 0.83 + random(), 1.8, leaves[i % 4]);
  }

  function blackPine(x, z, height) {
    box(x, 5 + height * 0.32, z, 0.3, height * 0.67, 0.32, 0x494541);
    const crown = 5 + height * 0.7;
    clump(x - 0.35, crown - 0.5, z, height * 0.48, 1.46, 1.8, 0x17584c);
    clump(x - 1.27, crown + 0.14, z, height * 0.39, 1.28, 1.58, 0x25754d);
    clump(x, crown + 0.68, z, height * 0.36, 1.34, 1.58, 0x3f8d43);
    clump(x + 0.66, crown + 0.77, z + 0.3, height * 0.2, 0.94, 1.26, 0x7fb345);
  }
  for (let i = 0; i < 11; i++) {
    const x = -13 + 2.43 * i;
    blackPine(x, -Math.sqrt(196 - x * x) * 0.48, 2.9 + random() * 4.4);
  }
  blackPine(11, 1.1, 4.6);
  blackPine(13, 2, 3.5);
  blackPine(-13, 2, 4.4);
  blackPine(-5.65, 4.46, 2.8);

  function cottage(x, z, width, roofing) {
    box(x, 6.32, z, width, 2.7, 3.8, cream);
    box(x, 5.22, z, width + 0.12, 0.48, 3.92, 0x8e8c74);
    box(x, 7.58, z, width + 0.62, 0.17, 4.54, 0x603b35);
    for (const side of [-1, 1]) {
      box(x, 8.16, z + side * 1.12, width + 0.6, 0.21, 2.55, roofing, side * 0.48);
      box(x, 6.51, z + side * 1.925, width * 0.19, 2.13, 0.1, shutters);
      for (const sign of [-1, 1]) {
        const windowX = x + sign * width * 0.3;
        box(windowX, 6.62, z + side * 1.92, 1.17, 1.05, 0.12, shutters);
        box(windowX, 6.63, z + side * 2, 0.07, 1.04, 0.06, cream);
        box(windowX, 6.04, z + side * 2, 1.35, 0.09, 0.15, 0xab532d);
      }
      box(x + side * width / 2, 6.64, z, 0.08, 1.1, 1.65, shutters);
    }
    const gable = new THREE.CylinderGeometry(1, 1, width, 3)
      .rotateZ(Math.PI / 2).rotateX(-Math.PI / 2).scale(1, 0.78, 2.25);
    paint(gable, x, 7.97, z, cream);
    box(x, 8.76, z, width + 0.69, 0.16, 0.19, 0x99432c);
    box(x - 1.59, 8.6, z - 0.65, 0.48, 1.63, 0.53, 0xf1dab6);
    box(x - 1.59, 9.44, z - 0.65, 0.61, 0.14, 0.68, roofing);
  }
  cottage(-9.15, 0.39, 5.5, 0xc15832);
  cottage(-1.18, 2.39, 6.21, 0xe96532);

  // Concentric lantern room, gallery railing and a projecting weather cap.
  const tx = 6.3;
  const tz = -0.9;
  function tower(bottom, top, rBottom, rTop, color) {
    const shape = new THREE.CylinderGeometry(rTop, rBottom, top - bottom, 20);
    paint(shape, tx, (bottom + top) / 2, tz, color);
  }
  tower(4.95, 5.54, 2.47, 2.34, 0xc2b9a0);
  tower(5.54, 13.96, 2.12, 1.44, 0xfffcf2);
  tower(13.96, 14.58, 1.44, 2.08, 0xe9ecdc);
  tower(14.58, 14.84, 2.16, 2.16, cream);
  tower(14.84, 15.19, 1.24, 1.24, vermilion);
  tower(15.19, 16.7, 1.14, 1.14, 0x4b899b);
  tower(16.49, 16.7, 1.145, 1.145, 0x25495c);
  tower(16.7, 16.95, 1.48, 1.48, 0xd53624);
  tower(16.95, 17.88, 1.54, 0.21, vermilion);
  tower(17.88, 18.12, 0.22, 0.18, 0x9f3f24);
  tower(18.12, 19.1, 0.05, 0.04, gallery);
  for (const level of [15.22, 15.66]) {
    const rail = new THREE.TorusGeometry(2.01, 0.044, 4, 24).rotateX(Math.PI / 2);
    paint(rail, tx, level, tz, gallery);
  }
  for (let i = 0; i < 12; i++) {
    const dx = Math.sin(TAU * i / 12);
    const dz = Math.cos(TAU * i / 12);
    box(tx + dx * 2.01, 15.24, tz + dz * 2.01, 0.063, 0.86, 0.063, gallery);
    box(tx + dx * 1.14, 15.95, tz + dz * 1.14, 0.09, 1.62, 0.09, vermilion);
  }
  for (const y of [9.62, 12.45]) {
    const r = 2.12 - (y - 5.54) * 0.081;
    box(tx, y, tz + r, 0.54, 1.1, 0.18, shutters);
    box(tx + r, y, tz, 0.18, 1.1, 0.54, shutters);
  }
  box(tx, 6.47, tz + 2.04, 1.07, 2.21, 0.25, shutters);
  box(tx, 7.64, tz + 2.17, 1.48, 0.14, 0.73, vermilion);
  box(tx, 5.025, 4.2, 1.63, 0.06, 5.2, 0xe5cb9b);
  // Leave the lighthouse path open through the fence.
  for (const x of [0.6, 1.7, 2.8, 3.9, 5, 7.5, 8.6, 9.7, 10.8]) {
    box(x, 5.43, 5.44, 0.088, 0.86, 0.088, cream);
  }
  for (const y of [5.36, 5.76]) {
    box(2.8, y, 5.44, 4.4, 0.065, 0.065, cream);
    box(9.15, y, 5.44, 3.3, 0.065, 0.065, cream);
  }
  const mesh = new THREE.Mesh(mergeGeometries(shapes),
    new THREE.MeshLambertMaterial({ vertexColors: true }));
  mesh.receiveShadow = true;
  group.add(mesh);
  return group;
}
