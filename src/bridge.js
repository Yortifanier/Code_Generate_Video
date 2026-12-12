import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const SECTION = 48;
const PIER_SPACING = 12;
const CONTACT_HEIGHT = 10.1;
const steel = 0x588996;
const edge = 0x90bdbe;
const shadow = 0x29485a;
const enamel = 0xe8d7ab;
const unitBox = new THREE.BoxGeometry();

// Batch the sections once, then share their geometry across the entire causeway.
class Parts {
  pieces = [];

  add(geometry, color) {
    const count = geometry.attributes.position.count;
    const colors = new Float32Array(count * 3);
    const tint = new THREE.Color(color);
    for (let i = 0; i < count; i++) tint.toArray(colors, i * 3);
    geometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));
    this.pieces.push(geometry);
  }

  box(x, y, z, width, height, depth, color) {
    this.add(unitBox.clone().scale(width, height, depth).translate(x, y, z), color);
  }

  beam(from, to, thickness, color) {
    const start = new THREE.Vector3(...from);
    const end = new THREE.Vector3(...to);
    const direction = end.clone().sub(start);
    const box = unitBox.clone().scale(thickness, direction.length(), thickness);
    const rotation = new THREE.Quaternion().setFromUnitVectors(
      new THREE.Vector3(0, 1, 0), direction.normalize()
    );
    box.applyQuaternion(rotation);
    const midpoint = start.lerp(end, 0.5);
    this.add(box.translate(midpoint.x, midpoint.y, midpoint.z), color);
  }

  column(x, base, z, height, bottomRadius, topRadius, color, depth = 1) {
    const column = new THREE.CylinderGeometry(topRadius, bottomRadius, height, 16);
    this.add(column.scale(1, 1, depth).translate(x, base + height * 0.5, z), color);
  }

  mesh(material) {
    const geometry = mergeGeometries(this.pieces);
    geometry.computeBoundingSphere();
    this.pieces.length = 0;
    const mesh = new THREE.Mesh(geometry, material);
    mesh.receiveShadow = true;
    return mesh;
  }
}

// Salt bleaching, streaks below runoff points and a darker splash zone.
function concreteMap() {
  const side = 128;
  const data = new Uint8Array(side * side * 4);
  let seed = 719;
  function random() {
    seed = (seed * 16807) % 2147483647;
    return seed / 2147483647;
  }
  for (let x = 0; x < side; x++) {
    const stain = Math.pow(random(), 5) * 30;
    for (let y = 0; y < side; y++) {
      const i = 4 * (y * side + x);
      const value = 242 + random() * 12 - stain * y / side;
      data[i] = value;
      data[i + 1] = value;
      data[i + 2] = value;
      data[i + 3] = 255;
    }
  }
  const texture = new THREE.DataTexture(data, side, side);
  texture.generateMipmaps = true;
  texture.minFilter = THREE.LinearMipmapLinearFilter;
  texture.magFilter = THREE.LinearFilter;
  texture.needsUpdate = true;
  return texture;
}

function buildPier(piers, frame, x) {
  // Keep the dark foot submerged even at a wave trough.
  piers.column(x, -0.85, 0, 1.02, 1.39, 1.35, 0x50767b, 1.23);
  piers.column(x, 0.17, 0, 0.24, 1.35, 1.32, 0x81968e, 1.23);
  piers.column(x, 0.41, 0, 0.12, 1.32, 1.08, 0xd4cdb7, 1.23);
  piers.column(x, 0.53, 0, 0.28, 1.08, 1.06, 0xb9b8a7, 1.43);
  piers.column(x, 0.81, 0, 1.30, 1.06, 0.96, 0xf6ead3, 1.43);
  piers.column(x, 2.11, 0, 0.48, 0.96, 1.14, 0xc0c4bb, 1.43);
  piers.box(x, 2.72, 0, 2.29, 0.26, 3.95, 0xe4dfcb);
  piers.box(x, 2.865, 0, 2.36, 0.04, 4.02, 0xfff0d6);
  piers.box(x, 2.886, -0.08, 2.3, 0.006, 3.54, 0xacb8ad);
  for (const sign of [-1, 1]) {
    frame.box(x, 2.99, sign * 1.53, 0.93, 0.22, 0.48, shadow);
    frame.box(x, 3.07, sign * 1.53, 1.03, 0.08, 0.52, steel);
  }
}

function buildTrack(frame, fine) {
  frame.box(0, 3.66, 0, SECTION, 0.56, 3.12, shadow);
  frame.box(0, 4.02, 0, SECTION, 0.15, 4.12, steel);
  frame.box(0, 4.12, 0, SECTION, 0.12, 3.56, 0x6a6561);
  frame.box(0, 4.21, 0, SECTION, 0.07, 3.15, 0x988677);
  for (let i = 0; i < 80; i++) {
    const x = i * 0.6 - 23.7;
    fine.box(x, 4.27, 0, 0.22, 0.12, 2.52, i % 3 ? 0x695344 : 0x856953);
  }
  for (const sign of [-1, 1]) {
    const z = sign * 0.72;
    frame.box(0, 4.35, z, SECTION, 0.04, 0.15, 0x6f5546);
    frame.box(0, 4.41, z, SECTION, 0.09, 0.05, 0x9a755b);
    frame.box(0, 4.475, z, SECTION, 0.05, 0.085, 0xe2d3b7);
    frame.box(0, 4.10, sign * 2, SECTION, 0.12, 0.19, edge);
    frame.box(0, 3.87, sign * 1.98, SECTION, 0.083, 0.09, shadow);
    frame.box(0, 4.42, sign * 1.99, SECTION, 0.04, 0.04, enamel);
    for (let x = -24; x < 24; x += 2) {
      fine.box(x, 4.27, sign * 1.99, 0.05, 0.37, 0.05, 0xbad1cb);
      fine.beam([x, 3.61, sign * 1.63], [x, 3.96, sign * 2], 0.06, steel);
    }
  }
}

