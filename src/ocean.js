import * as THREE from 'three';
import { ISLAND_SPACING } from './village.js';

// Tileable cloud, wave and caustic fields. Building the tile once keeps the
// animation to a handful of filtered texture reads, even on integrated GPUs.
function makeSeaTexture() {
  const size = 256;
  const pixels = new Uint8Array(size * size * 4);
  let state = 669;
  const random = () => {
    state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
    return state / 4294967296;
  };
  const field = Float32Array.from({ length: size * size }, random);
  const blend = (a, b, t) => a + (b - a) * (t * t * (3 - 2 * t));
  function noise(u, v, n) {
    const x = Math.floor(u * n);
    const y = Math.floor(v * n);
    const dx = u * n - x;
    const dy = v * n - y;
    const a = y * n;
    const b = ((y + 1) % n) * n;
    const right = (x + 1) % n;
    return blend(
      blend(field[a + x], field[a + right], dx),
      blend(field[b + x], field[b + right], dx), dy
    );
  }
  function caustics(u, v) {
    let first = Infinity;
    let second = Infinity;
    const cellX = Math.floor(u);
    const cellY = Math.floor(v);
    for (let y = cellY - 1; y <= cellY + 1; y++) {
      for (let x = cellX - 1; x <= cellX + 1; x++) {
        const offset = ((x + 12) % 12 + (y + 12) % 12 * 12) * 2;
        const dx = x + field[offset] - u;
        const dy = y + field[offset + 1] - v;
        const d = dx * dx + dy * dy;
        if (d < first) {
          second = first;
          first = d;
        } else {
          second = Math.min(second, d);
        }
      }
    }
    const edgeDistance = Math.sqrt(second) - Math.sqrt(first);
    return Math.max(0, 1 - edgeDistance * 9);
  }
  for (let i = 0; i < size * size; i++) {
    const u = (i % size) / size;
    const v = Math.floor(i / size) / size;
    const cloud = noise(u, v, 8) * 0.53 + noise(u, v, 16) * 0.27
      + noise(u, v, 32) * 0.13 + noise(u, v, 64) * 0.07;
    pixels[i * 4] = 255 * cloud;
    pixels[i * 4 + 1] = 255 * noise(u, v, 16);
    pixels[i * 4 + 2] = 255 * caustics(
      u * 12 + 0.43 * noise(u, v, 8),
      v * 12 + 0.43 * noise(v, u, 8)
    );
    pixels[i * 4 + 3] = 255;
  }
  const texture = new THREE.DataTexture(pixels, size, size);
  texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
  texture.minFilter = THREE.LinearMipmapLinearFilter;
  texture.magFilter = THREE.LinearFilter;
  texture.generateMipmaps = true;
  texture.needsUpdate = true;
  return texture;
}

const vertex = /* glsl */ `
varying vec2 oceanXZ;

void main() {
  oceanXZ = cameraPosition.xz + position.xy * 4800.;
  gl_Position = projectionMatrix * viewMatrix * vec4(oceanXZ.x, 0., oceanXZ.y, 1.);
}
`;

