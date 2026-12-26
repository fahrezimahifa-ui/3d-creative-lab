import * as THREE from 'three';
import { cloneAsset, buildInstancedTemplate } from './assets.js';
import {
  createTatamiTextures,
  createTableRunnerTexture,
  createKanjiSignTexture,
  createLanternTexture,
  createBarkTextures,
  createWisteriaCurtainTexture,
  createByobuScreenTexture,
} from '../textures.js';
import {
  createWaterfallMaterial,
  createRainbowMaterial,
  createIncenseSmokeMaterial,
  createSakuraCanopyInstanced,
} from '../shaders.js';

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
 * Zones 4, 5 & 6 (Full-Potential Indistinguishable 1:1 Overhaul!):
 * - Waterfront Teahouse + Interior Golden Slat Sunbeams + Kintsugi Tea Ceremony + Kettle Steam + Incense Smoke + Byobu + Wagasa
 * - Mirror-Reflective Inner Koi Pond + Lily Pads + Swimming Koi + Red Garden Bridge
 * - Colossal Sakura Tree + Furrowed Mossy Bark + 8 Stone Toro + 7 Sculpted Blender Curved-Roof Treehouses
 * - 750 Volumetric Subsurface-Scattered Million-Blossom 5-Petal Sakura Canopy Bouquets + Hero Triple Kanji Lantern (桜/花/春)
 * - 5 Floating Wisteria & Waterfall Pagoda Islands + Volumetric Spray Geyser Fountain & Luminous Rainbow Arc
 * - Sweeping Flock of 18 Articulated Flapping Red-Crowned Japanese Cranes (Tancho)
 */
