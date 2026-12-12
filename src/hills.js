import * as THREE from 'three';

// A low flower meadow follows the water. Farther inland it folds into wooded ridges.
const SPAN = 24;
const SECTIONS = 6;
const PERIOD = SPAN * SECTIONS;
const TAU = Math.PI * 2;
const color = hex => new THREE.Color(hex);

function randomStream(seed) {
  return () => {
    seed = (Math.imul(1664525, seed) + 1013904223) >>> 0;
    return seed / 4294967296;
  };
}

function shore(x) {
  const u = TAU * x / PERIOD;
  return 17.7 + 1.55 * Math.sin(u * 3 - 1.2) + 0.65 * Math.sin(u * 6 - 1.5)
    + 0.35 * Math.sin(u * 14) + 0.14 * Math.sin(u * 32);
}

function altitude(x, z) {
  const a = TAU * x / PERIOD;
  const d = z - shore(x);
  const shelf = THREE.MathUtils.smoothstep(d, -1.25, 4.8);
  const pasture = THREE.MathUtils.smoothstep(d, 4, 16);
  const hills = THREE.MathUtils.smoothstep(d, 12, 45);
  const ridge = 4.45 + 0.53 * Math.cos(a * 5 - 1.3) + 0.29 * Math.sin(a * 10 + z * 0.7);
  const peak = 8.5 + 3.4 * Math.sin(a * 2 + z * 0.12) + 2.2 * Math.cos(a * 3 - z * 0.17);
  return -0.46 + shelf * ridge + 2.2 * pasture + peak * hills
    + shelf * (0.25 * Math.cos(z * 1.4 + a * 8) + 0.08 * Math.sin(z * 3.1 - a * 16));
}

class Surface {
  positions = [];
  colors = [];
  indices = [];
  wind = [];
  uv = [];

  get vertexCount() {
    return this.positions.length / 3;
  }

  vertex(x, y, z, tint, sway = 0) {
    this.positions.push(x, y, z);
    this.colors.push(tint.r, tint.g, tint.b);
    this.wind.push(sway);
    return this.wind.length - 1;
  }

  quad(a, b, c, d) {
    this.indices.push(a, b, c, a, c, d);
  }

  mesh(material) {
    const geo = new THREE.BufferGeometry();
    geo.setIndex(this.indices);
    geo.setAttribute('position', new THREE.Float32BufferAttribute(this.positions, 3));
    geo.setAttribute('color', new THREE.Float32BufferAttribute(this.colors, 3));
    if (material.map) geo.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2));
    if (this.wind.some(w => w)) {
      geo.setAttribute('sway', new THREE.Float32BufferAttribute(this.wind, 1));
    }
    return new THREE.Mesh(geo, material);
  }
}

// Hand-painted petal variations share one transparent atlas and one draw call per patch.
function flowerAtlas() {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 512;
  const ctx = canvas.getContext('2d', { willReadFrequently: true });
  const random = randomStream(47);
  const palettes = [
    ['#fffcdf', '#f9c46d', '#fffef4'],
    ['#ffe5e3', '#f58e83', '#fff5eb'],
    ['#ffd14d', '#ff8f30', '#fffeb8'],
    ['#ff8e9d', '#d94b62', '#ffc0bc'],
  ];
  for (let n = 0; n < 16; n++) {
    const [petal, base, rim] = palettes[Math.floor(n / 4)];
    ctx.save();
    ctx.translate((n % 4) * 128 + 64, Math.floor(n / 4) * 128 + 64);
    const count = 8 + n % 4;
    for (let i = 0; i < count; i++) {
      ctx.rotate(TAU / count);
      const gradient = ctx.createLinearGradient(0, 9, 0, 53);
      gradient.addColorStop(0, base);
      gradient.addColorStop(0.45, petal);
      gradient.addColorStop(1, rim);
      ctx.fillStyle = gradient;
      ctx.beginPath();
      ctx.ellipse(0, 30, 10 + random() * 3, 21 + random() * 6, random() * 0.15, 0, TAU);
      ctx.fill();
    }
    ctx.fillStyle = '#e6781a';
    ctx.beginPath();
    ctx.arc(0, 0, 16, 0, TAU);
    ctx.fill();
    ctx.fillStyle = '#ffcb25';
    ctx.beginPath();
    ctx.arc(-1, -2, 14, 0, TAU);
    ctx.fill();
    ctx.fillStyle = '#ffea78';
    ctx.beginPath();
    ctx.ellipse(-4, -7, 7, 4, -0.4, 0, TAU);
    ctx.fill();
    ctx.restore();
  }
  const map = new THREE.CanvasTexture(canvas);
  map.colorSpace = THREE.SRGBColorSpace;
  return map;
}