const fragment = /* glsl */ `
uniform sampler2D tile;
uniform float time;
uniform float nose;
uniform vec2 headland;
uniform float islandSpacing;
varying vec2 oceanXZ;

float band(float x, float span, float feather) {
  return 1. - smoothstep(span - feather, span + feather, abs(x));
}

float pierX(float x) {
  return mod(x + 6., 12.) - 6.;
}

// A few glints flare into tiny four-pointed stars. Orient them in the
// viewer's frame and compensate for foreshortening along the water.
float sunstars(vec2 p, vec2 eye, float dist) {
  vec2 cell = floor(p * .3);
  vec2 seed = fract(sin(mat2(32.7,-57.4, 1.47,23.4) * cell) * 1281.4);
  vec2 delta = (fract(p * .3) - .2 - seed * .6) / .3;
  float blink = smoothstep(.73, .99, sin(time * 2.7 + seed.x * 50.));
  vec2 star = abs(mat2(eye.y,eye.x,-eye.x,eye.y) * delta);
  star.y *= clamp(cameraPosition.y / max(dist,.001), .19, 1.);
  vec2 shape = star / (.05 + .24 * blink * seed.y);
  float rays = max(1. - shape.x - shape.y * 9., 1. - shape.y - shape.x * 8.);
  return max(0., rays + .24 - dot(shape,shape) * .26) * blink;
}

void main() {
  vec2 p = oceanXZ;
  vec2 toEye = cameraPosition.xz - p;
  float dist = length(toEye);
  vec2 eye = toEye / max(dist, .001);
  float sun = max(0., dot(eye, vec2(.496, .868)));
  float glitter = pow(sun, 24.);
  float nearDetail = 1. - smoothstep(55., 160., dist);

  // A slight shear keeps the wind ripples from lining up with the bridge.
  vec2 wind = mat2(.91,.42,-.42,.91) * p;
  vec2 swell = texture2D(tile, wind * vec2(.008,.019) + vec2(.002,-.006) * time).rg;
  vec2 flow = (swell - .5) * vec2(.045, .032);
  vec2 waves = wind * vec2(.043,.17);
  vec2 ripple = texture2D(tile, waves + flow - time * vec2(.008,.048), -.75).rg;
  vec2 detail = texture2D(tile, waves * vec2(-1.7,1.43) + flow.yx + time * vec2(.025,.054), -.6).rg;
  float bump = .47 * ripple.y + .35 * detail.y + .18 * swell.y;
  vec2 warp = vec2(ripple.y + detail.x, detail.y + ripple.x) - 1.;

  // Shoals below the water, seen through moving refraction. The crest of
  // a caustic is sharpest in the shallows and disappears over deeper water.
  vec2 seabedUV = p * .0045 + .003 * warp;
  float reef = texture2D(tile, seabedUV).r * .65
             + texture2D(tile, seabedUV.yx * 3.65).r * .35;
  float lagoon = smoothstep(-54., 23., p.y + (reef - .5) * 95.);
  float depth = smoothstep(32., 165., dist);
  vec3 water = mix(vec3(.026,.46,.76), vec3(.048,.746,.76), lagoon);
  water += (reef - .5) * vec3(.20,.29,.19);
  water = mix(water, vec3(.072,.49,.77), depth);
  vec2 lightUV = p * .042 + flow * .65 + .012 * warp;
  float caustic = texture2D(tile, lightUV - .002 * time).b;
  water += vec3(.17,.15,.115) * caustic * lagoon * nearDetail * swell.x;

  // Paint broken bands of reflected sky and dark wave troughs.
  water += vec3(.033,.077,.095) * (swell.x + swell.y - 1.);
  water -= vec3(.022,.115,.102) * (1. - smoothstep(.23,.38,bump));
  water += vec3(.19,.11,.12) * smoothstep(.57,.72,bump);
  water += vec3(.38,.23,.19) * smoothstep(.75,.86,bump);
  water += .032 * (ripple.x + detail.x - 1.);

  // Project the viaduct shadow along the same light direction as the sun.
  vec2 shadowP = p + warp * .15;
  float bridge = band(shadowP.y - 4.25, 2.65, .38);
  float car = band(shadowP.x - nose + 26. - 4., 26., .5)
            * band(shadowP.y - 8.3, 2.8, .35);
  float piers = band(pierX(shadowP.x - .57 * shadowP.y), 1.1, .25)
              * band(shadowP.y - 1.5, 2.55, .4);
  float shade = max(max(bridge, car), piers);
  water *= mix(vec3(1.), vec3(.39,.73,.86), shade);

  // Mirrored rail deck and passing carriages. Find the height and X where
  // the reflected camera ray meets the plane z=0, then disturb with waves.
  float guideZ = toEye.y < 0. ? min(toEye.y,-.1) : max(toEye.y,.1);
  float h = p.y * cameraPosition.y / guideZ;
  float x = p.x - toEye.x * p.y / guideZ;
  h += warp.y * 1.72 + (swell.y - .5) * .54;
  x += warp.x * 1.04;
  float support = band(pierX(x), .97, .45) * band(h - 1.6, 1.9, .45);
  float deck = band(h - 3.6, .88, .46);
  float onTrain = band(x - nose + 26., 26., .44) * band(h - 6.85, 1.74, .52);
  float reflections = nearDetail * (.56 - .35 * bump);
  water = mix(water, vec3(.028,.235,.37), max(support, deck) * reflections);
  vec3 trainColor = mix(vec3(.03,.35,.41), vec3(.86,.87,.75), smoothstep(6.,6.6,h));
  trainColor *= 1. - band(h - 7.2, .65, .3) * .5;
  water = mix(water, trainColor, onTrain * reflections);

  float pierDist = length(vec2(pierX(p.x), p.y * .814)) + warp.y * .2;
  float ring = band(pierDist - 1.45, .23, .21)
             + .7 * band(pierDist - 2.13 - .16 * sin(time * 1.9), .07,.07);
  float foam = ring * smoothstep(.28,.66,ripple.x);
  water = mix(water, vec3(.89,1.,1.), foam * nearDetail);

  // A submerged shelf and two broken shoal lines under the lighthouse.
  vec2 islandDelta = p - headland;
  islandDelta.x = mod(islandDelta.x + .5*islandSpacing,islandSpacing) - .5*islandSpacing;
  float shore = length((islandDelta + warp*1.25)*vec2(1.,1.78)) - 22.;
  float shallows = 1. - smoothstep(0.,14.,shore);
  water = mix(water, vec3(.025,.706,.742) + .15*(bump-.45), .69*shallows);
  water *= 1. - .26*(1. - smoothstep(0.,4.,shore));
  float wash = band(shore-2.2, .68, .52) + .57 * band(shore-4.6-sin(time*1.8), .32,.3);
  water = mix(water, vec3(.85,.979,1.), wash*smoothstep(.30,.62,swell.g));

  float sparkle = smoothstep(.79 - .13 * glitter, .85 - .14 * glitter, bump);
  float crest = smoothstep(.75,.87,ripple.y) * smoothstep(.65,.87,detail.x);
  float farWave = texture2D(tile, wind * vec2(.018, .068) + flow * .2 - vec2(.01,.02) * time, -.5).g;
  float distantFoam = smoothstep(.84, .95, farWave) * smoothstep(.47,.66,swell.x);
  float stars = sunstars(p, eye, dist) * nearDetail;
  float flash = (sparkle + crest + distantFoam * .68 + stars * 1.55) * (1. - .87 * shade);
  water += glitter * vec3(.077,.038,.024);
  water = mix(water, vec3(1.,1.,.97), clamp(flash,0.,1.));

  // Air haze softens the far edge. Work in an artist's sRGB palette above.
  water = mix(water, vec3(.52,.79,.89), smoothstep(180.,1300.,dist));
  gl_FragColor = sRGBTransferEOTF(vec4(clamp(water,0.,1.),1.));
  #include <colorspace_fragment>
}
`;

export function createOcean() {
  const uniforms = {
    time: { value: 0 },
    nose: { value: 0 },
    headland: { value: new THREE.Vector2() },
    islandSpacing: { value: ISLAND_SPACING },
    tile: { value: makeSeaTexture() },
  };
  const material = new THREE.ShaderMaterial({
    uniforms,
    vertexShader: vertex,
    fragmentShader: fragment,
    side: THREE.DoubleSide,
    toneMapped: false,
  });
  const group = new THREE.Mesh(new THREE.PlaneGeometry(), material);
  group.name = 'Inland sea';
  group.frustumCulled = false;
  group.renderOrder = 5;
  return {
    group,
    update(timeSeconds, trainX, village) {
      uniforms.time.value = timeSeconds;
      uniforms.nose.value = trainX;
      uniforms.headland.value.set(village.x,village.z);
    },
  };
}
