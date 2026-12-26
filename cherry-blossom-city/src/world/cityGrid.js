import * as THREE from 'three';
import { cloneAsset, buildInstancedTemplate } from './assets.js';
import {
  createStoneWallTextures,
  createPlazaPavingTextures,
  createKanjiSignTexture,
  createPetalRaftTexture,
  createLanternTexture,
} from '../textures.js';
import { createReflectiveCanalWater, createSakuraCanopyInstanced } from '../shaders.js';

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

export function isWaterArea(x, z) {
  if (Math.abs(x) < 42.5 && Math.abs(z) < 42.5) return true;
  if (Math.abs(x) < 9.0 && z > 36 && z < 198) return true;
  if (x > -69 && x < -27 && z > 83 && z < 127) return true;
  const westCenterX = -46 - (z + 20) * 0.22;
  if (z < 92 && z > -185 && Math.abs(x - westCenterX) < 10.5) return true;
  if (z > 25 && z < 165 && Math.abs(x - 74) < 8.0) return true;
  if (Math.abs(x + 12) < 9.0 && z < -38 && z > -195) return true;
  return false;
}

/**
 * Zones 2 & 3: Real-Time Planar Mirror Reflective Canals, Dense 520+ Kawara-Tiled Machiya City,
 * Grand Pagodas, Vermilion Torii Corridor, Arched Drum Bridges, Canal Market Stalls & Kanji Banners,
 * Glowing Lantern Garlands, Petal Rafts, Bobbing Boats, Foreground Leaping Koi + Glistening Splashes,
 * Elevated Monorail Viaduct + Gliding Train & Neo-Futuristic Cyan Glass Spires!
 */
