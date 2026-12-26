import * as THREE from 'three';
import { cloneAsset } from './assets.js';
import { createSakuraCanopyInstanced } from '../shaders.js';

function mulberry32(seed) {
  let a = seed >>> 0;
  return () => {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/**
 * Zone 1: Crisp Snow-Streaked Mount Fuji, 360-degree Rugged Alpine Mountain Range,
 * Lush Emerald Foothills dotted with Volumetric Sakura Groves,
 * Futuristic Airship Blimps & Sleek Delta Sky Flyers!
 * (Volumetric Cumulus Clouds now rendered photorealistically in the Sky Dome shader!)
 */
export function buildBackdrop(scene, assets, sharedTex) {
  const group = new THREE.Group();
  group.name = 'Zone_Backdrop_Fuji_Sky';
  scene.add(group);

  // 1. High-Resolution Sculpted Snow-Streaked Mount Fuji at (-34, -2, -335), peak ~235m
  const fujiGeo = new THREE.PlaneGeometry(410, 410, 128, 128);
  fujiGeo.rotateX(-Math.PI * 0.5);
  const fPos = fujiGeo.attributes.position;
  const fColors = new Float32Array(fPos.count * 3);
  const cSnow = new THREE.Color('#fbfdff');
  const cSnowShade = new THREE.Color('#cfe2f7');
  const cRock = new THREE.Color('#233a5c');
  const cRockDark = new THREE.Color('#182a47');
  const cFoot = new THREE.Color('#2e7229');
  const cTemp = new THREE.Color();

  for (let i = 0; i < fPos.count; i++) {
    const x = fPos.getX(i);
    const z = fPos.getZ(i);
    const r = Math.hypot(x, z);
    const ang = Math.atan2(z, x);

    const normR = Math.min(1.0, r / 202.0);
    let h = 238.0 * Math.pow(1.0 - normR, 1.82);

    // Sharp multi-frequency radial volcanic gullies & rocky ridges (matching 00:24 & 00:28!)
    const g1 = Math.sin(ang * 14.0 + r * 0.022);
    const g2 = Math.cos(ang * 25.0 - r * 0.030);
    const g3 = Math.sin(ang * 43.0 + r * 0.045);
    const gully = g1 * 0.48 + g2 * 0.34 + g3 * 0.18;
    const sharpRidge = Math.abs(g1 * 0.6 + g2 * 0.4) * 14.0;
    h = Math.max(-4.0, h + (gully * 10.5 + sharpRidge * 0.45) * Math.sin(normR * Math.PI));

    // Summit crater depression
    if (r < 20.0) {
      h -= (20.0 - r) * 0.55;
    }
    fPos.setY(i, h);

    // Bold crisp sunlit snowpacks & jagged dark-cobalt rocky gullies on Mount Fuji (matching 00:02, 00:24, 00:28!)
    const snowTongue = 40.0 + (gully * 42.0) + Math.sin(ang * 9.0) * 18.0 - (g3 * 16.0);
    if (h > snowTongue) {
      const b = THREE.MathUtils.clamp((h - snowTongue) / 9.0, 0, 1);
      const snowCol = g2 > -0.1 ? cSnow : cSnowShade;
      cTemp.copy(cRockDark).lerp(snowCol, b);
    } else if (h > 16.0) {
      const b = THREE.MathUtils.clamp((h - 16.0) / 30.0, 0, 1);
      const rockCol = g3 > 0 ? cRock : cRockDark;
      cTemp.copy(cFoot).lerp(rockCol, b);
    } else {
      cTemp.copy(cFoot).lerp(new THREE.Color('#478f38'), (g1 * 0.5 + 0.5) * 0.45);
    }
    fColors[i * 3] = cTemp.r;
    fColors[i * 3 + 1] = cTemp.g;
    fColors[i * 3 + 2] = cTemp.b;
  }
  fujiGeo.setAttribute('color', new THREE.BufferAttribute(fColors, 3));
  fujiGeo.computeVertexNormals();

  const fujiMat = new THREE.MeshStandardMaterial({
    vertexColors: true,
    roughness: 0.86,
    metalness: 0.02,
  });
  const fujiMesh = new THREE.Mesh(fujiGeo, fujiMat);
  fujiMesh.position.set(-28, -2, -320);
  fujiMesh.receiveShadow = true;
  group.add(fujiMesh);

  // 2. 360-degree Sweeping Rugged Alpine Mountain Ring & Seamless Emerald Valley Floor
  const ringSegs = 128;
  const ringRadSteps = 18;
  const rInner = 166;
  const rOuter = 560;
  const mPositions = [];
  const mColors = [];
  const mIndices = [];

  for (let j = 0; j <= ringRadSteps; j++) {
    const t = j / ringRadSteps;
    const rad = THREE.MathUtils.lerp(rInner, rOuter, t);
    for (let i = 0; i <= ringSegs; i++) {
      const a = (i / ringSegs) * Math.PI * 2;
      const wx = Math.cos(a) * rad;
      const wz = Math.sin(a) * rad;

      const northBoost = 0.65 + 0.65 * Math.max(0, -Math.sin(a));
      const peakProfile = Math.pow(Math.max(0, (t - 0.14) / 0.86), 1.32) * (1.0 - t * 0.22);
      const n1 = Math.abs(Math.sin(a * 9.0 + t * 4.5));
      const n2 = Math.cos(a * 19.0 - t * 9.5) * 0.5 + 0.5;
      const n3 = Math.sin(a * 37.0 + t * 16.0) * 0.5 + 0.5;
      let h = 1.4 + (n1 * 76 + n2 * 44 + n3 * 24) * peakProfile * northBoost;

      // Leave lush emerald valley basin cleanly in front of Mount Fuji
      const dFuji = Math.hypot(wx + 34, wz + 335);
      if (dFuji < 160) h = THREE.MathUtils.lerp(2.2, h, THREE.MathUtils.smoothstep(dFuji, 72, 160));

      mPositions.push(wx, h, wz);

      const snowThresh = 54.0 + (n2 - 0.5) * 26.0 + (n3 - 0.5) * 14.0;
      if (h > snowThresh) {
        const b = THREE.MathUtils.clamp((h - snowThresh) / 14.0, 0, 1);
        cTemp.copy(cRock).lerp(cSnow, b);
      } else if (h > 26.0) {
        const b = THREE.MathUtils.clamp((h - 26.0) / 30.0, 0, 1);
        cTemp.set('#377a30').lerp(cRock, b);
      } else {
        cTemp.set('#2e7229').lerp(new THREE.Color('#569e42'), n3 * 0.6);
      }
      mColors.push(cTemp.r, cTemp.g, cTemp.b);
    }
  }

  for (let j = 0; j < ringRadSteps; j++) {
    for (let i = 0; i < ringSegs; i++) {
      const a = j * (ringSegs + 1) + i;
      const b = a + 1;
      const c = a + (ringSegs + 1);
      const d = c + 1;
      // Upward-facing winding!
      mIndices.push(a, b, c, b, d, c);
    }
  }
  const mountainGeo = new THREE.BufferGeometry();
  mountainGeo.setAttribute('position', new THREE.Float32BufferAttribute(mPositions, 3));
  mountainGeo.setAttribute('color', new THREE.Float32BufferAttribute(mColors, 3));
  mountainGeo.setIndex(mIndices);
  mountainGeo.computeVertexNormals();
  group.add(new THREE.Mesh(mountainGeo, fujiMat));

  // 3. Lush Volumetric Pink Cherry Blossom Groves dotting the Emerald Foothills (00:24, 00:28!)
  const rng = mulberry32(555);
  const dummy = new THREE.Object3D();
  const gPalette = [new THREE.Color('#ffe4ef'), new THREE.Color('#ffc2da'), new THREE.Color('#fff2f7')];
  const groveTransforms = [];
  const groveColors = [];
  for (let i = 0; i < 240; i++) {
    const ang = -Math.PI * 0.95 + rng() * Math.PI * 1.9;
    const rad = 196 + rng() * 105;
    const x = Math.cos(ang) * rad;
    const z = Math.sin(ang) * rad;
    const y = 3.2 + Math.max(0, rad - 200) * 0.14 + rng() * 3.5;
    dummy.position.set(x, y, z);
    dummy.scale.setScalar(2.4 + rng() * 3.2);
    dummy.rotation.set(rng() * 0.25, rng() * Math.PI * 2, rng() * 0.25);
    dummy.updateMatrix();
    groveTransforms.push(dummy.matrix.clone());
    groveColors.push(gPalette[Math.floor(rng() * gPalette.length)]);
  }
  if (sharedTex?.sakuraSprig) {
    const groves = createSakuraCanopyInstanced(sharedTex.sakuraSprig, groveTransforms, groveColors);
    group.add(groves.mesh);
  }

  // 4. Futuristic Pearl-Gold Airship Blimps & Sleek Delta Sky Flyers (00:24, 00:28!)
  const airships = [];
  const blimpTemplate = assets.futuristic?.getObjectByName('AirshipBlimp');
  if (blimpTemplate) {
    const blimpConfigs = [
      { radius: 185, height: 132, speed: 0.036, phase: 5.55, scale: 1.12 },
      { radius: 220, height: 146, speed: -0.026, phase: 2.35, scale: 0.95 },
    ];
    for (const cfg of blimpConfigs) {
      const b = cloneAsset(blimpTemplate, { castShadow: false, receiveShadow: false });
      b.scale.setScalar(cfg.scale);
      group.add(b);
      airships.push({ mesh: b, ...cfg });
    }
  }

  const flyers = [];
  const flyerGeo = new THREE.ConeGeometry(1.8, 7.5, 4);
  flyerGeo.rotateX(Math.PI * 0.5);
  flyerGeo.scale(2.4, 0.28, 1.0);
  const flyerMat = new THREE.MeshStandardMaterial({
    color: 0xf4f7fc,
    metalness: 0.45,
    roughness: 0.25,
    emissive: 0x38d9f5,
    emissiveIntensity: 0.25,
  });
  for (let i = 0; i < 4; i++) {
    const f = new THREE.Mesh(flyerGeo, flyerMat);
    group.add(f);
    flyers.push({
      mesh: f,
      radius: 95 + i * 28,
      height: 114 + i * 11,
      speed: i % 2 === 0 ? 0.14 : -0.11,
      phase: i * 1.65,
    });
  }

  function update(time) {
    for (const a of airships) {
      const ang = a.phase + time * a.speed;
      const x = Math.cos(ang) * a.radius;
      const z = Math.sin(ang) * a.radius - 25;
      const nx = Math.cos(ang + Math.sign(a.speed) * 0.05) * a.radius;
      const nz = Math.sin(ang + Math.sign(a.speed) * 0.05) * a.radius - 25;
      a.mesh.position.set(x, a.height + Math.sin(time * 0.6 + a.phase) * 1.4, z);
      a.mesh.lookAt(nx, a.mesh.position.y, nz);
    }
    for (const fl of flyers) {
      const ang = fl.phase + time * fl.speed;
      const x = Math.cos(ang) * fl.radius;
      const z = Math.sin(ang) * fl.radius - 45;
      const nx = Math.cos(ang + Math.sign(fl.speed) * 0.06) * fl.radius;
      const nz = Math.sin(ang + Math.sign(fl.speed) * 0.06) * fl.radius - 45;
      fl.mesh.position.set(x, fl.height + Math.sin(time * 1.1 + fl.phase) * 2.2, z);
      fl.mesh.lookAt(nx, fl.mesh.position.y, nz);
      fl.mesh.rotateZ(fl.speed > 0 ? -0.22 : 0.22);
    }
  }

  return { group, update };
}
