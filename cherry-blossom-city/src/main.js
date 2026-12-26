import * as THREE from 'three';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { GTAOPass } from 'three/examples/jsm/postprocessing/GTAOPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';
import { GLTFExporter } from 'three/examples/jsm/exporters/GLTFExporter.js';

import { loadAllModels } from './world/assets.js';
import { buildBackdrop } from './world/backdrop.js';
import { buildCityGrid } from './world/cityGrid.js';
import { buildTeahouseTreeAndSkyIslands } from './world/teahouseAndTree.js';
import { createSkyDome, createFallingPetals } from './shaders.js';
import { createSakuraSprigTexture, createMistPuffTexture } from './textures.js';
import { createCameraController, LANDMARKS, TOUR_DURATION } from './camera.js';
import { createAmbientAudio } from './audio.js';

// Time-of-Day Lighting & Atmospheric Presets (Exact 1:1 Vivid Sunlit Spring Day default!)
const TOD_PRESETS = {
  day: {
    zenith: '#0742bd',
    midSky: '#1c78eb',
    horizon: '#a6d9ff',
    sunTint: '#fff5dc',
    cloudLight: '#ffffff',
    cloudShadow: '#8bb4e6',
    fogColor: '#8dc4f5',
    fogDensity: 0.00028,
    sunDir: new THREE.Vector3(-0.42, 0.54, -0.73).normalize(),
    sunColor: '#fff6e4',
    sunIntensity: 3.9,
    hemiSky: '#98ceff',
    hemiGround: '#3d3024',
    hemiIntensity: 0.68,
    exposure: 1.03,
    nightFactor: 0.0,
    bloomStrength: 0.17,
    waterDeep: '#031d34',
    waterShallow: '#0a5875',
  },
  sunset: {
    zenith: '#1a2359',
    midSky: '#b84f5c',
    horizon: '#ffb570',
    sunTint: '#ffd28a',
    cloudLight: '#ffdcb8',
    cloudShadow: '#734a6b',
    fogColor: '#de9268',
    fogDensity: 0.00055,
    sunDir: new THREE.Vector3(-0.62, 0.22, -0.75).normalize(),
    sunColor: '#ffaa62',
    sunIntensity: 3.2,
    hemiSky: '#f59f7e',
    hemiGround: '#362222',
    hemiIntensity: 0.62,
    exposure: 0.99,
    nightFactor: 0.18,
    bloomStrength: 0.25,
    waterDeep: '#121a33',
    waterShallow: '#583852',
  },
  night: {
    zenith: '#040917',
    midSky: '#0b1836',
    horizon: '#182c50',
    sunTint: '#9ac2ff',
    cloudLight: '#334d7a',
    cloudShadow: '#0d1933',
    fogColor: '#0c1932',
    fogDensity: 0.00078,
    sunDir: new THREE.Vector3(0.32, 0.48, -0.82).normalize(),
    sunColor: '#8fb8f5',
    sunIntensity: 0.78,
    hemiSky: '#2a457a',
    hemiGround: '#0e0b10',
    hemiIntensity: 0.34,
    exposure: 0.96,
    nightFactor: 1.0,
    bloomStrength: 0.32,
    waterDeep: '#030e1c',
    waterShallow: '#082238',
  },
};

const QA_CAMERA_PRESETS = {
  hero:       { pos: [14, 88, 184],      target: [-4, 42, -32] },
  overview:   { pos: [8, 62, 168],       target: [-4, 28, -4] },
  waterfall:  { pos: [-16, 36, 146],     target: [-38, 10, 102] },
  canal:      { pos: [0.0, 4.4, 158],    target: [0, 7.2, 85] },
  koi:        { pos: [-0.2, 2.2, 138.2], target: [0, 4.6, 98] },
  torii:      { pos: [0.5, 5.2, 114],    target: [0, 4.6, 64] },
  teahouse:   { pos: [0.0, 4.5, 62],     target: [0, 4.2, 40] },
  tearoom:    { pos: [0.0, 3.12, 44.15], target: [0.06, 2.48, 42.1] },
  tearoom_w:  { pos: [0.0, 3.55, 46.2],  target: [0.0, 2.45, 38.0] },
  roots:      { pos: [-14, 7.2, 31.0],   target: [0, 17.0, 4] },
  treehouses: { pos: [14, 20.5, 24.0],   target: [0, 29.0, 0] },
  canopy:     { pos: [7.0, 58.8, 11.4],  target: [8.4, 62.6, 4.6] },
  cranes:     { pos: [18.0, 86.0, 48.0], target: [-16, 70.0, -95] },
  orbit:      { pos: [125, 68, -95],     target: [0, 24, 0] },
  closeup:    { pos: [0.0, 3.12, 44.15], target: [0.06, 2.48, 42.1] },
};

