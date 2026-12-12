import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { wrap } from './horizon.js';

function sailingDinghy() {
  const pieces = [];
  function add(geometry, color) {
    const mesh = geometry.index ? geometry.toNonIndexed() : geometry;
    mesh.deleteAttribute('uv');
    mesh.computeVertexNormals();
    mesh.setAttribute('color',new THREE.Float32BufferAttribute(
      Array(mesh.attributes.position.count).fill(new THREE.Color(color).toArray()).flat(),3
    ));
    pieces.push(mesh);
  }
  const hull = new THREE.CylinderGeometry(1, .63, .83, 12).scale(3.8,1,1.16);
  add(hull.translate(0,.24,0),0xf9eee2);
  add(new THREE.CylinderGeometry(1, .98, .14, 12).scale(3.7,1,1.13).translate(0,.51,0),0x164861);
  add(new THREE.CylinderGeometry(.038,.07,9,5).translate(.45,4.8,0),0x82583f);
  const sail = (tip, foot, width,color) => {
    const points = [];
    const point = (s, t) => [
      .45 + s * width * (1-t), foot + (tip - foot) * t + s * .48 * (1-t),
      .7 * Math.sin(s * Math.PI) * (1-t),
    ];
    for (let i = 0; i < 8; i++) {
      points.push(...point(i/8,0), ...point((i+1)/8,0), ...point(0,1));
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position',new THREE.Float32BufferAttribute(points,3));
    add(geo,color);
  };
  sail(9,1.45,-3.8,0xfffdf3);
  sail(7.2,.92,2.6,0xffe7cc);
  add(new THREE.CircleGeometry(1,18).rotateX(-Math.PI/2).scale(4.7,1,1.52).translate(-.38,.045,0),0xa4efed);
  return new THREE.Mesh(mergeGeometries(pieces),new THREE.MeshLambertMaterial({
    vertexColors:true, side:THREE.DoubleSide,
  }));
}

// Curved wing silhouettes have a light underside, with graphite grey tips.
function gullGeometry() {
  const points = [], colors = [], offsets = [];
  function point(x,y,z,shade) {
    points.push(x,y,z);
    colors.push(...new THREE.Color(shade).toArray());
    offsets.push(Math.abs(z));
  }
  for (const side of [-1,1]) {
    const rings = [
      [-.22,.17,.016,.00], [-.07,.19,.20,.42], [-.09,.14,.26,.59],
      [-.24,-.06,.24,.88],[-.53,-.53,.12,1.23],
    ];
    function vertex(i,edge) {
      const r = rings[i];
      point(r[edge],r[2],side*r[3], i===4 ? 0x254762 : 0xfffdf0);
    }
    for (let i=0; i<4; i++) {
      vertex(i,0); vertex(i+1,0); vertex(i,1);
      vertex(i,1); vertex(i+1,1); vertex(i+1,0);
    }
    point(.44,.02,0,0xffdb9b); point(-.49,0,side*.14,0xf6f7f4); point(-.15,-.1,0,0x88a5bc);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position',new THREE.Float32BufferAttribute(points,3));
  geo.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));
  geo.setAttribute('outward',new THREE.Float32BufferAttribute(offsets,1));
  return geo;
}

export function createWildlife() {
  const group = new THREE.Group();
  const dinghy = sailingDinghy();
  const vessels = [[-59,-72,.86],[47,-56,.64],[-186,-98,1.2],[145,-105,1]].map(([x,z,scale]) => {
    const boat = dinghy.clone();
    boat.position.z = z;
    boat.rotation.y = x * .013;
    boat.scale.setScalar(scale);
    group.add(boat);
    return { boat, x };
  });
  const shape = gullGeometry();
  const flock = [[-32,16,-5,1.04],[-20,17,-7,.73],[-28,15,-9,.59],
    [-6,14,-6,.85],[11,14,-25,.92],[16,16,-26,.78],[-50,13,-3,.77]];
  const birds = flock.map(([x,y,z,scale], i) => {
    const material = new THREE.MeshBasicMaterial({side:THREE.DoubleSide, vertexColors:true});
    const wing = {value:0};
    material.onBeforeCompile = shader => {
      shader.uniforms.wing = wing;
      shader.vertexShader = 'attribute float outward; uniform float wing;\n' +
        shader.vertexShader.replace('#include <begin_vertex>',
          'vec3 transformed = position; transformed.y += wing * outward * outward;');
    };
    const bird = new THREE.Mesh(shape, material);
    bird.scale.setScalar(scale);
    group.add(bird);
    return {bird,x,y,z,wing,phase:i*23.4};
  });
  return { group, update(t,trainX) {
    for (const {boat,x} of vessels) {
      boat.position.x = wrap(x + t * .95,trainX,480);
      boat.rotation.z = Math.sin(t * 1.3 + x) * .04;
      boat.position.y = .045 + .05 * Math.sin(t * 2 + x);
    }
    for (const {bird,x,y,z,wing,phase} of birds) {
      const turn = t * .19 + phase;
      bird.position.set(trainX + x + 13 * Math.sin(turn), y + 1.4 * Math.cos(turn*1.4),z + 4 * Math.cos(turn));
      bird.rotation.set(.24 * Math.cos(turn), .17 * Math.sin(turn), .035 * Math.sin(turn*2));
      wing.value = .21 * Math.sin(t * 5.4 + phase) * Math.max(.12,Math.cos(turn*2)) - .08;
    }
  }};
}