function buildGirder(frame, fine, x) {
  for (const sign of [-1, 1]) {
    frame.box(x, 3.54, sign * 1.55, 11.94, 0.81, 0.19, 0x3f6a7a);
    frame.box(x, 3.14, sign * 1.55, 11.98, 0.12, 0.41, steel);
    frame.box(x, 3.91, sign * 1.55, 11.98, 0.11, 0.42, shadow);
    fine.box(x, 3.19, sign * 1.75, 11.97, 0.03, 0.055, edge);
    for (let i = 0; i < 6; i++) {
      const left = x - 6 + 2 * i;
      const z = sign * 1.68;
      fine.box(left, 3.53, z, 0.08, 0.76, 0.18, 0x84acb0);
      for (const y of [3.28, 3.8]) {
        fine.box(left, y, sign * 1.77, 0.046, 0.044, 0.024, 0xb3c9bf);
      }
      const up = i < 3;
      fine.beam([left, up ? 3.84 : 3.22, z], [left + 2, up ? 3.22 : 3.84, z],
        0.085, 0x709ca4);
    }
  }
}

function buildCatenary(frame, fine) {
  const x = -16;
  const z = -2.08;
  frame.box(x, 3.89, z, 0.55, 0.53, 0.59, shadow);
  frame.column(x, 4.13, z, 7.66, 0.132, 0.081, 0xc5c0ad);
  frame.column(x, 4.13, z, 0.48, 0.178, 0.178, 0x525c5c);
  for (let i = 0; i < 4; i++) {
    fine.column(x, 4.61 + i * 0.2, z, 0.2, 0.14, 0.14, i % 2 ? 0x414d49 : 0xffb841);
  }
  for (const y of [9.42, 11.29, 11.68]) {
    fine.column(x, y, z, 0.095, 0.117, 0.117, shadow);
  }
  // A cantilever on the seaward side holds both contact and messenger wires.
  frame.beam([x, 9.47, z], [x, 11.02, 0.22], 0.061, 0x516471);
  frame.beam([x, 11.37, z], [x, 11.02, 0], 0.043, shadow);
  frame.beam([x, 10.29, -1.05], [x, CONTACT_HEIGHT, 0.08], 0.043, shadow);
  fine.beam([x, 9.63, -1.86], [x, 9.88, -1.5], 0.12, enamel);
  fine.beam([x, 11.31, -1.79], [x, 11.26, -1.5], 0.1, enamel);
  frame.box(x + 24, CONTACT_HEIGHT, 0, SECTION, 0.025, 0.025, 0x293845);
  const height = t => 11.02 - 2.56 * t * (1 - t);
  for (let i = 0; i < 8; i++) {
    const start = x + i * 6;
    const y = height(i / 8);
    frame.beam([start, y, 0], [start + 6, height((i + 1) / 8), 0], 0.026, 0x354856);
    fine.beam([start, y, 0], [start, CONTACT_HEIGHT, 0], 0.016, shadow);
  }
}

function buildSignal(material) {
  const signal = new Parts();
  const x = 6;
  const z = -2.05;
  signal.box(x, 4.05, z, 0.48, 0.61, 0.52, 0x8c9690);
  signal.column(x, 4.34, z, 3.95, 0.079, 0.068, 0xc0c7bc);
  signal.box(x, 8.24, z, 0.25, 1.03, 0.41, 0x273947);
  for (let i = 0; i < 3; i++) {
    const y = 7.91 + i * 0.33;
    signal.box(x - 0.20, y + 0.117, z, 0.17, 0.032, 0.24, 0x15263a);
    signal.add(new THREE.SphereGeometry(0.095, 8, 6).translate(x - 0.104, y, z),
      i === 2 ? 0x71ffad : 0x101c27);
  }
  return signal.mesh(material);
}

export function createBridge() {
  const group = new THREE.Group();
  group.name = 'Coastal railway';
  const frame = new Parts();
  const piers = new Parts();
  const fine = new Parts();
  for (let x = -24; x < 24; x += PIER_SPACING) {
    buildPier(piers, frame, x);
    buildGirder(frame, fine, x + PIER_SPACING / 2);
  }
  buildTrack(frame, fine);
  buildCatenary(frame, fine);
  const painted = new THREE.MeshLambertMaterial({ vertexColors: true });
  const concrete = new THREE.MeshLambertMaterial({ vertexColors: true, map: concreteMap() });
  const structure = frame.mesh(painted);
  const supports = piers.mesh(concrete);
  const detail = fine.mesh(painted);
  const signal = buildSignal(painted);
  const segments = [];
  for (let i = -9; i <= 9; i++) {
    const segment = new THREE.Group();
    const smallParts = detail.clone();
    const light = signal.clone();
    segment.add(structure.clone(), supports.clone(), smallParts, light);
    group.add(segment);
    segments.push({ segment, smallParts, light, offset: i });
  }
  let previousCenter;
  function update(trainX) {
    const center = Math.round(trainX / SECTION);
    if (previousCenter === center) return;
    previousCenter = center;
    for (const { segment, smallParts, light, offset } of segments) {
      const index = center + offset;
      segment.position.x = index * SECTION;
      smallParts.visible = Math.abs(offset) <= 4;
      light.visible = index % 3 === 0;
    }
  }
  update(0);
  return { group, update };
}