async function initApp() {
  const container = document.getElementById('canvas-root');
  const loaderEl = document.getElementById('loader');
  const loaderFill = document.getElementById('loader-fill');
  const loaderStatus = document.getElementById('loader-status');
  const fallbackEl = document.getElementById('webgl-fallback');

  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const isMobile = window.innerWidth < 768;

  // 1. WebGL2 Renderer with ACESFilmic Tone Mapping & Crisp Soft Shadows
  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({
      antialias: true,
      powerPreference: 'high-performance',
    });
  } catch (err) {
    console.error('[WebGL] Init failed:', err);
    loaderEl.classList.add('hidden');
    fallbackEl.hidden = false;
    return;
  }

  let currentQuality = 'balanced';
  const getMaxDpr = () => (currentQuality === 'ultra' ? 2.0 : isMobile ? 1.25 : 1.5);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, getMaxDpr()));
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = TOD_PRESETS.day.exposure;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  container.appendChild(renderer.domElement);

  renderer.domElement.addEventListener('webglcontextlost', (e) => {
    e.preventDefault();
    fallbackEl.hidden = false;
  });

  // 2. Scene, Camera, Volumetric Cumulus Sky Dome & PMREM Environment Map
  const scene = new THREE.Scene();
  scene.fog = new THREE.FogExp2(TOD_PRESETS.day.fogColor, TOD_PRESETS.day.fogDensity);

  const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.12, 1150);

  const sky = createSkyDome();
  scene.add(sky.mesh);

  const pmrem = new THREE.PMREMGenerator(renderer);
  pmrem.compileEquirectangularShader();
  const envScene = new THREE.Scene();
  const envSky = createSkyDome();
  envScene.add(envSky.mesh);
  let envRT = pmrem.fromScene(envScene, 0.04);
  scene.environment = envRT.texture;

  // 3. Cinema Lighting Rig (Crisp Directional Sun + Tight Hero Shadow Frustum + Warm Bounce!)
  const sunLight = new THREE.DirectionalLight(TOD_PRESETS.day.sunColor, TOD_PRESETS.day.sunIntensity);
  sunLight.position.copy(TOD_PRESETS.day.sunDir).multiplyScalar(210);
  sunLight.castShadow = true;
  sunLight.shadow.mapSize.set(2048, 2048);
  sunLight.shadow.camera.near = 20;
  sunLight.shadow.camera.far = 480;
  const d = 165;
  sunLight.shadow.camera.left = -d;
  sunLight.shadow.camera.right = d;
  sunLight.shadow.camera.top = d;
  sunLight.shadow.camera.bottom = -d;
  sunLight.shadow.bias = -0.00045;
  sunLight.shadow.normalBias = 0.04;
  scene.add(sunLight);

  const hemiLight = new THREE.HemisphereLight(
    TOD_PRESETS.day.hemiSky,
    TOD_PRESETS.day.hemiGround,
    TOD_PRESETS.day.hemiIntensity
  );
  scene.add(hemiLight);

  const rimLight = new THREE.DirectionalLight(0xffd6e6, 0.62);
  rimLight.position.set(85, 65, 130);
  scene.add(rimLight);

  // 4. Post-Processing Pipeline: RenderPass -> GTAO Ambient Occlusion (Ultra) -> Selective Bloom -> ACES Output!
  renderer.info.autoReset = false;
  let lastSceneCalls = 0;
  let lastSceneTris = 0;
  const resetInfoPass = {
    enabled: true,
    needsSwap: false,
    setSize: () => {},
    render: (r) => { r.info.reset(); },
  };
  const statsProbePass = {
    enabled: true,
    needsSwap: false,
    setSize: () => {},
    render: (r) => {
      lastSceneCalls = r.info.render.calls;
      lastSceneTris = r.info.render.triangles;
    },
  };

  const composer = new EffectComposer(renderer);
  composer.addPass(resetInfoPass);
  composer.addPass(new RenderPass(scene, camera));
  composer.addPass(statsProbePass);

  // Screen-Space Ground-Truth Ambient Occlusion (adds rich Cycles-grade shadow crevices in Ultra Cinema mode!)
  const gtaoPass = new GTAOPass(scene, camera, window.innerWidth, window.innerHeight);
  gtaoPass.output = GTAOPass.OUTPUT.Default;
  gtaoPass.updateGtaoMaterial({ radius: 1.35, distanceExponent: 1.6, thickness: 1.2, samples: 12, scale: 1.15 });
  gtaoPass.updatePdMaterial({ lumaPhi: 10, depthPhi: 2, normalPhi: 3, radius: 4, samples: 8 });
  gtaoPass.blendIntensity = 0.65;
  gtaoPass.enabled = false; // Enabled automatically in Ultra Cinema mode for Vega 8 speed in Balanced!
  composer.addPass(gtaoPass);

  const bloomPass = new UnrealBloomPass(
    new THREE.Vector2(window.innerWidth, window.innerHeight),
    TOD_PRESETS.day.bloomStrength,
    0.42,
    0.90
  );
  composer.addPass(bloomPass);
  composer.addPass(new OutputPass());

  // 5. Generate Shared High-Res Foliage & Mist Atlases + Load All 16 Sculpted UV-Mapped Blender GLBs
  if (loaderStatus) loaderStatus.textContent = 'Synthesizing 1024px sakura sprig & Kawara PBR textures…';
  const sharedTex = {
    sakuraSprig: createSakuraSprigTexture(),
    mistPuff: createMistPuffTexture(),
  };

  const assets = await loadAllModels((progress, key) => {
    if (loaderFill) loaderFill.style.width = `${Math.round(14 + progress * 72)}%`;
    if (loaderStatus) loaderStatus.textContent = `Loading sculpted 3D asset: ${key}…`;
  });

  if (loaderStatus) loaderStatus.textContent = 'Assembling 8-zone mirror-reflective Cherry Blossom City…';
  if (loaderFill) loaderFill.style.width = '94%';

  // 6. Build the Complete 360-degree World!
  const backdrop = buildBackdrop(scene, assets, sharedTex);
  const city = buildCityGrid(scene, assets, sharedTex);
  const heroZones = buildTeahouseTreeAndSkyIslands(scene, assets, sharedTex);
  const fallingPetals = createFallingPetals(2600);
  scene.add(fallingPetals.mesh);

  // Skip tiny falling petals during the planar water mirror pass for ultra-clean reflections & speed!
  const origWaterBeforeRender = city.water.mesh.onBeforeRender;
  city.water.mesh.onBeforeRender = function (r, s, c, g, m, grp) {
    fallingPetals.mesh.visible = false;
    origWaterBeforeRender.call(this, r, s, c, g, m, grp);
    fallingPetals.mesh.visible = true;
  };

  const allEmissives = [...city.emissiveMaterials, ...heroZones.emissiveMaterials];

  // 7. Time-of-Day Switcher (Day / Golden Sunset / Lantern Night)
  let currentTod = 'day';
  function applyTimeOfDay(todKey) {
    const p = TOD_PRESETS[todKey] || TOD_PRESETS.day;
    currentTod = todKey;

    sky.uniforms.uZenith.value.set(p.zenith);
    sky.uniforms.uMidSky.value.set(p.midSky);
    sky.uniforms.uHorizon.value.set(p.horizon);
    sky.uniforms.uSunTint.value.set(p.sunTint);
    sky.uniforms.uCloudLight.value.set(p.cloudLight);
    sky.uniforms.uCloudShadow.value.set(p.cloudShadow);
    sky.uniforms.uSunDir.value.copy(p.sunDir);
    sky.uniforms.uNightFactor.value = p.nightFactor;

    envSky.uniforms.uZenith.value.set(p.zenith);
    envSky.uniforms.uMidSky.value.set(p.midSky);
    envSky.uniforms.uHorizon.value.set(p.horizon);
    envSky.uniforms.uSunTint.value.set(p.sunTint);
    envSky.uniforms.uCloudLight.value.set(p.cloudLight);
    envSky.uniforms.uCloudShadow.value.set(p.cloudShadow);
    envSky.uniforms.uSunDir.value.copy(p.sunDir);
    envSky.uniforms.uNightFactor.value = p.nightFactor;
    if (envRT) envRT.dispose();
    envRT = pmrem.fromScene(envScene, 0.04);
    scene.environment = envRT.texture;

    scene.fog.color.set(p.fogColor);
    scene.fog.density = p.fogDensity;

    sunLight.color.set(p.sunColor);
    sunLight.intensity = p.sunIntensity;
    sunLight.position.copy(p.sunDir).multiplyScalar(210);

    hemiLight.color.set(p.hemiSky);
    hemiLight.groundColor.set(p.hemiGround);
    hemiLight.intensity = p.hemiIntensity;

    renderer.toneMappingExposure = p.exposure;
    bloomPass.strength = p.bloomStrength;

    city.waterUniforms.uDeep.value.set(p.waterDeep);
    city.waterUniforms.uShallow.value.set(p.waterShallow);
    city.waterUniforms.uSunDir.value.copy(p.sunDir);
    city.waterUniforms.uSunColor.value.set(p.sunColor);
    city.waterUniforms.uNightFactor.value = p.nightFactor;

    heroZones.rainbowMesh.visible = todKey !== 'night';
    heroZones.treeGlow.intensity = todKey === 'night' ? 95 : todKey === 'sunset' ? 68 : 48;
    heroZones.teaLight.intensity = todKey === 'night' ? 6.5 : 3.8;
    heroZones.teaSunSpot.intensity = todKey === 'night' ? 6 : todKey === 'sunset' ? 52 : 62;

    for (const item of allEmissives) {
      item.mat.emissiveIntensity = item[todKey] ?? item.day;
    }

    document.querySelectorAll('[data-tod]').forEach((btn) => {
      btn.classList.toggle('active', btn.dataset.tod === todKey);
    });
  }

  // 8. Quality Preset Switcher (Balanced for Vega 8 vs Ultra Cinema with GTAO + 1024px Planar Mirror + 4096px Shadows!)
  function applyQuality(mode) {
    currentQuality = mode;
    const isUltra = mode === 'ultra';
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, getMaxDpr()));
    renderer.setSize(window.innerWidth, window.innerHeight);
    composer.setSize(window.innerWidth, window.innerHeight);
    gtaoPass.enabled = isUltra;
    city.water.setResolution(isUltra ? 1024 : 512);

    const shadowRes = isUltra ? 4096 : 2048;
    if (sunLight.shadow.mapSize.width !== shadowRes) {
      sunLight.shadow.mapSize.set(shadowRes, shadowRes);
      if (sunLight.shadow.map) {
        sunLight.shadow.map.dispose();
        sunLight.shadow.map = null;
      }
    }
    fallingPetals.setQuality(mode);
    document.querySelectorAll('[data-quality]').forEach((btn) => {
      btn.classList.toggle('active', btn.dataset.quality === mode);
    });
  }

  // 9. Camera Controller, Ambient Audio & HUD Wiring
  const zoneLabelEl = document.getElementById('hud-zone-label');
  const playBtn = document.getElementById('btn-play');
  const scrubber = document.getElementById('tour-scrubber');
  const tourTimeEl = document.getElementById('tour-time');
  const tourBar = document.getElementById('tour-bar');
  const statsEl = document.getElementById('hud-stats');
  const hudEl = document.getElementById('hud');
  const showHudBtn = document.getElementById('btn-show-hud');

  const camCtrl = createCameraController(camera, renderer.domElement, (st) => {
    document.querySelectorAll('[data-mode]').forEach((b) => {
      b.classList.toggle('active', b.dataset.mode === st.mode);
    });
    if (playBtn) playBtn.textContent = st.playing ? 'Pause' : 'Play';
    if (tourBar) tourBar.style.opacity = st.mode === 'tour' ? '1' : '0.62';
  });

  const audio = createAmbientAudio();

  document.querySelectorAll('[data-mode]').forEach((btn) => {
    btn.addEventListener('click', () => camCtrl.setMode(btn.dataset.mode));
  });
  document.querySelectorAll('[data-tod]').forEach((btn) => {
    btn.addEventListener('click', () => applyTimeOfDay(btn.dataset.tod));
  });
  document.querySelectorAll('[data-quality]').forEach((btn) => {
    btn.addEventListener('click', () => applyQuality(btn.dataset.quality));
  });
  document.querySelectorAll('[data-landmark]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const idx = Number(btn.dataset.landmark);
      camCtrl.jumpToLandmark(idx);
      document.querySelectorAll('[data-landmark]').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
    });
  });

  playBtn?.addEventListener('click', () => {
    if (camCtrl.state.mode !== 'tour') camCtrl.setMode('tour');
    camCtrl.setPlaying(!camCtrl.state.playing);
  });

  scrubber?.addEventListener('input', (e) => {
    if (camCtrl.state.mode !== 'tour') camCtrl.setMode('tour');
    camCtrl.setTourT(Number(e.target.value) / 1000);
  });

  const audioBtn = document.getElementById('btn-audio');
  const audioLabel = document.getElementById('audio-label');
  const toggleAudioUI = () => {
    const on = audio.toggle();
    audioBtn?.setAttribute('aria-pressed', String(on));
    if (audioLabel) audioLabel.textContent = on ? 'Audio On' : 'Audio Off';
  };
  audioBtn?.addEventListener('click', toggleAudioUI);

  const setHudHidden = (hidden, hideRestorePill = false) => {
    hudEl?.classList.toggle('hud-hidden', hidden);
    if (showHudBtn) showHudBtn.hidden = !hidden || hideRestorePill;
  };
  document.getElementById('btn-hide-hud')?.addEventListener('click', () => setHudHidden(true));
  showHudBtn?.addEventListener('click', () => setHudHidden(false));

  // On-Demand Full 3D Scene .glb Exporter
  const exportBtn = document.getElementById('btn-export');
  exportBtn?.addEventListener('click', () => {
    exportBtn.textContent = 'Exporting…';
    exportBtn.disabled = true;
    const exporter = new GLTFExporter();
    exporter.parse(
      [backdrop.group, city.group, heroZones.group],
      (result) => {
        const blob = new Blob([result], { type: 'model/gltf-binary' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'cherry-blossom-city-world.glb';
        a.click();
        setTimeout(() => URL.revokeObjectURL(url), 5000);
        exportBtn.textContent = 'Export .glb';
        exportBtn.disabled = false;
      },
      (err) => {
        console.error('[Export GLB]', err);
        exportBtn.textContent = 'Export Failed';
        setTimeout(() => {
          exportBtn.textContent = 'Export .glb';
          exportBtn.disabled = false;
        }, 2000);
      },
      { binary: true }
    );
  });

  window.addEventListener('keydown', (e) => {
    if (e.target && (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA')) return;
    if (e.code === 'KeyH') {
      setHudHidden(!hudEl?.classList.contains('hud-hidden'));
    } else if (e.code === 'Space') {
      e.preventDefault();
      if (camCtrl.state.mode !== 'tour') camCtrl.setMode('tour');
      camCtrl.setPlaying(!camCtrl.state.playing);
    } else if (e.code === 'KeyM') {
      toggleAudioUI();
    } else if (e.key >= '1' && e.key <= '9') {
      const idx = Number(e.key) - 1;
      if (idx < LANDMARKS.length) {
        camCtrl.jumpToLandmark(idx);
        document.querySelectorAll('[data-landmark]').forEach((b, bi) => {
          b.classList.toggle('active', bi === idx);
        });
      }
    }
  });

  // 10. Animation Loop with Hidden-Tab Pause & Accurate Telemetry
  let sceneReady = false;
  let pausedByTab = false;
  let pausedByDebug = false;
  let simTime = 4.2;
  let lastFrameMs = performance.now();
  let fpsAccum = 0;
  let fpsFrames = 0;
  let currentFps = 60;

  document.addEventListener('visibilitychange', () => {
    pausedByTab = document.hidden;
    if (!pausedByTab) lastFrameMs = performance.now();
  });

  window.addEventListener('resize', () => {
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, getMaxDpr()));
    renderer.setSize(window.innerWidth, window.innerHeight);
    composer.setSize(window.innerWidth, window.innerHeight);
  });

  const fmtSec = (sec) => {
    const s = Math.floor(sec) % 60;
    return `00:${String(s).padStart(2, '0')}`;
  };

  function renderOneFrame(dt) {
    if (!reducedMotion && dt > 0) simTime += dt;
    sky.uniforms.uTime.value = simTime;
    camCtrl.update(dt, reducedMotion);
    backdrop.update(simTime);
    city.update(simTime);
    heroZones.update(simTime);
    fallingPetals.update(simTime, camera.position);
    composer.render();
  }

  function animate(now) {
    requestAnimationFrame(animate);
    if (pausedByTab || pausedByDebug) return;

    const dt = Math.min(0.05, (now - lastFrameMs) / 1000);
    lastFrameMs = now;

    renderOneFrame(dt);

    fpsAccum += dt;
    fpsFrames += 1;
    if (fpsAccum >= 0.35) {
      currentFps = Math.round(fpsFrames / fpsAccum);
      if (statsEl) {
        statsEl.textContent = `${currentFps} FPS · ${lastSceneCalls} draws`;
      }
      if (zoneLabelEl) zoneLabelEl.textContent = camCtrl.state.zoneName;
      if (scrubber && camCtrl.state.mode === 'tour') {
        scrubber.value = String(Math.round(camCtrl.state.tourT * 1000));
      }
      if (tourTimeEl) {
        tourTimeEl.textContent = `${fmtSec(camCtrl.state.tourT * TOUR_DURATION)} / 00:30`;
      }
      fpsAccum = 0;
      fpsFrames = 0;
    }
  }

  window.__SCENE_DEBUG__ = {
    getViews: () => Object.keys(QA_CAMERA_PRESETS),
    setPaused: (v) => {
      pausedByDebug = Boolean(v);
      return pausedByDebug;
    },
    setQuality: (mode) => {
      applyQuality(mode);
      renderOneFrame(0.0);
      return currentQuality;
    },
    setView: (name) => {
      const p = QA_CAMERA_PRESETS[name] || QA_CAMERA_PRESETS.hero;
      camCtrl.setRawPose(p.pos, p.target);
      renderOneFrame(0.0);
      return true;
    },
    setTimeOfDay: (tod) => {
      applyTimeOfDay(tod);
      renderOneFrame(0.0);
      return true;
    },
    setHudHidden: (hidden, hidePill = false) => {
      setHudHidden(hidden, hidePill);
      return true;
    },
    setSimTime: (t) => {
      simTime = t;
      renderOneFrame(0.0);
      return true;
    },
    getStats: () => ({
      ready: sceneReady,
      calls: lastSceneCalls,
      triangles: lastSceneTris,
      geometries: renderer.info.memory.geometries,
      textures: renderer.info.memory.textures,
      fps: currentFps,
      tod: currentTod,
      quality: currentQuality,
    }),
  };

  applyTimeOfDay('day');
  applyQuality('balanced');
  renderOneFrame(0.016);
  sceneReady = true;

  if (loaderFill) loaderFill.style.width = '100%';
  setTimeout(() => loaderEl?.classList.add('hidden'), 180);

  requestAnimationFrame(animate);
}

initApp();
