import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

function canvasTexture(width, height, paint) {
  const canvas = document.createElement('canvas');
  canvas.width = width;
  canvas.height = height;
  paint(canvas.getContext('2d', { willReadFrequently: true }), width, height);
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.anisotropy = 4;
  return texture;
}

function timber() {
  const map = canvasTexture(512, 256, (ctx, w, h) => {
    ctx.fillStyle = '#b97a47';
    ctx.fillRect(0, 0, w, h);
    for (let row = 0; row < 150; row++) {
      ctx.beginPath();
      for (let x = 0; x <= w; x += 2) {
        const grain = Math.sin(2 * Math.PI * x / w + row * .058);
        const y = row * 1.72 + grain * (5 + 3 * Math.sin(row * .3));
        ctx.lineTo(x, y);
      }
      ctx.strokeStyle = row % 4 ? 'rgba(92,42,16,0.13)' : 'rgba(255,220,144,0.27)';
      ctx.lineWidth = row % 7 ? .9 : 3;
      ctx.stroke();
    }
  });
  return new THREE.MeshLambertMaterial({map});
}

function windowPath(outset) {
  const x = 1.12 + outset, y = .525 + outset, r = .107 + outset;
  const path = new THREE.Shape();
  path.moveTo(-x + r, -y);
  path.lineTo(x - r, -y);
  path.absarc(x - r, -y + r, r, -Math.PI / 2, 0);
  path.lineTo(x, y - r);
  path.absarc(x - r, y - r, r, 0, Math.PI / 2);
  path.lineTo(-x + r, y);
  path.absarc(-x + r, y - r, r, Math.PI / 2, Math.PI);
  path.lineTo(-x, -y + r);
  path.absarc(-x + r, -y + r, r, Math.PI, Math.PI * 1.5);
  return path;
}

function glassReflection() {
  const map = canvasTexture(1024, 512, (ctx, w, h) => {
    const shade = ctx.createLinearGradient(0, 0, 0, h);
    shade.addColorStop(0, 'rgba(16,47,73,.42)');
    shade.addColorStop(.045, 'rgba(21,79,94,.07)');
    shade.addColorStop(.45, 'rgba(180,236,246,.01)');
    shade.addColorStop(1, 'rgba(247,242,218,.10)');
    ctx.fillStyle = shade;
    ctx.fillRect(0, 0, w, h);
    ctx.transform(1, 0, -.37, 1, 0, 0);
    for (const [left, width, opacity] of [[115, 94, .064], [222, 14, .08], [870, 7, .075], [897, 51, .04]]) {
      ctx.fillStyle = 'rgba(248,253,255,' + opacity + ')';
      ctx.fillRect(left, 0, width, h);
    }
  });
  return new THREE.MeshBasicMaterial({map, transparent: true, depthWrite: false});
}