function vegetationMaterial(time, map = null) {
  const mat = new THREE.MeshBasicMaterial({
    vertexColors: true, side: THREE.DoubleSide, map, alphaTest: map ? 0.36 : 0,
  });
  mat.onBeforeCompile = shader => {
    shader.uniforms.breeze = time;
    shader.vertexShader = 'uniform float breeze; attribute float sway;\n' + shader.vertexShader
      .replace('#include <begin_vertex>', `
        #include <begin_vertex>
        float gust = sin(position.x * 0.96 + position.z * 0.52 - breeze * 2.8);
        transformed.x += sway * (0.11 * gust + 0.06 * sin(position.z * 1.4 + breeze * 2.1));
        transformed.z += sway * 0.075 * sin(position.x * 0.42 + breeze * 1.8);
      `);
  };
  return mat;
}

// Small cool and warm brush marks break up large surfaces without more geometry.
function coastalTexture() {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 256;
  const ctx = canvas.getContext('2d', { willReadFrequently: true });
  const random = randomStream(895);
  ctx.fillStyle = '#d9d9d9';
  ctx.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 6400; i++) {
    const length = i < 350 ? 9 : random() * 4;
    ctx.fillStyle = random() > 0.5 ? '#fffec9b0' : '#375a6c55';
    ctx.beginPath();
    ctx.ellipse(256 * random(), 256 * random(), length, length * 0.53, random() - 0.5, 0, TAU);
    ctx.fill();
  }
  const map = new THREE.CanvasTexture(canvas);
  map.wrapS = map.wrapT = THREE.RepeatWrapping;
  return map;
}

// Faceted rocks and clipped coastal tree crowns have broad lit tops and cool undersides.
function mound(surface, random, x, y, z, rx, ry, rz, palette) {
  const [shade, middle, sun] = palette;
  const first = surface.vertex(x, y - ry, z, shade);
  for (let level = 0; level < 2; level++) {
    for (let n = 0; n < 7; n++) {
      const angle = TAU * n / 7 + level * 0.3;
      const r = (1.025 - level * 0.30) * (0.84 + random() * 0.3);
      const tint = (level ? middle : shade).clone().lerp(level ? sun : middle, 0.5 + 0.32 * Math.cos(angle));
      surface.vertex(x + rx * r * Math.cos(angle), y + ry * (level * 0.77 - 0.38 + random() * 0.28),
        z + rz * r * Math.sin(angle), tint);
    }
  }
  const top = surface.vertex(x + rx * 0.16, y + ry, z, sun);
  for (let n = 0; n < 7; n++) {
    const a = first + 1 + n;
    const b = first + 1 + (n + 1) % 7;
    surface.indices.push(first, b, a, top, a + 7, b + 7);
    surface.quad(a, b, b + 7, a + 7);
  }
}

const stone = ['#0b273c', '#354e63', '#c0ad90'].map(color);
const pine = ['#143f4e', '#1d6b49', '#9fcb4b'].map(color);
const bushes = ['#163d46', '#367b3d', '#a8cc53'].map(color);

function washAroundStone(land, x, z, r) {
  const edge = color('#e7ffff');
  const tide = color('#199baf');
  const ring = land.vertexCount;
  for (let i = 0; i < 12; i++) {
    const theta = i * TAU / 12;
    const band = Math.sin(x * 17.7 + theta * 3);
    const dx = Math.cos(theta) * r;
    const dz = 0.92 * Math.sin(theta) * r;
    const swell = 1.22 + 0.04 * band;
    const n = land.vertex(x + dx * 0.6, 0.025, z + dz * 0.6, tide);
    land.vertex(x + dx * swell, 0.03, z + dz * swell, band < 0 ? tide : edge);
    land.vertex(x + dx * (swell + 0.15), 0.035, z + dz * (swell + 0.15), edge);
    const next = ring + ((i + 1) % 12) * 3;
    land.quad(n, next, next + 1, n + 1);
    if (band > -0.75) land.quad(n + 1, next + 1, next + 2, n + 2);
  }
}

