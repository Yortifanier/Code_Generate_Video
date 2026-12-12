import * as THREE from 'three';
import skyURL from '../assets/sky.webp';

// Cross-fade the margins of the sky arcs to make a continuous panorama. Above the clouds
// the sky fades to a clear zenith, avoiding a seam directly overhead.
export async function createSky() {
  const texture = await new THREE.TextureLoader().loadAsync(skyURL);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.wrapS = THREE.ClampToEdgeWrapping;
  // The angle wraps before it is sampled. Automatic mip selection otherwise
  // treats the wrap as a huge derivative and leaves a bright line in the sky.
  texture.generateMipmaps = false;
  texture.minFilter = THREE.LinearFilter;
  const uniforms = { sky: { value: texture }, time: { value: 0 } };
  const material = new THREE.ShaderMaterial({
    uniforms,
    side: THREE.BackSide,
    depthWrite: false,
    vertexShader: `
      varying vec3 direction;
      void main() {
        direction = position;
        vec3 viewDir = mat3(viewMatrix) * position;
        gl_Position = (projectionMatrix * vec4(viewDir, 1.)).xyww;
      }`,
    fragmentShader: `
      uniform sampler2D sky;
      uniform float time;
      varying vec3 direction;
      void main() {
        vec3 ray = normalize(direction);
        float angle = atan(ray.x, -ray.z);
        float u = fract((angle + .89) * .79577472 + .446 - .00023 * time);
        float elevation = asin(ray.y);
        float v = clamp(.03 + elevation * 2.89, 0., 1.);
        vec3 skyColor = texture2D(sky, vec2(u*.875+.125,v)).rgb;
        if (u > .857) {
          vec3 adjacent = texture2D(sky, vec2((u-1.)*.875+.125,v)).rgb;
          skyColor = mix(skyColor, adjacent, smoothstep(.857,1.,u));
        }
        skyColor = mix(skyColor, vec3(.009,.07,.407),smoothstep(.23,.355,elevation));
        skyColor = mix(vec3(.67,.89,1.),skyColor,smoothstep(-.02,.075,elevation));
        gl_FragColor = vec4(skyColor, 1.);
        #include <colorspace_fragment>
      }`,
  });
  const group = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 24), material);
  group.frustumCulled = false;
  group.renderOrder = -100;
  return { group, update(time) { uniforms.time.value = time; } };
}

function islandTexture(seed, near) {
  let state = seed;
  function random() {
    state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
    return state / 4294967296;
  }
  const canvas = document.createElement('canvas');
  canvas.width = 1536;
  canvas.height = 320;
  const ctx = canvas.getContext('2d', { willReadFrequently: true });
  const layers = near
    ? [['#669bb8','#7bb8c5'],['#398aa0','#60b4af'],['#19758b','#68ae88']]
    : [['#80aacb','#96c4d8'],['#659dbd','#81b8c8'],['#448eaf','#6fb2bc']];
  for (const [layer, palette] of layers.entries()) {
    const freq = .95 + random() * 1.25;
    const p = random() * 8;
    const ridge = Array.from({ length: canvas.width }, (_, i) => {
      const x = i / canvas.width;
      const h = 148 + 56 * Math.sin(x * 8 * freq + p)
        + 23 * Math.sin(37 * x - p) + 9 * Math.cos(59 * x + p * 2.6)
        + 4 * Math.sin(122 * x) + 3 * Math.sin(208 * x + p) + random() * 6;
      return 319 - h * Math.pow(Math.sin(Math.PI * x), .66) * (1 - layer * .27);
    });
    ctx.fillStyle = palette[0];
    ctx.beginPath();
    ctx.moveTo(0, 320);
    ridge.forEach((height,x) => ctx.lineTo(x,height));
    ctx.lineTo(1536,320);
    ctx.fill();
    ctx.save();
    ctx.clip();
    for (let i = 0; i < 190; i++) {
      const x = Math.floor(random() * 1536);
      const w = random() * 45 + 3;
      ctx.fillStyle = palette[1];
      ctx.globalAlpha = .13 + .36 * random();
      ctx.beginPath();
      ctx.moveTo(x, ridge[x] - 4);
      ctx.lineTo(x + w * 2, ridge[x] - w * .13);
      ctx.lineTo(x + w * 1.2, ridge[x] + w * .91);
      ctx.lineTo(x + 4.3 * w, ridge[x] + w * 2);
      ctx.fill();
    }
    ctx.restore();
    for (let i = 0; i < 1450; i++) {
      const x = Math.floor(random() * 1536);
      const y = ridge[x] + random() * 15;
      const r = 1 + random() * 3;
      ctx.fillStyle = random() > .28 ? palette[0] : palette[1];
      ctx.beginPath();
      ctx.arc(x,y,r,0,Math.PI*2);
      ctx.fill();
    }
    if (layer === 2 && near) {
      // Specks of sunlit roofs and the seawall at the foot of each ridge.
      for (let i = 0; i < 210; i++) {
        const x = Math.floor(random() * 1200) + 160;
        const y = 317 - random() * random() * 27;
        if (y < ridge[x] + 6 || Math.sin(x * .021 + seed) < .1) continue;
        const width = 3 + random() * 9;
        ctx.fillStyle = random() > .3 ? '#ffedce' : '#d7e4eb';
        ctx.fillRect(x,y,width,4);
        ctx.fillStyle = random() > .4 ? '#ae654c' : '#3c6b86';
        ctx.fillRect(x-1,y-2,width+2,2);
      }
      ctx.fillStyle = '#f2ebd0';
      ctx.fillRect(90,318,1356,1);
    }
  }
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  return texture;
}

export function wrap(x, center, span) {
  return x + span * Math.round((center - x) / span);
}

export function createIslands() {
  const group = new THREE.Group();
  const pieces = [];
  function ridge(seed, near, offset, width, height, depth, span) {
    const geo = new THREE.PlaneGeometry(width, height);
    const mat = new THREE.MeshBasicMaterial({
      map: islandTexture(seed,near), alphaTest: .58, side: THREE.DoubleSide, fog: false,
    });
    for (let index = -1; index <= 1; index++) {
      const mesh = new THREE.Mesh(geo,mat);
      mesh.position.set(0, height / 2 - .2, -depth);
      group.add(mesh);
      pieces.push({ mesh, offset, index, span });
    }
  }
  ridge(40, false, -510, 540, 61, 330, 1030);
  ridge(17, false, 0, 500, 31, 350, 1030);
  ridge(64, true, -315, 225, 30, 152, 720);
  ridge(20, true, 114, 159, 28, 172, 720);
  return { group, update(trainX) {
    for (const { mesh, offset, index, span } of pieces) {
      mesh.position.x = wrap(offset,trainX,span) + span * index;
    }
  } };
}