// Local units are metres from the rail. The camera and scene share the train's translation.
export function createInterior() {
  const group = new THREE.Group();
  const cabin = new THREE.Group();
  cabin.position.x = -8.5;
  group.add(cabin);
  const eye = new THREE.Vector3(-8.67, 2.368, -.06);
  const target = new THREE.Vector3(-8.48, 2.321, -1.48);
  const wood = timber();
  const metal = new THREE.MeshPhongMaterial({color: 0xc5c6b9, specular: 0xebf5fe, shininess: 40});
  const light = color => new THREE.MeshBasicMaterial({color});
  const paint = color => new THREE.MeshLambertMaterial({color});
  const ivory = paint(0xf9e5bb);
  const rubber = paint(0x263439);
  const shadow = paint(0x5b3927);
  const chrome = light(0xfff8d5);
  const seatFabric = paint(0x176671);
  const piping = paint(0x5ca69f);

  function mesh(geometry, material, x, y, z, parent = cabin) {
    const obj = new THREE.Mesh(geometry, material);
    obj.position.set(x, y, z);
    parent.add(obj);
    return obj;
  }

  function block(material, x, y, z, width, height, depth, radius = 0, parent) {
    const geometry = radius
      ? new RoundedBoxGeometry(width, height, depth, 3, radius)
      : new THREE.BoxGeometry(width, height, depth);
    return mesh(geometry, material, x, y, z, parent);
  }

  const wall = new THREE.Shape();
  wall.moveTo(-1.32, -1.36);
  wall.lineTo(1.32, -1.36);
  wall.lineTo(1.32, 1.36);
  wall.lineTo(-1.32, 1.36);
  wall.closePath();
  wall.holes.push(windowPath(.105));
  const panel = mesh(new THREE.ShapeGeometry(wall), ivory, 0, 2.365, -1.46);
  const glazing = glassReflection();
  const frame = new THREE.Group();
  cabin.add(frame);
  // The raised rim casts a narrow shadow around the sunlit side of the window.
  function rim(inner, outer, z, material) {
    const shape = windowPath(outer);
    shape.holes.push(windowPath(inner));
    mesh(new THREE.ExtrudeGeometry(shape, {depth: .012, bevelEnabled: false}), material, 0, 2.365, z, frame);
  }
  rim(.101, .117, -1.46, shadow);
  rim(.053, .103, -1.448, paint(0xc8864c));
  rim(.049, .056, -1.441, light(0xffd18a));
  rim(.022, .051, -1.455, metal);
  rim(.003, .026, -1.469, rubber);
  rim(0, .006, -1.476, paint(0xd9f4f1));
  mesh(new THREE.PlaneGeometry(2.26, 1.07), glazing, 0, 2.365, -1.479, frame);
  for (const side of [-1, 1]) {
    const x = side * 2.64;
    const wallCopy = panel.clone();
    wallCopy.position.x = x;
    cabin.add(wallCopy);
    const rimCopy = frame.clone();
    rimCopy.position.x = x;
    cabin.add(rimCopy);
    block(wood, side * 1.32, 2.39, -1.45, .045, 2.52, .05, .006);
    for (const vertical of [-.38, .38]) {
      mesh(new THREE.SphereGeometry(.009, 8, 5), metal, side * 1.199, 2.365 + vertical, -1.436);
    }
  }
  block(wood, 0, 1.769, -1.333, 7.88, .064, .315, .013);
  block(shadow, 0, 1.747, -1.173, 7.88, .018, .012);
  block(chrome, 0, 1.792, -1.174, 7.88, .004, .008);
  block(shadow, 0, 1.805, -1.396, 7.88, .009, .06);
  block(wood, 0, 3.053, -1.433, 7.88, .067, .07, .01);
  block(chrome, 0, 3.029, -1.396, 7.88, .005, .005);
  block(ivory, 0, 3.67, 0, 8, .1, 3.2);
  block(shadow, 0, 1, 0, 8, .1, 3.2);
  // Woven seat backs and piping frame the view when looking along the coach.
  const woven = canvasTexture(128, 128, (ctx, w, h) => {
    ctx.fillStyle = '#146571';
    ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = '#297779';
    for (let x = 0; x < w; x += 8) {
      for (let y = 0; y < h; y += 8) ctx.fillRect(x + y % 16 / 2, y, 3, 4);
    }
  });
  woven.wrapS = woven.wrapT = THREE.RepeatWrapping;
  woven.repeat.set(7, 5);
  seatFabric.map = woven;
  seatFabric.color.set(0xffffff);
  for (const side of [-1, 1]) {
    const x = side * 1.069;
    block(seatFabric, x, 1.765, -.65, .20, 1.021, 1.25, .080);
    block(piping, x - side * .026, 1.769, -.65, .153, 1.038, 1.253, .071);
    block(seatFabric, x - side * .051, 1.768, -.65, .138, 1.025, 1.222, .061);
    block(ivory, x - side * .089, 2.161, -.82, .073, .256, .496, .028);
  }

  // A cedar table catches the oblique light. The paper ticket is stamped with a sea motif.
  block(wood, 0, 1.795, -1.18, 1.62, .057, .477, .024);
  block(shadow, 0, 1.775, -.939, 1.574, .019, .009);
  const sunlight = canvasTexture(1024, 256, (ctx, w, h) => {
    const pool = ctx.createLinearGradient(0, 0, w, 0);
    pool.addColorStop(0, 'rgba(59,37,42,.18)');
    pool.addColorStop(.12, 'rgba(255,227,155,.26)');
    pool.addColorStop(.72, 'rgba(255,213,118,.15)');
    pool.addColorStop(1, 'rgba(61,35,32,.24)');
    ctx.fillStyle = pool;
    ctx.fillRect(0, 0, w, h);
    ctx.transform(1, 0, .53, 1, 0, 0);
    ctx.fillStyle = 'rgba(68,34,27,.25)';
    ctx.fillRect(-200, 0, 257, h);
    ctx.fillRect(773, 0, 25, h);
    ctx.fillRect(822, 0, 12, h);
  });
  const litTable = mesh(new THREE.PlaneGeometry(1.58, .441),
    new THREE.MeshBasicMaterial({map: sunlight, transparent: true, depthWrite: false}), 0, 1.8237, -1.18);
  litTable.rotation.x = -Math.PI / 2;
  const ticket = canvasTexture(512, 224, (ctx, w, h) => {
    ctx.fillStyle = '#f5dfae';
    ctx.fillRect(0, 0, w, h);
    ctx.strokeStyle = '#314f6e';
    ctx.lineWidth = 4;
    ctx.strokeRect(16, 16, w - 32, h - 32);
    ctx.fillStyle = '#407679';
    ctx.fillRect(30, 30, 332, 64);
    ctx.fillStyle = '#336278';
    for (let i = 0; i < 4; i++) ctx.fillRect(36, 114 + i * 18, 242 - i * 26, 5);
    ctx.strokeStyle = '#c54c36';
    ctx.lineWidth = 10;
    ctx.beginPath();
    ctx.arc(376, 115, 68, 0, Math.PI * 2);
    ctx.stroke();
    for (let i = 0; i < 3; i++) {
      ctx.beginPath();
      for (let x = 320; x < 432; x++) ctx.lineTo(x, 101 + i * 16 + Math.sin(x * .1) * 8);
      ctx.stroke();
    }
  });
  const card = mesh(new THREE.PlaneGeometry(.267, .119), new THREE.MeshLambertMaterial({map: ticket}), .327, 1.825, -1.245);
  card.rotation.set(-Math.PI / 2, 0, -.18);
  const cardShade = mesh(card.geometry, light(0x885432), .334, 1.824, -1.238);
  cardShade.rotation.copy(card.rotation);

  const bottle = new THREE.Group();
  bottle.position.set(-.556, 1.825, -1.216);
  cabin.add(bottle);
  const glass = new THREE.MeshPhongMaterial({
    color: 0x44d3dc, transparent: true, opacity: .72, specular: 0xffffff, shininess: 50
  });
  const profile = [[.038, 0], [.045, .008], [.045, .139], [.042, .166],
    [.028, .179], [.024, .204], [.03, .229], [.025, .25], [.019, .256], [.019, .276]];
  mesh(new THREE.LatheGeometry(profile.map(([r, h]) => new THREE.Vector2(r, h)), 32), glass, 0, 0, 0, bottle);
  const sodaBlue = paint(0x09899e);
  const label = canvasTexture(512, 160, (ctx, w, h) => {
    ctx.fillStyle = '#fcf2c9';
    ctx.fillRect(0, 0, w, h);
    for (let i = 0; i < 2; i++) {
      ctx.fillStyle = i === 0 ? '#ee804a' : '#ed6c45';
      ctx.beginPath();
      ctx.arc(i * w / 2 + 128, 66, 42, 0, Math.PI * 2);
      ctx.fill();
    }
    for (let i = 0; i < 3; i++) {
      ctx.fillStyle = ['#67cec4', '#387f92', '#225476'][i];
      ctx.beginPath();
      for (let x = 0; x <= w; x++) ctx.lineTo(x, 89 + i * 21 + 15 * Math.sin(x * Math.PI / 64 + i));
      ctx.lineTo(w, h);
      ctx.lineTo(0, h);
      ctx.fill();
    }
  });
  const paper = mesh(new THREE.CylinderGeometry(.0455, .0455, .086, 36),
    new THREE.MeshLambertMaterial({map: label}), 0, .091, 0, bottle);
  paper.rotation.y = -1.12;
  const cap = canvasTexture(512, 128, (ctx, w, h) => {
    ctx.fillStyle = '#017993';
    ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = '#219fa2';
    for (let x = 0; x < w; x += 16) ctx.fillRect(x, 8, 6, h - 16);
  });
  mesh(new THREE.CylinderGeometry(.028, .027, .034, 24),
    new THREE.MeshLambertMaterial({map: cap}), 0, .279, 0, bottle);
  mesh(new THREE.CylinderGeometry(.029, .029, .007, 24), chrome, 0, .264, 0, bottle);
  mesh(new THREE.CylinderGeometry(.043, .044, .013, 24), sodaBlue, 0, .009, 0, bottle);
  mesh(new THREE.SphereGeometry(.019, 14, 10), light(0xaaf6e9), 0, .222, 0, bottle);
  const shine = light(0xebfff7);
  block(shine, .037, .148, .024, .004, .024, .002, .001, bottle);
  block(shine, .023, .200, .014, .003, .033, .002, .001, bottle);
  const shade = mesh(new THREE.CircleGeometry(.07, 36), light(0x89502d), -.517, 1.824, -1.201);
  shade.scale.set(1.38, .62, 1);
  shade.rotation.set(-Math.PI / 2, 0, -.3);

  block(metal, 0, 3.081, -1.265, 7.88, .029, .033, .012);
  for (const x of [-1.06, -.53, 0, .53, 1.06]) {
    block(metal, x, 3.077, -1.369, .023, .018, .244);
  }
  const strap = new THREE.Group();
  strap.position.set(.878, 3.088, -1.248);
  cabin.add(strap);
  block(shadow, 0, -.120, 0, .041, .253, .013, .006, strap);
  block(wood, 0, -.125, .006, .035, .223, .007, 0, strap);
  block(metal, 0, -.235, 0, .047, .03, .023, .005, strap);
  mesh(new THREE.TorusGeometry(.078, .012, 10, 32), ivory, 0, -.319, 0, strap);
  function update(t) {
    // Pull the small props into the sides of the frame in portrait orientation.
    const aspect = window.innerWidth / window.innerHeight;
    const framing = Math.min(1, aspect / 1.72);
    strap.position.x = .878 * framing;
    bottle.position.x = -.556 * framing;
    shade.position.x = bottle.position.x + .039;
    card.position.x = .327 * framing;
    cardShade.position.x = card.position.x + .007;
    strap.rotation.z = .035 * Math.sin(t * 2.8) + .012 * Math.sin(t * 4.9);
    strap.rotation.y = Math.sin(t * 1.1) * .073;
  }
  update(0);
  return {group, eye, target, update};
}