function coastalLand(left, random) {
  const land = new Surface();
  const offsets = [-1.75, -0.6, 0, 1, 1.8, 2.6, 3.2, 3.8, 4.6, 5.4, 6.2, 7, 8, 9, 11, 14, 17, 21,
    26, 31, 36, 41, 47, 53, 61, 68, 75, 84, 94, 105, 122];
  const columns = offsets.length;
  for (let i = 0; i <= SPAN; i++) {
    const x = left + i;
    for (let j = 0; j < columns; j++) {
      const d = offsets[j];
      const z = shore(x) + d;
      const y = altitude(x, z);
      const mottling = 0.5 + 0.25 * Math.sin(TAU * x / PERIOD * 7 + 0.84 * z)
        + 0.16 * Math.sin(TAU * x / PERIOD * 23 - 0.42 * z) + 0.09 * Math.sin(z);
      const tint = d < 2.6
        ? color('#193447').lerp(color('#8b927b'), Math.max(0, d * 0.35 + mottling * 0.27))
        : color('#38813b').lerp(color('#b5c83b'), mottling);
      if (d > 18) tint.lerp(color('#246f53'), 0.35);
      const n = land.vertex(x, y, z, tint);
      if (i && j) land.quad(n - columns - 1, n - 1, n, n - columns);
    }
  }
  for (let i = 0; i < 34; i++) {
    const x = left + random() * SPAN;
    const z = shore(x) - random() * 2.2;
    const r = 0.35 + random() ** 2 * 1.35;
    mound(land, random, x, 0.02, z, r, r * 0.83, r * 0.9, stone);
    if (r > 0.62) washAroundStone(land, x, z, r);
  }
  const foam = color('#eaffed');
  for (let band = 0; band < 2; band++) {
    const start = land.vertexCount;
    for (let n = 0; n <= SPAN * 3; n++) {
      const x = left + n / 3;
      const z = shore(x) - 2.5 - band * 0.77 + 0.24 * Math.sin(TAU * x / PERIOD * 49);
      const width = band === 0 ? 0.28 : 0.05;
      const pos = land.vertex(x, 0.045, z, foam);
      land.vertex(x, 0.045, z + random() * width, foam);
      if (pos > start && random() > band * 0.35 + 0.09) land.quad(pos - 2, pos, pos + 1, pos - 1);
    }
  }
  const pineBark = ['#213b36', '#4a4833', '#806a47'].map(color);
  for (let i = 0; i < 38; i++) {
    const x = left + random() * SPAN;
    const z = shore(x) + 13 + random() ** 2 * 70;
    const y = altitude(x, z);
    const r = 0.65 + random() ** 2 * 3;
    mound(land, random, x, y + r * 0.4, z, r * 1.45, r * 1.1, r, bushes);
    if (r < 1.9) continue;
    mound(land, random, x, y + r * 0.7, z, 0.25, 1.75 * r, 0.28, pineBark);
    mound(land, random, x, y + r * 1.85, z, r, r * 0.87, r, pine);
    mound(land, random, x + r * 0.9, y + r * 1.38, z - 0.5, r, r * 0.6, r, pine);
    mound(land, random, x - r * 0.83, y + r * 1.55, z + 0.72, r * 0.91, r * 0.6, r, pine);
  }
  // A world-space projection preserves brush scale between adjacent tiles.
  for (let i = 0; i < land.positions.length; i += 3) {
    const x = land.positions[i], y = land.positions[i + 1], z = land.positions[i + 2];
    land.uv.push((x + y * 0.5) / 8, (z - y * 0.75) / 8);
  }
  return land;
}

