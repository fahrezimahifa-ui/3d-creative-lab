import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { createKawaraRoofTextures, createMatchaFoamTexture } from '../textures.js';

const MODEL_MANIFEST = {
  giantTree: './models/giant_sakura_tree.glb',
  floatingIsland: './models/floating_island.glb',
  sakuraCluster: './models/sakura_cluster.glb',
  stoneToro: './models/stone_toro.glb',
  pagoda5: './models/pagoda_5tier.glb',
  pagoda3: './models/pagoda_3tier.glb',
  teahouse: './models/teahouse_pavilion.glb',
  treehouseUnit: './models/treehouse_unit.glb',
  torii: './models/torii_gate.glb',
  bridge: './models/arched_bridge.glb',
  machiya: './models/machiya_variants.glb',
  teaSet: './models/tea_ceremony_set.glb',
  koi: './models/koi_fish.glb',
  crane: './models/japanese_crane.glb',
  boat: './models/canal_boat.glb',
  futuristic: './models/futuristic_assets.glb',
};

export async function loadAllModels(onProgress) {
  const loader = new GLTFLoader();
  const entries = Object.entries(MODEL_MANIFEST);
  const assets = {};
  let loaded = 0;

  // Shared high-res Japanese Kawara roof tile PBR triplets + frothy ceremonial matcha texture
  const indigoKawara = createKawaraRoofTextures({ baseRGB: [12, 26, 72], highlightRGB: [42, 74, 148] });
  const tealKawara = createKawaraRoofTextures({ baseRGB: [12, 78, 86], highlightRGB: [38, 134, 142] });
  const matchaTex = createMatchaFoamTexture();

  await Promise.all(
    entries.map(async ([key, url]) => {
      try {
        const gltf = await loader.loadAsync(url);
        gltf.scene.traverse((child) => {
          if (child.isMesh) {
            child.castShadow = true;
            child.receiveShadow = true;
            const mats = Array.isArray(child.material) ? child.material : [child.material];
            mats.forEach((m) => {
              if (!m) return;
              if ('envMapIntensity' in m) m.envMapIntensity = 1.15;
              const nm = (m.name || '').toLowerCase();
              // Inject real scalloped Kawara ceramic roof tile PBR onto all indigo & teal Japanese roofs!
              if (nm.includes('indigoroof') || nm.includes('pagodaroof') || nm.includes('boatcanopy')) {
                if (key === 'pagoda3') {
                  m.map = tealKawara.map;
                  m.bumpMap = tealKawara.bumpMap;
                  m.roughnessMap = tealKawara.roughnessMap;
                } else {
                  m.map = indigoKawara.map;
                  m.bumpMap = indigoKawara.bumpMap;
                  m.roughnessMap = indigoKawara.roughnessMap;
                }
                m.color.set('#ffffff');
                m.bumpScale = 0.14;
                m.roughness = 0.42;
                m.needsUpdate = true;
              } else if (nm.includes('tealroof')) {
                m.map = tealKawara.map;
                m.bumpMap = tealKawara.bumpMap;
                m.roughnessMap = tealKawara.roughnessMap;
                m.color.set('#ffffff');
                m.bumpScale = 0.14;
                m.roughness = 0.36;
                m.needsUpdate = true;
              } else if (nm.includes('matchafoam')) {
                m.map = matchaTex;
                m.color.set('#ffffff');
                m.roughness = 0.38;
                m.needsUpdate = true;
              }
            });
          }
        });
        assets[key] = gltf.scene;
      } catch (err) {
        console.error(`[Assets] Failed to load ${url}:`, err);
        assets[key] = new THREE.Group();
      } finally {
        loaded += 1;
        if (onProgress) onProgress(loaded / entries.length, key);
      }
    })
  );

  return assets;
}

/**
 * Helper to clone a loaded GLB asset cleanly and tune shadow flags
 */
export function cloneAsset(root, { castShadow = true, receiveShadow = true } = {}) {
  const copy = root.clone(true);
  copy.traverse((child) => {
    if (child.isMesh) {
      child.castShadow = castShadow;
      child.receiveShadow = receiveShadow;
    }
  });
  return copy;
}

/**
 * Extract all child meshes (with local transforms baked relative to a named node)
 * so we can build multi-material InstancedMesh groups for hundreds of machiya or blossoms
 * with ultra-low draw calls!
 */
export function buildInstancedTemplate(sourceObj, transforms, { castShadow = false, receiveShadow = true, colors = null } = {}) {
  const group = new THREE.Group();
  if (!sourceObj || transforms.length === 0) return group;

  sourceObj.updateMatrixWorld(true);
  const invRoot = sourceObj.matrixWorld.clone().invert();
  const meshDefs = [];

  sourceObj.traverse((child) => {
    if (child.isMesh && child.geometry) {
      const localMat = invRoot.clone().multiply(child.matrixWorld);
      meshDefs.push({
        geo: child.geometry,
        mat: child.material,
        localMat,
      });
    }
  });

  const tempMat = new THREE.Matrix4();
  for (const def of meshDefs) {
    const inst = new THREE.InstancedMesh(def.geo, def.mat, transforms.length);
    inst.castShadow = castShadow;
    inst.receiveShadow = receiveShadow;
    for (let i = 0; i < transforms.length; i++) {
      tempMat.multiplyMatrices(transforms[i], def.localMat);
      inst.setMatrixAt(i, tempMat);
      if (colors && colors[i]) {
        inst.setColorAt(i, colors[i]);
      }
    }
    inst.instanceMatrix.needsUpdate = true;
    if (inst.instanceColor) inst.instanceColor.needsUpdate = true;
    group.add(inst);
  }
  return group;
}