export function buildTeahouseTreeAndSkyIslands(scene, assets, sharedTex) {
  const group = new THREE.Group();
  group.name = 'Zones_Teahouse_GiantTree_FloatingIslands_Cranes';
  scene.add(group);

  const rng = mulberry32(8888);
  const dummy = new THREE.Object3D();
  const emissiveMaterials = [];

  // =========================================================================
  // 1. WATERFRONT TEAHOUSE PAVILION + SUNLIT INTERIOR (00:12, 00:13, 00:14!)
  // =========================================================================
  const teahouseRoot = new THREE.Group();
  teahouseRoot.position.set(0, 1.8, 42);
  group.add(teahouseRoot);

  if (assets.teahouse) {
    const pavilion = cloneAsset(assets.teahouse, { castShadow: true, receiveShadow: true });
    pavilion.rotation.y = Math.PI;
    teahouseRoot.add(pavilion);
  }

  // Woven Tatami Mat Floor receiving crisp diagonal afternoon wooden-slat sunlight shadows!
  const tatamiTex = createTatamiTextures();
  const tatamiMat = new THREE.MeshStandardMaterial({
    map: tatamiTex.map,
    bumpMap: tatamiTex.bumpMap,
    bumpScale: 0.035,
    roughness: 0.78,
  });
  const tatamiFloor = new THREE.Mesh(new THREE.PlaneGeometry(12.4, 8.2), tatamiMat);
  tatamiFloor.rotation.x = -Math.PI * 0.5;
  tatamiFloor.position.set(0, 0.25, 0);
  tatamiFloor.receiveShadow = true;
  teahouseRoot.add(tatamiFloor);

  // Rich Crimson Ceremonial Carpet (Mosen) + Zabuton Cushions
  const rugMat = new THREE.MeshStandardMaterial({ color: 0xb8161a, roughness: 0.88 });
  const rugMesh = new THREE.Mesh(new THREE.BoxGeometry(3.9, 0.025, 3.1), rugMat);
  rugMesh.position.set(0, 0.265, 0.35);
  rugMesh.receiveShadow = true;
  teahouseRoot.add(rugMesh);

  const zabutonMat = new THREE.MeshStandardMaterial({ color: 0x168072, roughness: 0.85 });
  for (const zx of [-2.35, 2.35]) {
    const zMesh = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.09, 0.95), zabutonMat);
    zMesh.position.set(zx, 0.30, 0.45);
    zMesh.rotation.y = zx > 0 ? -0.12 : 0.14;
    zMesh.castShadow = true;
    zMesh.receiveShadow = true;
    teahouseRoot.add(zMesh);
  }

  // Sculpted Blender Tea Ceremony Hero Props (Chabudai, Kintsugi Bowl + Matcha Foam + Sakura Petal, Chasen, Tetsubin, Wagashi, Furin!)
  if (assets.teaSet) {
    const teaProps = cloneAsset(assets.teaSet, { castShadow: true, receiveShadow: true });
    teaProps.position.set(0, 0.278, 0.35);
    teahouseRoot.add(teaProps);
  }

  // Indigo & Sakura Silk Embroidered Table Runner with Gold Fringe
  const runnerTex = createTableRunnerTexture();
  const runnerMesh = new THREE.Mesh(
    new THREE.PlaneGeometry(1.12, 1.48),
    new THREE.MeshStandardMaterial({ map: runnerTex, roughness: 0.58, side: THREE.DoubleSide })
  );
  runnerMesh.rotation.x = -Math.PI * 0.5;
  runnerMesh.position.set(0, 0.664, 0.35);
  runnerMesh.receiveShadow = true;
  teahouseRoot.add(runnerMesh);

  // Live GLSL Rising Incense Smoke + Subtle Hot Cast-Iron Kettle Steam Wisp!
  const smoke = createIncenseSmokeMaterial();
  const smokePlane1 = new THREE.Mesh(new THREE.PlaneGeometry(0.24, 0.95, 4, 16), smoke.mat);
  smokePlane1.position.set(-0.78, 1.24, 0.21);
  teahouseRoot.add(smokePlane1);
  const smokePlane2 = smokePlane1.clone();
  smokePlane2.rotation.y = Math.PI * 0.5;
  teahouseRoot.add(smokePlane2);

  const kettleSteam = new THREE.Mesh(new THREE.PlaneGeometry(0.28, 0.68, 4, 12), smoke.mat);
  kettleSteam.position.set(0.18, 1.18, -0.63);
  teahouseRoot.add(kettleSteam);

  // Swaying Japanese Calligraphy Paper Strip (春風) hanging beneath the Glass Furin Wind Chime!
  const furinPivot = new THREE.Group();
  furinPivot.position.set(1.05, 1.82, -1.00);
  teahouseRoot.add(furinPivot);
  const stripTex = createKanjiSignTexture('春風', {
    bg: '#f7f5ee',
    fg: '#141418',
    border: '#d63a2f',
    width: 128,
    height: 360,
    fontScale: 0.64,
  });
  const furinStrip = new THREE.Mesh(
    new THREE.PlaneGeometry(0.11, 0.34),
    new THREE.MeshStandardMaterial({ map: stripTex, side: THREE.DoubleSide, roughness: 0.72 })
  );
  furinStrip.position.set(0, -0.22, 0);
  furinPivot.add(furinStrip);

  // Scattered 3D sakura petals resting on the indigo table runner
  const tablePetalGeo = new THREE.CircleGeometry(0.028, 5);
  const tablePetalMat = new THREE.MeshStandardMaterial({ color: 0xffb3cf, side: THREE.DoubleSide, roughness: 0.45 });
  for (const [px, pz] of [[-0.36, 0.48], [-0.28, 0.52], [-0.42, 0.42], [0.22, 0.14], [0.34, 0.22], [-0.18, 0.62], [0.16, 0.58], [0.46, 0.40]]) {
    const p = new THREE.Mesh(tablePetalGeo, tablePetalMat);
    p.rotation.x = -Math.PI * 0.5;
    p.rotation.z = rng() * Math.PI * 2;
    p.position.set(px, 0.668, pz);
    teahouseRoot.add(p);
  }

  // Dedicated Crisp Shadow-Casting Golden Sunbeam SpotLight slicing diagonally through the western slats onto the tatami & tea table (00:13-00:14!)
  const teaSunSpot = new THREE.SpotLight(0xffe6ba, 62, 26, Math.PI * 0.34, 0.38, 1.2);
  teaSunSpot.position.set(-9.5, 5.2, -2.0);
  teaSunSpot.target.position.set(1.2, 0.2, 1.0);
  teaSunSpot.castShadow = true;
  teaSunSpot.shadow.mapSize.set(1024, 1024);
  teaSunSpot.shadow.bias = -0.0004;
  teaSunSpot.shadow.normalBias = 0.02;
  teahouseRoot.add(teaSunSpot, teaSunSpot.target);

  // Soft warm ambient bounce over Kintsugi tea set
  const teaLight = new THREE.PointLight(0xffdfad, 3.8, 13, 1.3);
  teaLight.position.set(0.4, 2.7, 0.5);
  teahouseRoot.add(teaLight);

  // Golden Leaf Sakura Byobu Folding Screen on left wall + Colorful Japanese Wagasa Parasols on right veranda (00:13!)
  const byobu = new THREE.Mesh(
    new THREE.PlaneGeometry(3.6, 1.85),
    new THREE.MeshStandardMaterial({ map: createByobuScreenTexture(), roughness: 0.36, metalness: 0.35, side: THREE.DoubleSide })
  );
  byobu.position.set(-4.8, 1.18, -0.6);
  byobu.rotation.y = Math.PI * 0.38;
  teahouseRoot.add(byobu);

  for (const wg of [
    { x: 4.5, y: 1.05, z: -2.6, col: 0x1ea896, rx: 0.55, rz: -0.35 },
    { x: 5.2, y: 0.92, z: -1.4, col: 0xf47a9e, rx: 0.42, rz: -0.45 },
  ]) {
    const uGroup = new THREE.Group();
    const canopy = new THREE.Mesh(
      new THREE.ConeGeometry(0.88, 0.28, 16, 1, true),
      new THREE.MeshStandardMaterial({ color: wg.col, roughness: 0.52, side: THREE.DoubleSide })
    );
    const handle = new THREE.Mesh(
      new THREE.CylinderGeometry(0.02, 0.02, 1.45, 6),
      new THREE.MeshStandardMaterial({ color: 0x3b2214, roughness: 0.7 })
    );
    handle.position.y = -0.62;
    uGroup.add(canopy, handle);
    uGroup.position.set(wg.x, wg.y, wg.z);
    uGroup.rotation.set(wg.rx, 0.3, wg.rz);
    teahouseRoot.add(uGroup);
  }

  // Front eave & interior coffered-ceiling red/cream hanging lanterns
  const thLanternGeo = new THREE.SphereGeometry(0.26, 12, 10);
  thLanternGeo.scale(0.85, 1.25, 0.85);
  const thLanternMat = new THREE.MeshStandardMaterial({
    map: createLanternTexture({ colorTop: '#db1d10', colorMid: '#ff4220' }),
    emissive: new THREE.Color('#ff3b14'),
    emissiveIntensity: 1.1,
    roughness: 0.45,
  });
  const thCreamMat = new THREE.MeshStandardMaterial({
    map: createLanternTexture({ colorTop: '#f5e1b5', colorMid: '#fff5dc' }),
    emissive: new THREE.Color('#ffcf78'),
    emissiveIntensity: 1.0,
    roughness: 0.45,
  });
  emissiveMaterials.push(
    { mat: thLanternMat, day: 1.05, sunset: 1.8, night: 2.5 },
    { mat: thCreamMat, day: 0.95, sunset: 1.7, night: 2.3 }
  );
  for (const lx of [-5.8, -3.1, 3.1, 5.8]) {
    const l = new THREE.Mesh(thLanternGeo, thLanternMat);
    l.position.set(lx, 3.65, 5.3);
    teahouseRoot.add(l);
  }
  for (const [ix, iz, isRed] of [[-3.8, -2.5, true], [3.8, -2.5, true], [-2.2, 2.2, false], [2.2, 2.2, false]]) {
    const il = new THREE.Mesh(thLanternGeo, isRed ? thLanternMat : thCreamMat);
    il.position.set(ix, 3.55, iz);
    teahouseRoot.add(il);
  }

  // =========================================================================
  // 2. INNER KOI POND BEHIND TEAHOUSE (Lily Pads, Swimming Koi & Red Garden Bridge, 00:14 & 00:16!)
  // =========================================================================
  if (assets.bridge) {
    const gardenBridge = cloneAsset(assets.bridge, { castShadow: true, receiveShadow: true });
    gardenBridge.position.set(-4.5, 0.85, 29.5);
    gardenBridge.rotation.y = 0.28;
    gardenBridge.scale.set(0.68, 0.72, 0.68);
    group.add(gardenBridge);
  }

  const lilyGeo = new THREE.CircleGeometry(0.58, 14, 0.25, Math.PI * 1.85);
  lilyGeo.rotateX(-Math.PI * 0.5);
  const lilyMat = new THREE.MeshStandardMaterial({ color: 0x3b7a2c, roughness: 0.58, side: THREE.DoubleSide });
  const lilyInst = new THREE.InstancedMesh(lilyGeo, lilyMat, 36);
  for (let i = 0; i < 36; i++) {
    dummy.position.set(-12 + rng() * 24, 0.06, 25.5 + rng() * 11.0);
    dummy.rotation.set(0, rng() * Math.PI * 2, 0);
    dummy.scale.setScalar(0.65 + rng() * 0.85);
    dummy.updateMatrix();
    lilyInst.setMatrixAt(i, dummy.matrix);
  }
  lilyInst.instanceMatrix.needsUpdate = true;
  group.add(lilyInst);

  const pondKoi = [];
  if (assets.koi) {
    for (let i = 0; i < 7; i++) {
      const pk = cloneAsset(assets.koi, { castShadow: false, receiveShadow: false });
      pk.scale.setScalar(0.44 + rng() * 0.16);
      group.add(pk);
      pondKoi.push({
        mesh: pk,
        cx: -5.5 + (i - 3) * 2.4,
        cz: 31.5 + (i % 3) * 2.1,
        rx: 2.2 + rng() * 1.8,
        rz: 1.4 + rng() * 1.2,
        speed: 0.45 + rng() * 0.35,
        phase: rng() * Math.PI * 2,
      });
    }
  }

  // =========================================================================
  // 3. COLOSSAL CENTRAL CHERRY BLOSSOM TREE + STONE TORO + 7 SCULPTED TREEHOUSES (00:16, 00:18!)
  // =========================================================================
  if (assets.giantTree) {
    const tree = cloneAsset(assets.giantTree, { castShadow: true, receiveShadow: true });
    const barkTex = createBarkTextures();
    const barkPbr = new THREE.MeshStandardMaterial({
      map: barkTex.map,
      bumpMap: barkTex.bumpMap,
      bumpScale: 0.45,
      roughness: 0.88,
      metalness: 0.02,
    });
    // Handle multi-material arrays cleanly after Blender join_all_meshes!
    tree.traverse((ch) => {
      if (!ch.isMesh || !ch.material) return;
      if (Array.isArray(ch.material)) {
        ch.material = ch.material.map((m) => (m && m.name === 'SakuraBark' ? barkPbr : m));
      } else if (ch.material.name === 'SakuraBark') {
        ch.material = barkPbr;
      }
    });
    tree.position.set(0, 0, 0);
    group.add(tree);
  }

  // 8 Carved Granite Stone Toro Lanterns seated FLUSH on the exact mathematical MossyRootMound height (zero floating!)
  const moundGroundY = (x, z) => {
    const dist = Math.hypot(x, z);
    const t = Math.min(1.0, dist / 33.0);
    const ang = Math.atan2(z, x);
    let h = 8.4 * Math.pow(1.0 - t, 1.45) - 0.6;
    h += 0.45 * Math.sin(ang * 7.0) * t * (1.0 - t) * 4.0;
    return h - 0.18; // embed base plinth firmly into moss!
  };
  if (assets.stoneToro) {
    const toroXZ = [
      [-16.5, 16.0], [-9.2, 18.0], [7.8, 18.4], [16.5, 15.2],
      [19.5, -6.0],  [12.0, -18.5], [-11.5, -18.0], [-20.5, -4.0],
    ];
    const toroMats = toroXZ.map(([tx, tz]) => {
      dummy.position.set(tx, moundGroundY(tx, tz), tz);
      dummy.rotation.set(0, Math.atan2(tx, tz), 0);
      dummy.scale.setScalar(1.25);
      dummy.updateMatrix();
      return dummy.matrix.clone();
    });
    group.add(buildInstancedTemplate(assets.stoneToro, toroMats, { castShadow: true, receiveShadow: true }));
  }

  // Spiraling Vermilion-Railed Wooden Stairway + 7 Sculpted Blender Curved-Roof Treehouse Pavilions (00:18!)
  const deckWoodMat = new THREE.MeshStandardMaterial({ color: 0x5c2e16, roughness: 0.68 });
  const railRedMat = new THREE.MeshStandardMaterial({ color: 0xd92214, roughness: 0.36 });

  const spiralPts = [];
  for (let i = 0; i <= 48; i++) {
    const t = i / 48;
    const ang = t * Math.PI * 3.8 + 0.6;
    const rad = 8.4 - t * 1.4;
    spiralPts.push(new THREE.Vector3(Math.cos(ang) * rad, 10.5 + t * 27.5, Math.sin(ang) * rad));
  }
  const spiralCurve = new THREE.CatmullRomCurve3(spiralPts);
  const stairMesh = new THREE.Mesh(new THREE.TubeGeometry(spiralCurve, 80, 0.55, 6, false), deckWoodMat);
  stairMesh.scale.set(1, 0.35, 1);
  group.add(stairMesh);

  const railPts = spiralPts.map((p) => new THREE.Vector3(p.x * 1.07, p.y + 0.95, p.z * 1.07));
  group.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(railPts), 80, 0.12, 6, false), railRedMat));

  const treeLanternPositionsRed = [];
  const treeLanternPositionsCream = [];
  const treehouseSpecs = [
    { ang: 1.15, y: 18.2, rad: 9.2,  sc: 0.96 },
    { ang: 2.05, y: 22.8, rad: 9.6,  sc: 1.02 },
    { ang: 3.15, y: 26.5, rad: 9.0,  sc: 0.92 },
    { ang: 4.30, y: 29.5, rad: 9.5,  sc: 0.98 },
    { ang: 5.55, y: 21.0, rad: 9.8,  sc: 1.04 },
    { ang: 0.35, y: 33.8, rad: 10.2, sc: 1.08 },
    { ang: 1.62, y: 31.2, rad: 10.0, sc: 0.94 },
  ];

  const thMats = [];
  for (const th of treehouseSpecs) {
    const tx = Math.cos(th.ang) * th.rad;
    const tz = Math.sin(th.ang) * th.rad;
    dummy.position.set(tx, th.y, tz);
    dummy.scale.setScalar(th.sc);
    dummy.lookAt(0, th.y, 0);
    dummy.updateMatrix();
    thMats.push(dummy.matrix.clone());

    const platR = 4.8 * th.sc;
    for (let l = 0; l < 8; l++) {
      const la = (l / 8) * Math.PI * 2;
      const lp = new THREE.Vector3(
        tx + Math.cos(la) * (platR * 0.86),
        th.y - 0.85 - (l % 2) * 0.25,
        tz + Math.sin(la) * (platR * 0.86)
      );
      if (l % 2 === 0) treeLanternPositionsRed.push(lp);
      else treeLanternPositionsCream.push(lp);
    }
  }
  if (assets.treehouseUnit) {
    group.add(buildInstancedTemplate(assets.treehouseUnit, thMats, { castShadow: true, receiveShadow: true }));
  }

  for (let i = 0; i < 38; i++) {
    const p = spiralCurve.getPointAt(i / 37);
    const lp = new THREE.Vector3(p.x * 1.12, p.y + 1.45, p.z * 1.12);
    if (i % 2 === 0) treeLanternPositionsRed.push(lp);
    else treeLanternPositionsCream.push(lp);
  }
  for (let i = 0; i < 28; i++) {
    const a = (i / 28) * Math.PI * 2;
    const rad = 14 + rng() * 19;
    const lp = new THREE.Vector3(Math.cos(a) * rad, 38 + rng() * 24, Math.sin(a) * rad);
    if (i % 2 === 0) treeLanternPositionsRed.push(lp);
    else treeLanternPositionsCream.push(lp);
  }

  const tLanternGeo = new THREE.SphereGeometry(0.54, 12, 10);
  tLanternGeo.scale(0.85, 1.25, 0.85);
  const tRedMat = new THREE.MeshStandardMaterial({
    map: createLanternTexture({ colorTop: '#d61c0f', colorMid: '#f7401e' }),
    emissive: new THREE.Color('#ff3610'),
    emissiveIntensity: 1.0,
    roughness: 0.45,
  });
  const tCreamMat = new THREE.MeshStandardMaterial({
    map: createLanternTexture({ colorTop: '#f3dfb0', colorMid: '#fff4d4' }),
    emissive: new THREE.Color('#ffc966'),
    emissiveIntensity: 0.9,
    roughness: 0.45,
  });
  emissiveMaterials.push(
    { mat: tRedMat, day: 0.95, sunset: 1.65, night: 2.3 },
    { mat: tCreamMat, day: 0.85, sunset: 1.55, night: 2.1 }
  );

  const makeLInst = (pts, mat) => {
    const inst = new THREE.InstancedMesh(tLanternGeo, mat, pts.length);
    pts.forEach((p, i) => {
      dummy.position.copy(p);
      dummy.rotation.set(0, 0, 0);
      dummy.scale.setScalar(1);
      dummy.updateMatrix();
      inst.setMatrixAt(i, dummy.matrix);
    });
    inst.instanceMatrix.needsUpdate = true;
    return inst;
  };
  group.add(makeLInst(treeLanternPositionsRed, tRedMat));
  group.add(makeLInst(treeLanternPositionsCream, tCreamMat));

  const treeGlow = new THREE.PointLight(0xffbe6b, 52, 54, 1.3);
  treeGlow.position.set(0, 25, 10);
  group.add(treeGlow);

  // =========================================================================
  // 4. VOLUMETRIC MILLION-BLOSSOM SAKURA CANOPY + HERO TRIPLE LANTERN (桜/花/春, 00:20 & 00:22!)
  // =========================================================================
  const canopyTransforms = [];
  const canopyColors = [];
  const canopyPalette = [
    new THREE.Color('#fff5f9'),
    new THREE.Color('#ffe5ef'),
    new THREE.Color('#ffd0e3'),
    new THREE.Color('#ffbbd6'),
    new THREE.Color('#ffffff'),
  ];

  // 760 lush pillowy backlit 5-petal sakura bouquets forming a gigantic volumetric spring cloud crown!
  const canopyCount = 760;
  for (let i = 0; i < canopyCount; i++) {
    const u = rng();
    const v = rng();
    const theta = u * Math.PI * 2;
    const phi = Math.acos(2 * v - 1);
    const lobeAngle = Math.floor(rng() * 11) * (Math.PI * 2 / 11);
    const lobeDist = 11 + rng() * 24;
    const lobeY = 41 + rng() * 32;
    const localR = 5 + rng() * 13;
    let cx = Math.cos(lobeAngle) * lobeDist + Math.sin(phi) * Math.cos(theta) * localR;
    let cy = lobeY + Math.cos(phi) * (localR * 0.78);
    let cz = Math.sin(lobeAngle) * lobeDist + Math.sin(phi) * Math.sin(theta) * localR;

    if (i > 540) {
      const rCrown = Math.sqrt(rng()) * 29;
      const aCrown = rng() * Math.PI * 2;
      cx = Math.cos(aCrown) * rCrown;
      cz = Math.sin(aCrown) * rCrown;
      cy = 63 + Math.sqrt(Math.max(0, 1 - (rCrown / 31) ** 2)) * 22 + (rng() - 0.5) * 5;
    }

    // Delicate smaller accent blossom sprigs tucked gracefully around the treehouses (leaving front-right camera spiral unobstructed!)
    if (i < 42) {
      const a = rng() * Math.PI * 2;
      const r = 10.2 + rng() * 4.5;
      cx = Math.cos(a) * r;
      cz = Math.sin(a) * r;
      cy = 28 + rng() * 14;
    }

    // Keep the sculpted Blender Treehouses sightline (pos [14, 22, 23] -> [0, 29, 0]) crystal-clear!
    if (cy < 42 && cx > -4 && cz > 4 && Math.hypot(cx - 11, cz - 17) < 12.5) {
      cy += 16.0;
    }

    // Wide dramatic sunlit cobalt-sky cathedral portal framing the Hero Triple Kanji Lantern (桜/花/春, 00:22!)
    const dPortal = Math.hypot(cx - 8.8, cz - 3.5);
    if (dPortal < 14.5 && cy > 48 && cy < 90) {
      const pushDir = Math.atan2(cz - 3.5, cx - 8.8);
      cx = 8.8 + Math.cos(pushDir) * 15.8;
      cz = 3.5 + Math.sin(pushDir) * 15.8;
    }
    if (cx > 0 && cx < 20 && cz > -12 && cz < 18 && cy > 50 && cy < 84) {
      cx += cx < 9.5 ? -11.5 : 11.5;
    }

    dummy.position.set(cx, cy, cz);
    dummy.rotation.set(rng() * Math.PI, rng() * Math.PI * 2, rng() * Math.PI);
    const sc = i < 42 ? (1.15 + rng() * 0.55) : (2.35 + rng() * 1.85);
    dummy.scale.setScalar(sc);
    dummy.updateMatrix();
    canopyTransforms.push(dummy.matrix.clone());
    canopyColors.push(canopyPalette[Math.floor(rng() * canopyPalette.length)]);
  }

  if (sharedTex?.sakuraSprig) {
    const giantCanopy = createSakuraCanopyInstanced(sharedTex.sakuraSprig, canopyTransforms, canopyColors, {
      castShadow: false,
    });
    group.add(giantCanopy.mesh);
  }

  // Hero Hanging Triple Kanji Lantern (桜 / 花 / 春) suspended in the sunlit upper canopy portal (00:20, 00:22!)
  const tripleLanternPivot = new THREE.Group();
  tripleLanternPivot.position.set(8.2, 65.5, 6.2);
  group.add(tripleLanternPivot);

  const cord = new THREE.Mesh(
    new THREE.CylinderGeometry(0.03, 0.03, 4.8, 6),
    new THREE.MeshBasicMaterial({ color: 0x181414 })
  );
  cord.position.y = -2.2;
  tripleLanternPivot.add(cord);

  const heroTripleChars = [
    { ch: '桜', top: '#e22112', mid: '#ff4824', em: '#ff3d16', y: -1.1 },
    { ch: '花', top: '#e22112', mid: '#ff4824', em: '#ff3d16', y: -2.35 },
    { ch: '春', top: '#f5e2b8', mid: '#fff5dc', em: '#ffd27a', y: -3.60 },
  ];
  const heroLGeo = new THREE.CylinderGeometry(0.46, 0.46, 1.05, 16);
  const capMat = new THREE.MeshStandardMaterial({ color: 0x141214, roughness: 0.5 });
  for (const htc of heroTripleChars) {
    const lm = new THREE.MeshStandardMaterial({
      map: createLanternTexture({ colorTop: htc.top, colorMid: htc.mid, kanji: htc.ch }),
      emissive: new THREE.Color(htc.em),
      emissiveIntensity: 1.2,
      roughness: 0.42,
    });
    emissiveMaterials.push({ mat: lm, day: 1.15, sunset: 2.0, night: 3.1 });
    const lMesh = new THREE.Mesh(heroLGeo, lm);
    lMesh.position.y = htc.y;
    tripleLanternPivot.add(lMesh);
    for (const dy of [-0.54, 0.54]) {
      const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.36, 0.08, 14), capMat);
      cap.position.y = htc.y + dy;
      tripleLanternPivot.add(cap);
    }
  }

  // =========================================================================
  // 5. 5 FLOATING WISTERIA & WATERFALL PAGODA ISLANDS + VOLUMETRIC SPRAY GEYSER & RAINBOW (00:02, 00:04!)
  // =========================================================================
  const waterfallShader = createWaterfallMaterial();
  const wisteriaTex = createWisteriaCurtainTexture();
  const wisteriaCurtainMat = new THREE.MeshStandardMaterial({
    map: wisteriaTex,
    alphaTest: 0.24,
    transparent: true,
    roughness: 0.65,
    side: THREE.DoubleSide,
  });

  const floatingSpecs = [
    { x: -50, y: 66, z: 108,  scale: 1.05, wfX: 2.0,  wfZ: -4.0, wfH: 67, tiers: 3 },
    { x: -74, y: 88, z: -42,  scale: 1.15, wfX: 5.0,  wfZ: 6.0,  wfH: 89, tiers: 3 },
    { x: 64,  y: 92, z: -16,  scale: 1.28, wfX: -6.0, wfZ: 7.0,  wfH: 93, tiers: 5 },
    { x: -24, y: 98, z: -124, scale: 0.96, wfX: 2.0,  wfZ: 4.0,  wfH: 99, tiers: 3 },
    { x: 82,  y: 74, z: 112,  scale: 0.95, wfX: -6.0, wfZ: -2.0, wfH: 75, tiers: 3 },
  ];

  const wisteriaCurtains = [];
  const wisteriaMats = [];
  const islandBlossomTransforms = [];
  const islandBlossomColors = [];
  const islandRockMats = [];
  const islandPag5Mats = [];
  const islandPag3Mats = [];

  for (const fi of floatingSpecs) {
    dummy.position.set(fi.x, fi.y, fi.z);
    dummy.rotation.set(0, 0, 0);
    dummy.scale.setScalar(fi.scale);
    dummy.updateMatrix();
    islandRockMats.push(dummy.matrix.clone());

    dummy.position.set(fi.x, fi.y + 1.4 * fi.scale, fi.z);
    dummy.rotation.set(0, 0, 0);
    dummy.scale.setScalar(0.88 * fi.scale);
    dummy.updateMatrix();
    if (fi.tiers === 5) islandPag5Mats.push(dummy.matrix.clone());
    else islandPag3Mats.push(dummy.matrix.clone());

    const rimR = 14.5 * fi.scale;
    for (let k = 0; k < 16; k++) {
      const a = (k / 16) * Math.PI * 2 + rng() * 0.25;
      dummy.position.set(
        fi.x + Math.cos(a) * rimR,
        fi.y + 3.2 * fi.scale + rng() * 2.5,
        fi.z + Math.sin(a) * rimR
      );
      dummy.rotation.set(rng() * 0.4, rng() * Math.PI * 2, rng() * 0.4);
      dummy.scale.setScalar((2.4 + rng() * 1.1) * fi.scale);
      dummy.updateMatrix();
      islandBlossomTransforms.push(dummy.matrix.clone());
      islandBlossomColors.push(canopyPalette[Math.floor(rng() * canopyPalette.length)]);
    }

    // Lush 2-tier draped lavender wisteria curtains around every floating island rim!
    const curtainCount = 20;
    for (let w = 0; w < curtainCount; w++) {
      const a = (w / curtainCount) * Math.PI * 2;
      const r = (15.6 + (w % 2) * 1.2 + rng() * 0.8) * fi.scale;
      const cw = (7.2 + rng() * 2.4) * fi.scale;
      const ch = (16.0 + rng() * 12.0) * fi.scale;
      const wx = fi.x + Math.cos(a) * r;
      const wy = fi.y - ch * 0.44 + 1.5;
      const wz = fi.z + Math.sin(a) * r;
      dummy.position.set(wx, wy, wz);
      dummy.scale.set(cw, ch, 1);
      dummy.lookAt(wx + Math.cos(a) * 10, wy, wz + Math.sin(a) * 10);
      dummy.updateMatrix();
      wisteriaMats.push(dummy.matrix.clone());
    }

    const wfWidth = 7.5 * fi.scale;
    const wfGeo = new THREE.CylinderGeometry(wfWidth * 0.42, wfWidth * 0.72, fi.wfH, 12, 1, true, -0.9, 1.8);
    const wfMesh = new THREE.Mesh(wfGeo, waterfallShader.mat);
    wfMesh.position.set(fi.x + fi.wfX, fi.y - fi.wfH * 0.5 + 1.0, fi.z + fi.wfZ);
    group.add(wfMesh);
  }

  if (assets.floatingIsland) {
    group.add(buildInstancedTemplate(assets.floatingIsland, islandRockMats, { castShadow: false, receiveShadow: true }));
  }
  if (assets.pagoda5 && islandPag5Mats.length > 0) {
    group.add(buildInstancedTemplate(assets.pagoda5, islandPag5Mats, { castShadow: false, receiveShadow: true }));
  }
  if (assets.pagoda3 && islandPag3Mats.length > 0) {
    group.add(buildInstancedTemplate(assets.pagoda3, islandPag3Mats, { castShadow: false, receiveShadow: true }));
  }
  if (wisteriaMats.length > 0) {
    const wInst = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), wisteriaCurtainMat, wisteriaMats.length);
    wisteriaMats.forEach((m, idx) => wInst.setMatrixAt(idx, m));
    wInst.instanceMatrix.needsUpdate = true;
    group.add(wInst);
    wisteriaCurtains.push(wInst);
  }
  if (sharedTex?.sakuraSprig && islandBlossomTransforms.length > 0) {
    const islCanopy = createSakuraCanopyInstanced(sharedTex.sakuraSprig, islandBlossomTransforms, islandBlossomColors);
    group.add(islCanopy.mesh);
  }

  // Southwest Waterfall Basin Dramatic Volumetric Billowing Mist & Spray Geyser (ZERO solid spheres — 00:04!)
  const wfSplashGroup = new THREE.Group();
  wfSplashGroup.position.set(-48, 0.2, 104);
  group.add(wfSplashGroup);

  const mistSpriteMat = new THREE.SpriteMaterial({
    map: sharedTex?.mistPuff || null,
    color: 0xffffff,
    transparent: true,
    opacity: 0.78,
    depthWrite: false,
  });
  const splashPuffs = [];
  for (let i = 0; i < 28; i++) {
    const a = (i / 28) * Math.PI * 2;
    const sp = new THREE.Sprite(mistSpriteMat);
    const isCoreJet = i < 10;
    const rad = isCoreJet ? rng() * 3.0 : 3.2 + rng() * 6.5;
    const baseY = isCoreJet ? (4.0 + rng() * 14.0) : (1.8 + rng() * 5.5);
    const baseScale = isCoreJet ? (6.5 + rng() * 5.0) : (8.0 + rng() * 6.0);
    sp.position.set(Math.cos(a) * rad, baseY, Math.sin(a) * rad);
    sp.scale.set(baseScale, baseScale * (isCoreJet ? 1.45 : 0.9), 1);
    wfSplashGroup.add(sp);
    splashPuffs.push({ mesh: sp, baseY, baseScale, isCoreJet, phase: rng() * Math.PI * 2 });
  }

  // Vivid Iridescent Rainbow Arc curving gracefully behind the mist plume (00:04!)
  const rainbowMat = createRainbowMaterial();
  const rbSegs = 36;
  const rbPositions = [];
  const rbUvs = [];
  const rbIndices = [];
  for (let i = 0; i <= rbSegs; i++) {
    const u = i / rbSegs;
    const ang = u * Math.PI;
    const ca = Math.cos(ang), sa = Math.sin(ang);
    rbPositions.push(ca * 16.0, sa * 16.0, 0, ca * 21.5, sa * 21.5, 0);
    rbUvs.push(u, 0, u, 1);
    if (i < rbSegs) {
      const k = i * 2;
      rbIndices.push(k, k + 1, k + 2, k + 1, k + 3, k + 2);
    }
  }
  const rainbowGeo = new THREE.BufferGeometry();
  rainbowGeo.setAttribute('position', new THREE.Float32BufferAttribute(rbPositions, 3));
  rainbowGeo.setAttribute('uv', new THREE.Float32BufferAttribute(rbUvs, 2));
  rainbowGeo.setIndex(rbIndices);
  const rainbowMesh = new THREE.Mesh(rainbowGeo, rainbowMat);
  rainbowMesh.position.set(-46, 1.5, 96);
  rainbowMesh.rotation.y = 0.45;
  group.add(rainbowMesh);

  // =========================================================================
  // 6. SWEEPING FLOCK OF 18 ARTICULATED FLAPPING RED-CROWNED CRANES (TANCHO, 00:24 & 00:26!)
  // =========================================================================
  const cranes = [];
  if (assets.crane) {
    for (let i = 0; i < 18; i++) {
      const craneObj = cloneAsset(assets.crane, { castShadow: false, receiveShadow: false });
      const leftWing = craneObj.getObjectByName('LeftWing');
      const rightWing = craneObj.getObjectByName('RightWing');
      craneObj.scale.setScalar(2.0 + (i % 4) * 0.38);
      group.add(craneObj);

      const isHeroGroup = i < 12;
      cranes.push({
        root: craneObj,
        leftWing,
        rightWing,
        radiusX: isHeroGroup ? (18 + (i % 4) * 7.5) : (38 + (i % 3) * 12),
        radiusZ: isHeroGroup ? (16 + ((i + 1) % 4) * 7.0) : (32 + (i % 3) * 10),
        height: isHeroGroup ? (83 + (i % 5) * 3.4) : (78 + (i % 4) * 4.8),
        speed: 0.24 + (i % 4) * 0.035,
        phase: isHeroGroup ? (0.30 + i * 0.25) : (i * 0.9),
        flapFreq: 4.5 + (i % 3) * 0.55,
      });
    }
  }

  function update(time) {
    waterfallShader.uniforms.uTime.value = time;
    smoke.uniforms.uTime.value = time;

    furinPivot.rotation.z = Math.sin(time * 2.2) * 0.14 + Math.sin(time * 4.7) * 0.04;
    furinPivot.rotation.x = Math.cos(time * 1.7) * 0.07;

    tripleLanternPivot.rotation.z = Math.sin(time * 1.35) * 0.07;
    tripleLanternPivot.rotation.x = Math.cos(time * 1.05) * 0.04;

    wisteriaCurtains.forEach((wc, idx) => {
      wc.rotation.z = Math.sin(time * 0.9 + idx) * 0.022;
    });

    for (const sp of splashPuffs) {
      const cycle = (time * (sp.isCoreJet ? 1.8 : 1.1) + sp.phase) % 1.0;
      const lift = sp.isCoreJet ? cycle * 6.5 : Math.sin(cycle * Math.PI) * 2.2;
      sp.mesh.position.y = sp.baseY + lift;
      const s = sp.baseScale * (0.75 + 0.45 * Math.sin(cycle * Math.PI));
      sp.mesh.scale.set(s, s * (sp.isCoreJet ? 1.45 : 0.9), 1);
    }

    for (const pk of pondKoi) {
      const ang = pk.phase + time * pk.speed;
      const x = pk.cx + Math.cos(ang) * pk.rx;
      const z = pk.cz + Math.sin(ang) * pk.rz;
      const nx = pk.cx + Math.cos(ang + 0.08) * pk.rx;
      const nz = pk.cz + Math.sin(ang + 0.08) * pk.rz;
      pk.mesh.position.set(x, -0.18, z);
      pk.mesh.lookAt(nx, -0.18, nz);
      pk.mesh.rotateY(Math.PI);
    }

    for (const c of cranes) {
      const ang = c.phase + time * c.speed;
      const x = Math.cos(ang) * c.radiusX - 4;
      const z = Math.sin(ang) * c.radiusZ - 8;
      const y = c.height + Math.sin(ang * 2.0 + c.phase) * 3.8;
      const nx = Math.cos(ang + 0.06) * c.radiusX - 4;
      const nz = Math.sin(ang + 0.06) * c.radiusZ - 8;
      const ny = c.height + Math.sin((ang + 0.06) * 2.0 + c.phase) * 3.8;

      c.root.position.set(x, y, z);
      c.root.lookAt(nx, ny, nz);
      c.root.rotateY(Math.PI);
      c.root.rotateZ(-0.24);

      const flap = Math.sin(time * c.flapFreq + c.phase * 3.0) * 0.52;
      if (c.leftWing) c.leftWing.rotation.z = flap;
      if (c.rightWing) c.rightWing.rotation.z = -flap;
    }
  }

  return { group, emissiveMaterials, teaLight, teaSunSpot, treeGlow, rainbowMesh, update };
}