function meadow(left, random, grassMaterial, flowerMaterial) {
  const grass = new Surface();
  const flowers = new Surface();
  const base = color('#277639');
  const leaves = ['#88b62e', '#cae64a', '#a8ce32', '#f0df49', '#62bf48'].map(color);
  const white = color('#ffffff');
  for (let i = 0; i < 1340; i++) {
    const x = left + random() * SPAN;
    const z = shore(x) + 2.6 + random() ** 1.5 * 10;
    const y = altitude(x, z) - 0.065;
    const leaf = leaves[Math.floor(random() * leaves.length)];
    const height = 0.17 + random() * 0.53;
    for (let j = 0; j < 5; j++) {
      const h = height * (0.45 + random() * 0.73);
      const dx = random() * 0.64 - 0.15;
      const dz = random() * 0.66 - 0.33;
      const n = grass.vertex(x - 0.06, y, z + 0.04, base);
      grass.vertex(x + 0.06, y, z - 0.04, base);
      grass.vertex(x + dx, y + h, z + dz, leaf, h);
      grass.indices.push(n, n + 1, n + 2);
    }
  }
  for (let cluster = 0; cluster < 110; cluster++) {
    const cx = left + random() * SPAN;
    const cz = shore(cx) + 3.6 + random() ** 1.35 * 6;
    const hue = random();
    const row = hue < 0.55 ? 0 : hue < 0.74 ? 1 : hue < 0.9 ? 2 : 3;
    const h = 0.42 + random() * 0.55;
    for (let j = 0; j < 5; j++) {
      const x = cx + random() - 0.5;
      const z = cz + random() - 0.5;
      const y = altitude(x, z) - 0.06;
      const rise = h * (0.65 + random() * 0.58);
      const tip = x + random() * 0.44 - 0.09;
      const stem = grass.vertex(x - 0.014, y, z, base);
      grass.vertex(x + 0.014, y, z, base);
      grass.vertex(tip + 0.012, y + rise, z, leaves[0], rise);
      grass.vertex(tip - 0.012, y + rise, z, leaves[0], rise);
      grass.quad(stem, stem + 1, stem + 2, stem + 3);

      const radius = 0.06 + random() * 0.105;
      const angle = 0.66 + (random() - 0.5) * 1.85;
      const pitch = 0.45 + random() * 0.98;
      const c = Math.cos(angle), s = Math.sin(angle);
      const u = Math.floor(random() * 4) * 0.25;
      const v = 0.75 - row * 0.25;
      const first = flowers.vertexCount;
      for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
        const depth = b * Math.sin(pitch);
        flowers.vertex(tip + radius * (a * c - depth * s),
          y + rise + radius * b * Math.cos(pitch),
          z - radius * (a * s + depth * c), white, rise);
        flowers.uv.push(u + (a + 1) * 0.125, v + (b + 1) * 0.125);
      }
      flowers.quad(first, first + 1, first + 2, first + 3);
    }
  }
  const patch = new THREE.Group();
  patch.add(grass.mesh(grassMaterial), flowers.mesh(flowerMaterial));
  return patch;
}

export function createHills() {
  const group = new THREE.Group();
  const time = { value: 0 };
  const landMaterial = new THREE.MeshBasicMaterial({
    vertexColors: true, side: THREE.DoubleSide, map: coastalTexture(),
  });
  const grassMaterial = vegetationMaterial(time);
  const flowerMaterial = vegetationMaterial(time, flowerAtlas());
  const meadows = [];
  const sections = [];
  for (let i = 0; i < SECTIONS; i++) {
    const random = randomStream(2137 + i * 581);
    const terrain = coastalLand(i * SPAN, random).mesh(landMaterial);
    for (let j = 0; j < 5; j++) {
      const tile = terrain.clone();
      sections.push({ tile, center: (i + 0.5) * SPAN, j });
      group.add(tile);
    }
    const patch = meadow(i * SPAN, random, grassMaterial, flowerMaterial);
    meadows.push({ patch, center: (i + 0.5) * SPAN });
    group.add(patch);
  }
  function update(seconds, trainX) {
    time.value = seconds;
    for (const { tile, center, j } of sections) {
      tile.position.x = PERIOD * (Math.round((trainX - center) / PERIOD) + j - 2);
    }
    for (const { patch, center } of meadows) {
      patch.position.x = PERIOD * Math.round((trainX - center) / PERIOD);
    }
  }
  update(0, 0);
  return { group, update };
}