export function buildCityGrid(scene, assets, sharedTex) {
  const group = new THREE.Group();
  group.name = 'Zones_City_Canal_Skyline';
  scene.add(group);

  const rng = mulberry32(2026);
  const emissiveMaterials = [];
  const dummy = new THREE.Object3D();

  // 1. REAL-TIME PLANAR MIRROR REFLECTIVE WATER ENGINE (y = 0.0)!
  const water = createReflectiveCanalWater(440, 512);
  group.add(water.mesh);

  // 2. Raised Stone-Paved City Blocks (rich weathered warm slate-sandstone so rooftops & blossoms pop!)
  const plazaTex = createPlazaPavingTextures();
  const wallTex = createStoneWallTextures();
  const landMat = new THREE.MeshStandardMaterial({
    map: plazaTex.map,
    bumpMap: plazaTex.bumpMap,
    bumpScale: 0.12,
    color: new THREE.Color('#8a8378'),
    roughness: 0.88,
    metalness: 0.02,
  });
  const wallMat = new THREE.MeshStandardMaterial({
    map: wallTex.map,
    bumpMap: wallTex.bumpMap,
    bumpScale: 0.18,
    color: new THREE.Color('#9ea29a'),
    roughness: 0.90,
  });

  const landRects = [
    { x: 37.5, z: 118, w: 57, d: 152 },
    { x: 144,  z: 20,  w: 122, d: 390 },
    { x: 64,   z: -80, w: 46, d: 240 },
    { x: -18.5, z: 116, w: 20.5, d: 148 },
    { x: -115, z: 162, w: 174, d: 72 },
    { x: -138, z: 20,  w: 136, d: 360 },
    { x: -34,  z: 62,  w: 22, d: 40 },
    { x: -102, z: -122, w: 160, d: 158 },
    { x: 74,   z: -122, w: 154, d: 158 },
  ];
  for (const r of landRects) {
    const mesh = new THREE.Mesh(
      new THREE.BoxGeometry(r.w, 2.4, r.d),
      [wallMat, wallMat, landMat, wallMat, wallMat, wallMat]
    );
    mesh.position.set(r.x, 0.6, r.z);
    mesh.receiveShadow = true;
    group.add(mesh);
  }

  // Vermilion canal-edge timber railings along Main South Canal banks (x = ±8.8)
  const redRailMat = new THREE.MeshStandardMaterial({ color: 0xd61e12, roughness: 0.34, metalness: 0.05 });
  const railGeo = new THREE.BoxGeometry(0.16, 0.14, 144);
  for (const sx of [-8.8, 8.8]) {
    const topR = new THREE.Mesh(railGeo, redRailMat);
    topR.position.set(sx, 2.65, 118);
    topR.castShadow = true;
    group.add(topR);
    const midR = new THREE.Mesh(railGeo, redRailMat);
    midR.position.set(sx, 2.22, 118);
    group.add(midR);
  }
  const postInst = new THREE.InstancedMesh(new THREE.BoxGeometry(0.18, 1.05, 0.18), redRailMat, 120);
  let pCount = 0;
  for (const sx of [-8.8, 8.8]) {
    for (let z = 48; z <= 186; z += 3.2) {
      if (pCount >= 120) break;
      dummy.position.set(sx, 2.28, z);
      dummy.rotation.set(0, 0, 0);
      dummy.scale.setScalar(1);
      dummy.updateMatrix();
      postInst.setMatrixAt(pCount++, dummy.matrix);
    }
  }
  postInst.count = pCount;
  postInst.instanceMatrix.needsUpdate = true;
  group.add(postInst);

  // 3. Vermilion Torii Corridor spanning the Main Canal (7 gates, GPU-instanced + Gold Kanji Plaques!)
  const toriiZs = [132, 122, 112, 102, 92, 82, 72];
  const plaqueTexts = ['花の都', '春風', '桜花', '花の都', '春風', '桜花', '花の都'];
  if (assets.torii) {
    const toriiMats = [];
    toriiZs.forEach((tz, idx) => {
      dummy.position.set(0, 1.5, tz);
      dummy.rotation.set(0, Math.PI, 0);
      dummy.scale.setScalar(1);
      dummy.updateMatrix();
      toriiMats.push(dummy.matrix.clone());

      const pTex = createKanjiSignTexture(plaqueTexts[idx], {
        bg: '#0c0f16',
        fg: '#f2cb58',
        border: '#d6a438',
        width: 192,
        height: 320,
      });
      const plaque = new THREE.Mesh(
        new THREE.PlaneGeometry(1.38, 1.98),
        new THREE.MeshStandardMaterial({ map: pTex, roughness: 0.34 })
      );
      plaque.position.set(0, 14.25, tz + 0.52);
      group.add(plaque);
    });
    group.add(buildInstancedTemplate(assets.torii, toriiMats, { castShadow: true, receiveShadow: true }));
  }

  // 4. Arched Vermilion Drum Bridges (GPU-instanced, shadow-casting!)
  const bridgeSpecs = [
    { x: 0,   y: 1.65, z: 146, ry: 0,    scale: 1.0 },
    { x: 0,   y: 1.65, z: 117, ry: 0,    scale: 0.96 },
    { x: -34, y: 1.65, z: 42,  ry: 0.38, scale: 1.05 },
    { x: -46, y: 1.65, z: -28, ry: 0.25, scale: 1.1 },
    { x: 74,  y: 1.65, z: 68,  ry: 0,    scale: 0.95 },
    { x: -12, y: 1.65, z: -68, ry: 0,    scale: 1.05 },
  ];
  if (assets.bridge) {
    const bMats = bridgeSpecs.map((b) => {
      dummy.position.set(b.x, b.y, b.z);
      dummy.rotation.set(0, b.ry, 0);
      dummy.scale.setScalar(b.scale);
      dummy.updateMatrix();
      return dummy.matrix.clone();
    });
    group.add(buildInstancedTemplate(assets.bridge, bMats, { castShadow: true, receiveShadow: true }));
  }

  // 5. Grand 5-Tier & 3-Tier Land Pagodas (GPU-instanced, shadow-casting!)
  const pagoda5Spots = [
    { x: -24, y: 1.8, z: 102, ry: 0.0,  scale: 1.18 },
    { x: -55, y: 1.8, z: 148, ry: 0.4,  scale: 1.05 },
    { x: 56,  y: 1.8, z: -18, ry: -0.2, scale: 1.12 },
    { x: -64, y: 1.8, z: -85, ry: 0.2,  scale: 1.0 },
  ];
  if (assets.pagoda5) {
    const p5Mats = pagoda5Spots.map((p) => {
      dummy.position.set(p.x, p.y, p.z);
      dummy.rotation.set(0, p.ry, 0);
      dummy.scale.setScalar(p.scale);
      dummy.updateMatrix();
      return dummy.matrix.clone();
    });
    group.add(buildInstancedTemplate(assets.pagoda5, p5Mats, { castShadow: true, receiveShadow: true }));
  }

  const pagoda3Spots = [
    { x: 34,  y: 1.8, z: 122, ry: 0,     scale: 1.02 },
    { x: -22, y: 1.8, z: 54,  ry: 0.3,   scale: 0.94 },
    { x: 46,  y: 1.8, z: 64,  ry: -0.25, scale: 0.96 },
    { x: -82, y: 1.8, z: 45,  ry: 0.15,  scale: 1.0 },
    { x: 96,  y: 1.8, z: 95,  ry: 0.1,   scale: 1.05 },
    { x: 42,  y: 1.8, z: -96, ry: 0.5,   scale: 1.0 },
  ];
  if (assets.pagoda3) {
    const p3Mats = pagoda3Spots.map((p) => {
      dummy.position.set(p.x, p.y, p.z);
      dummy.rotation.set(0, p.ry, 0);
      dummy.scale.setScalar(p.scale);
      dummy.updateMatrix();
      return dummy.matrix.clone();
    });
    group.add(buildInstancedTemplate(assets.pagoda3, p3Mats, { castShadow: true, receiveShadow: true }));
  }

  // Waterfall Basin Lakeside Pavilion (00:04!)
  const templeTpl = assets.machiya?.getObjectByName('Machiya_TempleHall');
  if (templeTpl) {
    const wfPavilion = cloneAsset(templeTpl, { castShadow: true, receiveShadow: true });
    wfPavilion.position.set(-53, 1.7, 114);
    wfPavilion.rotation.y = 0.25;
    wfPavilion.scale.setScalar(1.25);
    group.add(wfPavilion);
  }

  // 6. DENSE 360-DEGREE KAWARA-TILED MACHIYA CITY (~540 Sculpted Traditional Buildings, Zero Empty Plaza Gaps!)
  const archetypeNames = ['Machiya_Indigo_2F', 'Machiya_Teal_2F', 'Machiya_Shop_1F', 'Machiya_TempleHall'];
  const bucketTransforms = [[], [], [], []];

  const reservedZones = [
    { x: 0,   z: 42,  r: 14 },
    { x: -24, z: 102, r: 12.5 },
    { x: -55, z: 148, r: 12 },
    { x: 56,  z: -18, r: 11.5 },
    { x: -64, z: -85, r: 11 },
    { x: 34,  z: 122, r: 9 },
    { x: -22, z: 54,  r: 8 },
    { x: 46,  z: 64,  r: 8 },
    { x: -53, z: 114, r: 11.5 },
  ];

  // Split near hero machiya (castShadow=true) vs outer city tapestry (castShadow=false) for 2x Vega 8 speed!
  const nearBuckets = [[], [], [], []];
  const farBuckets = [[], [], [], []];
  const pushMachiya = (arch, x, z, mat) => {
    if (Math.hypot(x, z - 60) < 115) nearBuckets[arch].push(mat);
    else farBuckets[arch].push(mat);
  };

  // Tightly packed canal-front traditional machiya shops lining both banks (00:04, 00:06, 00:10!)
  for (let z = 52; z <= 182; z += 7.6) {
    for (const side of [-1, 1]) {
      const bx = side > 0 ? 19.2 : -13.6;
      if (isWaterArea(bx, z)) continue;
      if (reservedZones.some((rz) => Math.hypot(bx - rz.x, z - rz.z) < rz.r)) continue;
      const arch = Math.floor(rng() * 3);
      dummy.position.set(bx, 1.8, z);
      dummy.rotation.set(0, side > 0 ? -Math.PI * 0.5 : Math.PI * 0.5, 0);
      dummy.scale.set(0.95 + rng() * 0.14, 0.94 + rng() * 0.24, 0.96 + rng() * 0.16);
      dummy.updateMatrix();
      pushMachiya(arch, bx, z, dummy.matrix.clone());
    }
  }

  // Dense 360-degree Kyoto-style historic rooftop tapestry filling every city block out to R=192m
  for (let gx = -182; gx <= 182; gx += 10.6) {
    for (let gz = -176; gz <= 182; gz += 10.2) {
      const x = gx + (rng() - 0.5) * 1.6;
      const z = gz + (rng() - 0.5) * 1.6;
      if (Math.hypot(x, z) > 194) continue;
      if (isWaterArea(x, z)) continue;
      if (z > 42 && Math.abs(x) < 23.5) continue;
      if (reservedZones.some((rz) => Math.hypot(x - rz.x, z - rz.z) < rz.r)) continue;
      if (Math.abs(Math.round(gx / 10.6)) % 5 === 0 && Math.abs(Math.round(gz / 10.2)) % 5 === 0) continue;

      const arch = rng() < 0.10 ? 3 : Math.floor(rng() * 3);
      const rotStep = Math.floor(rng() * 4) * (Math.PI * 0.5);
      dummy.position.set(x, 1.8, z);
      dummy.rotation.set(0, rotStep, 0);
      const sc = 0.88 + rng() * 0.34;
      dummy.scale.set(sc, sc * (0.90 + rng() * 0.28), sc);
      dummy.updateMatrix();
      pushMachiya(arch, x, z, dummy.matrix.clone());
    }
  }

  if (assets.machiya) {
    archetypeNames.forEach((name, idx) => {
      const src = assets.machiya.getObjectByName(name);
      if (!src) return;
      if (nearBuckets[idx].length > 0) {
        group.add(buildInstancedTemplate(src, nearBuckets[idx], { castShadow: true, receiveShadow: true }));
      }
      if (farBuckets[idx].length > 0) {
        group.add(buildInstancedTemplate(src, farBuckets[idx], { castShadow: false, receiveShadow: true }));
      }
    });
  }

  // 7. Canal-Side Street Market Banners & Striped Noren Curtains (花見, 桜餅, 茶屋, 抹茶, 団子, 扇子!)
  const bannerSpecs = [
    { text: '花見', bg: '#c92316', fg: '#fff6e0', border: '#e5b942' },
    { text: '桜餅', bg: '#faf4e6', fg: '#1e1614', border: '#c92316' },
    { text: '抹茶', bg: '#1e6b3a', fg: '#fff6e0', border: '#e5b942' },
    { text: '茶屋', bg: '#162848', fg: '#f8e9c4', border: '#d8a63c' },
    { text: '団子', bg: '#faf4e6', fg: '#8f1b14', border: '#2a2220' },
    { text: '扇子', bg: '#b81d18', fg: '#fff2d2', border: '#d8a63c' },
  ];
  const bannerMats = bannerSpecs.map((bs) => {
    const tex = createKanjiSignTexture(bs.text, {
      bg: bs.bg,
      fg: bs.fg,
      border: bs.border,
      width: 128,
      height: 384,
      fontScale: 0.66,
    });
    return new THREE.MeshStandardMaterial({ map: tex, side: THREE.DoubleSide, roughness: 0.72 });
  });
  const bannerGeo = new THREE.PlaneGeometry(0.98, 2.85);
  const poleMat = new THREE.MeshStandardMaterial({ color: 0x2b1b12, roughness: 0.75 });
  for (let i = 0; i < 20; i++) {
    const z = 54 + i * 6.4;
    const side = i % 2 === 0 ? 1 : -1;
    const bx = side * 10.4;
    const banner = new THREE.Mesh(bannerGeo, bannerMats[i % bannerMats.length]);
    banner.position.set(bx, 4.15, z);
    banner.rotation.y = side > 0 ? -0.32 : 0.32;
    group.add(banner);
    const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.06, 4.4, 6), poleMat);
    pole.position.set(bx + side * 0.55, 3.85, z);
    group.add(pole);
  }

  // 8. Hanging Overhead Red & Warm-White Chochin Lantern Strings + Floating Canal Lanterns (00:06, 00:08, 00:10, 00:12!)
  const lanternGeo = new THREE.SphereGeometry(0.35, 12, 10);
  lanternGeo.scale(0.86, 1.24, 0.86);
  const redLanternMat = new THREE.MeshStandardMaterial({
    map: createLanternTexture({ colorTop: '#d41b0e', colorMid: '#f73d1b' }),
    emissive: new THREE.Color('#ff3610'),
    emissiveIntensity: 0.92,
    roughness: 0.48,
  });
  const creamLanternMat = new THREE.MeshStandardMaterial({
    map: createLanternTexture({ colorTop: '#f2dba8', colorMid: '#fff2cf' }),
    emissive: new THREE.Color('#ffc866'),
    emissiveIntensity: 0.82,
    roughness: 0.48,
  });
  emissiveMaterials.push(
    { mat: redLanternMat, day: 0.92, sunset: 1.55, night: 2.15 },
    { mat: creamLanternMat, day: 0.82, sunset: 1.45, night: 1.95 }
  );

  const redPositions = [];
  const creamPositions = [];

  const garlandZs = [151, 138, 127, 107, 97, 87, 77, 63, 52];
  for (const gz of garlandZs) {
    const count = 13;
    for (let i = 0; i < count; i++) {
      const u = -1 + (2 * i) / (count - 1);
      const lx = u * 9.2;
      const ly = 7.3 - (1 - u * u) * 1.15;
      if (i % 2 === 0) redPositions.push(new THREE.Vector3(lx, ly, gz));
      else creamPositions.push(new THREE.Vector3(lx, ly, gz));
    }
    for (const sx of [-9.4, 9.4]) {
      const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.14, 6.4, 8), redRailMat);
      pole.position.set(sx, 4.9, gz);
      group.add(pole);
    }
  }

  for (let z = 48; z <= 172; z += 4.2) {
    for (const sx of [-8.4, 8.4]) {
      if (Math.round(z) % 2 === 0) redPositions.push(new THREE.Vector3(sx, 3.15, z));
      else creamPositions.push(new THREE.Vector3(sx, 3.15, z));
    }
  }

  // 82 Glowing Floating Canal Lanterns (toro nagashi) drifting across the mirror water!
  const floatBaseGeo = new THREE.CylinderGeometry(0.46, 0.34, 0.10, 8);
  const floatBaseMat = new THREE.MeshStandardMaterial({ color: 0x5c361d, roughness: 0.78 });
  const floatCount = 82;
  const floatBases = new THREE.InstancedMesh(floatBaseGeo, floatBaseMat, floatCount);

  for (let i = 0; i < floatCount; i++) {
    let fx, fz;
    if (i < 58) {
      fx = (rng() - 0.5) * 12.6;
      fz = 47 + rng() * 130;
    } else {
      const a = rng() * Math.PI * 2;
      const r = 34 + rng() * 6.5;
      fx = Math.cos(a) * r;
      fz = Math.sin(a) * r;
    }
    const isRed = rng() < 0.30;
    dummy.position.set(fx, 0.06, fz);
    dummy.rotation.set(0, rng() * Math.PI, 0);
    dummy.scale.setScalar(1);
    dummy.updateMatrix();
    floatBases.setMatrixAt(i, dummy.matrix);

    if (isRed) redPositions.push(new THREE.Vector3(fx, 0.36, fz));
    else creamPositions.push(new THREE.Vector3(fx, 0.36, fz));
  }
  floatBases.instanceMatrix.needsUpdate = true;
  group.add(floatBases);

  const buildLanternInst = (positions, mat) => {
    const inst = new THREE.InstancedMesh(lanternGeo, mat, positions.length);
    positions.forEach((p, idx) => {
      dummy.position.copy(p);
      dummy.rotation.set(0, 0, 0);
      dummy.scale.setScalar(1);
      dummy.updateMatrix();
      inst.setMatrixAt(idx, dummy.matrix);
    });
    inst.instanceMatrix.needsUpdate = true;
    return inst;
  };
  group.add(buildLanternInst(redPositions, redLanternMat));
  group.add(buildLanternInst(creamPositions, creamLanternMat));

  // 9. Dense Pink Sakura Petal Rafts (hanaikada) drifting across the mirror canal water!
  const raftTex = createPetalRaftTexture();
  const raftMat = new THREE.MeshBasicMaterial({
    map: raftTex,
    transparent: true,
    opacity: 0.90,
    depthWrite: false,
  });
  const raftGeo = new THREE.PlaneGeometry(4.6, 4.6);
  raftGeo.rotateX(-Math.PI * 0.5);
  const raftCount = 130;
  const rafts = new THREE.InstancedMesh(raftGeo, raftMat, raftCount);
  for (let i = 0; i < raftCount; i++) {
    let rx, rz;
    if (i < 90) {
      rx = (rng() - 0.5) * 14.0;
      rz = 45 + rng() * 135;
    } else {
      const a = rng() * Math.PI * 2;
      const rad = 33 + rng() * 8;
      rx = Math.cos(a) * rad;
      rz = Math.sin(a) * rad;
    }
    dummy.position.set(rx, 0.04 + (i % 3) * 0.004, rz);
    dummy.rotation.set(0, rng() * Math.PI * 2, 0);
    dummy.scale.setScalar(0.65 + rng() * 1.05);
    dummy.updateMatrix();
    rafts.setMatrixAt(i, dummy.matrix);
  }
  rafts.instanceMatrix.needsUpdate = true;
  group.add(rafts);

  // 10. Traditional Wooden Canal Boats (Yakatabune) gently bobbing along the mirrored canals!
  const boats = [];
  if (assets.boat) {
    const boatSpots = [
      { x: -4.2, z: 152, ry: 0.14 },
      { x: 3.6,  z: 138, ry: -0.18 },
      { x: -3.5, z: 96,  ry: 0.12 },
      { x: 3.8,  z: 86,  ry: -0.10 },
      { x: -3.8, z: 62,  ry: 0.08 },
      { x: -42,  z: 10,  ry: 0.45 },
    ];
    boatSpots.forEach((bs, i) => {
      const b = cloneAsset(assets.boat, { castShadow: true, receiveShadow: true });
      b.position.set(bs.x, 0.15, bs.z);
      b.rotation.y = bs.ry;
      group.add(b);
      boats.push({ mesh: b, baseZ: bs.z, baseRy: bs.ry, phase: i * 1.3 });
    });
  }

  // 11. 6 Sculpted Leaping Japanese Koi Fish + Glistening Water Spray Fans (00:08 & 00:10!)
  const leapingKoi = [];
  const splashMat = new THREE.MeshStandardMaterial({
    map: sharedTex?.mistPuff || null,
    color: 0xffffff,
    emissive: 0xdff6ff,
    emissiveIntensity: 0.35,
    transparent: true,
    opacity: 0.85,
    depthWrite: false,
    side: THREE.DoubleSide,
  });
  if (assets.koi) {
    // Hero foreground koi #1 (sweeping left foreground) & #2 (mid-right) poised dramatically mid-leap at simTime=4.2!
    const koiSpecs = [
      { cx: -2.1, cz: 134.2, rx: 2.3, height: 2.8, speed: 0.72, phase: 4.86, ry: 0.62,  scale: 1.72 },
      { cx: 2.3,  cz: 130.5, rx: 2.4, height: 2.9, speed: 0.70, phase: 4.80, ry: -0.60, scale: 1.56 },
      { cx: 0.1,  cz: 112.0, rx: 2.1, height: 2.7, speed: 0.76, phase: 4.65, ry: 0.20,  scale: 1.25 },
      { cx: -2.2, cz: 103.0, rx: 2.0, height: 2.6, speed: 0.68, phase: 5.05, ry: 0.72,  scale: 1.15 },
      { cx: 2.2,  cz: 92.0,  rx: 2.0, height: 2.5, speed: 0.74, phase: 4.75, ry: -0.40, scale: 1.18 },
      { cx: -1.0, cz: 138.0, rx: 1.9, height: 2.5, speed: 0.71, phase: 3.40, ry: 0.35,  scale: 1.15 },
    ];
    const splashFanGeo = new THREE.ConeGeometry(1.15, 1.9, 10, 1, true);
    splashFanGeo.scale(1, -1, 1); // inverted flared liquid splash crown!
    for (const ks of koiSpecs) {
      const kMesh = cloneAsset(assets.koi, { castShadow: true, receiveShadow: false });
      kMesh.scale.setScalar(ks.scale);
      group.add(kMesh);

      const splash = new THREE.Mesh(splashFanGeo, splashMat);
      splash.position.set(ks.cx, 0.72, ks.cz);
      group.add(splash);

      leapingKoi.push({ mesh: kMesh, splash, ...ks });
    }
  }

  // 12. Lush Volumetric Canal-Bank & Courtyard Cherry Trees (Million-Blossom Subsurface Sprig Canopies!)
  const streetTreeSpots = [];
  for (let z = 48; z <= 182; z += 9.5) {
    streetTreeSpots.push({ x: -10.5, z, s: 1.05 + rng() * 0.35 });
    streetTreeSpots.push({ x: 10.5,  z: z + 3.8, s: 1.05 + rng() * 0.35 });
  }
  for (let i = 0; i < 145; i++) {
    const a = rng() * Math.PI * 2;
    const rad = 46 + rng() * 140;
    const tx = Math.cos(a) * rad;
    const tz = Math.sin(a) * rad;
    if (isWaterArea(tx, tz)) continue;
    if (tz > 42 && Math.abs(tx) < 22) continue;
    streetTreeSpots.push({ x: tx, z: tz, s: 0.92 + rng() * 0.55 });
  }

  const trunkGeo = new THREE.CylinderGeometry(0.24, 0.44, 4.3, 7);
  trunkGeo.translate(0, 2.15, 0);
  const trunkMat = new THREE.MeshStandardMaterial({ color: 0x3b2419, roughness: 0.88 });
  const streetTrunks = new THREE.InstancedMesh(trunkGeo, trunkMat, streetTreeSpots.length);
  const clusterTransforms = [];
  const clusterColors = [];
  const sakuraShades = [
    new THREE.Color('#ffe8f1'),
    new THREE.Color('#ffcbe0'),
    new THREE.Color('#ffb5d3'),
    new THREE.Color('#fff5f9'),
  ];

  streetTreeSpots.forEach((st, idx) => {
    dummy.position.set(st.x, 1.8, st.z);
    dummy.rotation.set((rng() - 0.5) * 0.14, rng() * Math.PI * 2, (rng() - 0.5) * 0.14);
    dummy.scale.setScalar(st.s);
    dummy.updateMatrix();
    streetTrunks.setMatrixAt(idx, dummy.matrix);

    for (let c = 0; c < 3; c++) {
      const ca = c * 2.1 + rng() * 0.6;
      dummy.position.set(
        st.x + Math.cos(ca) * 1.45 * st.s,
        1.8 + (4.4 + (c === 0 ? 1.1 : 0.2)) * st.s,
        st.z + Math.sin(ca) * 1.45 * st.s
      );
      dummy.rotation.set(rng() * 0.4, rng() * Math.PI * 2, rng() * 0.4);
      dummy.scale.setScalar((1.65 + rng() * 0.60) * st.s);
      dummy.updateMatrix();
      clusterTransforms.push(dummy.matrix.clone());
      clusterColors.push(sakuraShades[Math.floor(rng() * sakuraShades.length)]);
    }
  });
  streetTrunks.instanceMatrix.needsUpdate = true;
  group.add(streetTrunks);

  if (sharedTex?.sakuraSprig) {
    const streetBlossoms = createSakuraCanopyInstanced(sharedTex.sakuraSprig, clusterTransforms, clusterColors, {
      castShadow: false,
    });
    group.add(streetBlossoms.mesh);
  }

  // 13. Elevated Futuristic Monorail Guideway + Animated 4-Car Sleek Silver/Red Train (00:04, 00:10, 00:12!)
  const monoPoints = [
    new THREE.Vector3(13.8, 6.4, 178),
    new THREE.Vector3(13.8, 6.4, 118),
    new THREE.Vector3(13.8, 6.4, 62),
    new THREE.Vector3(22.0, 7.2, 36),
    new THREE.Vector3(62.0, 9.0, 22),
    new THREE.Vector3(98.0, 10.8, -18),
    new THREE.Vector3(96.0, 10.4, -88),
    new THREE.Vector3(38.0, 9.5, -116),
    new THREE.Vector3(-42.0, 9.5, -112),
    new THREE.Vector3(-96.0, 10.2, -55),
    new THREE.Vector3(-92.0, 9.2, 42),
    new THREE.Vector3(-76.0, 8.2, 138),
    new THREE.Vector3(-18.0, 7.0, 176),
  ];
  const monoCurve = new THREE.CatmullRomCurve3(monoPoints, true, 'catmullrom', 0.4);
  const trackGeo = new THREE.TubeGeometry(monoCurve, 180, 0.92, 8, true);
  trackGeo.scale(1, 0.62, 1);
  const trackMat = new THREE.MeshStandardMaterial({ color: 0xd0d8e4, metalness: 0.72, roughness: 0.26 });
  const trackMesh = new THREE.Mesh(trackGeo, trackMat);
  trackMesh.castShadow = true;
  group.add(trackMesh);

  const glowStripGeo = new THREE.TubeGeometry(monoCurve, 160, 0.22, 6, true);
  const cyanStripMat = new THREE.MeshStandardMaterial({
    color: 0x32f0ff,
    emissive: 0x1ee3ff,
    emissiveIntensity: 2.0,
    roughness: 0.2,
  });
  emissiveMaterials.push({ mat: cyanStripMat, day: 1.85, sunset: 2.6, night: 3.6 });
  const glowStrip = new THREE.Mesh(glowStripGeo, cyanStripMat);
  glowStrip.position.y = 0.28;
  group.add(glowStrip);

  const pylonInst = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.45, 0.62, 1.0, 8), trackMat, 44);
  for (let i = 0; i < 44; i++) {
    const pt = monoCurve.getPointAt(i / 44);
    dummy.position.set(pt.x, pt.y * 0.5, pt.z);
    dummy.rotation.set(0, 0, 0);
    dummy.scale.set(1, pt.y, 1);
    dummy.updateMatrix();
    pylonInst.setMatrixAt(i, dummy.matrix);
  }
  pylonInst.instanceMatrix.needsUpdate = true;
  group.add(pylonInst);

  const trainCars = [];
  const carTpl = assets.futuristic?.getObjectByName('MonorailCar');
  if (carTpl) {
    for (let c = 0; c < 4; c++) {
      const car = cloneAsset(carTpl, { castShadow: true, receiveShadow: true });
      car.scale.setScalar(1.02);
      group.add(car);
      trainCars.push(car);
    }
  }

  // 14. Neo-Futuristic Outer Skyline (GPU-instanced Spires, Observation Towers & Geodesic Bio-Domes!)
  const spireTpl = assets.futuristic?.getObjectByName('SpireGlassTower');
  const obsTpl = assets.futuristic?.getObjectByName('RingedObservationTower');
  if (spireTpl && obsTpl) {
    const spirePlacements = [
      { type: 'spire', x: -78,  z: -8,   scale: 1.05, ry: 0.3 },
      { type: 'spire', x: -102, z: 32,   scale: 0.92, ry: 1.2 },
      { type: 'spire', x: -124, z: -48,  scale: 1.18, ry: 0.8 },
      { type: 'obs',   x: -112, z: -92,  scale: 0.95, ry: 0.0 },
      { type: 'spire', x: -58,  z: -138, scale: 0.98, ry: 2.1 },
      { type: 'spire', x: 74,   z: -122, scale: 0.90, ry: 0.5 },
      { type: 'obs',   x: 112,  z: -42,  scale: 1.12, ry: 0.4 },
      { type: 'obs',   x: 128,  z: -6,   scale: 1.24, ry: 0.9 },
      { type: 'spire', x: 108,  z: 38,   scale: 1.08, ry: 1.7 },
      { type: 'spire', x: 138,  z: 72,   scale: 0.95, ry: 2.4 },
      { type: 'obs',   x: -138, z: 98,   scale: 0.88, ry: 0.2 },
      { type: 'spire', x: 88,   z: -76,  scale: 1.15, ry: 1.0 },
    ];
    const sMats = [];
    const oMats = [];
    for (const sp of spirePlacements) {
      dummy.position.set(sp.x, 1.8, sp.z);
      dummy.rotation.set(0, sp.ry, 0);
      dummy.scale.setScalar(sp.scale);
      dummy.updateMatrix();
      if (sp.type === 'obs') oMats.push(dummy.matrix.clone());
      else sMats.push(dummy.matrix.clone());
    }
    group.add(buildInstancedTemplate(spireTpl, sMats, { castShadow: false, receiveShadow: true }));
    group.add(buildInstancedTemplate(obsTpl, oMats, { castShadow: false, receiveShadow: true }));
  }

  const domeMat = new THREE.MeshPhysicalMaterial({
    color: 0x8be4f5,
    roughness: 0.10,
    metalness: 0.12,
    transmission: 0.65,
    transparent: true,
    opacity: 0.72,
  });
  const domeWireMat = new THREE.MeshStandardMaterial({
    color: 0xd0e4f2,
    metalness: 0.84,
    roughness: 0.22,
    wireframe: true,
  });
  for (const [dx, dz, rad] of [[78, -6, 13], [-74, -46, 11], [95, 58, 10]]) {
    const geo = new THREE.SphereGeometry(rad, 16, 10, 0, Math.PI * 2, 0, Math.PI * 0.5);
    const dome = new THREE.Mesh(geo, domeMat);
    dome.position.set(dx, 1.8, dz);
    group.add(dome);
    const frame = new THREE.Mesh(geo, domeWireMat);
    frame.position.set(dx, 1.82, dz);
    frame.scale.setScalar(1.008);
    group.add(frame);
  }

  function update(time) {
    water.uniforms.uTime.value = time;

    for (const b of boats) {
      b.mesh.position.y = 0.16 + Math.sin(time * 1.4 + b.phase) * 0.07;
      b.mesh.rotation.z = Math.sin(time * 1.1 + b.phase) * 0.025;
      b.mesh.rotation.x = Math.cos(time * 0.9 + b.phase) * 0.018;
    }

    for (const k of leapingKoi) {
      const cycle = (time * k.speed + k.phase) % (Math.PI * 2);
      const u = (cycle % Math.PI) / Math.PI;
      const arcY = Math.sin(u * Math.PI) * k.height - 0.45;
      const forward = (u - 0.5) * k.rx * 2.1;
      const cosR = Math.cos(k.ry);
      const sinR = Math.sin(k.ry);
      k.mesh.position.set(k.cx + sinR * forward, arcY, k.cz + cosR * forward);
      const dy = Math.cos(u * Math.PI) * k.height * Math.PI;
      const pitch = Math.atan2(dy, k.rx * 2.1);
      k.mesh.rotation.set(pitch, k.ry + Math.PI, Math.sin(time * 7.0 + k.phase) * 0.14);

      const nearSurface = Math.exp(-Math.pow((u - 0.15) * 6.0, 2)) + Math.exp(-Math.pow((u - 0.85) * 6.0, 2));
      const spScale = 0.55 + nearSurface * 1.15;
      k.splash.scale.set(spScale, spScale * 1.1, spScale);
      k.splash.rotation.y = time * 1.2 + k.phase;
    }

    // Gliding 4-car Monorail passing right beside the Teahouse at simTime=4.2!
    const baseT = (time * 0.024 + 0.095) % 1.0;
    const carSpacing = 0.0142;
    for (let i = 0; i < trainCars.length; i++) {
      const t = (baseT - i * carSpacing + 1.0) % 1.0;
      const pos = monoCurve.getPointAt(t);
      const ahead = monoCurve.getPointAt((t + 0.005) % 1.0);
      trainCars[i].position.set(pos.x, pos.y + 0.35, pos.z);
      trainCars[i].lookAt(ahead.x, ahead.y + 0.35, ahead.z);
    }
  }

  return { group, water, waterUniforms: water.uniforms, emissiveMaterials, update };
}
