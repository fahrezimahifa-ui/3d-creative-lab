import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';

export const TOUR_DURATION = 30.0; // Exact 30.0-second seamless loop matching reference video!

/**
 * 9 Instant Landmark Teleport Bookmarks (Keys 1-9 & HUD Bar)
 */
export const LANDMARKS = [
  {
    name: 'Skyline & Mount Fuji',
    tourT: 0.04,
    pos: [14, 88, 184],
    target: [-4, 42, -32],
  },
  {
    name: 'Waterfall Rainbow Basin',
    tourT: 0.13,
    pos: [-16, 36, 146],
    target: [-38, 10, 102],
  },
  {
    name: 'Main Canal & Jumping Koi',
    tourT: 0.25,
    pos: [-0.2, 3.0, 141],
    target: [0, 5.2, 104],
  },
  {
    name: 'Torii Corridor & Lanterns',
    tourT: 0.33,
    pos: [0.5, 5.4, 118],
    target: [0, 4.8, 72],
  },
  {
    name: 'Teahouse & Monorail',
    tourT: 0.40,
    pos: [0, 4.8, 63],
    target: [0, 4.5, 40],
  },
  {
    name: 'Tea Room — Kintsugi Set',
    tourT: 0.47,
    pos: [0.0, 3.12, 44.15],
    target: [0.06, 2.50, 42.15],
  },
  {
    name: 'Inner Koi Pond & Roots',
    tourT: 0.54,
    pos: [-14, 6.8, 34],
    target: [0, 14, 6],
  },
  {
    name: 'Giant Treehouses & Canopy',
    tourT: 0.62,
    pos: [14, 20.5, 24.0],
    target: [0, 29.0, 0],
  },
  {
    name: 'Cranes & Mount Fuji Sky',
    tourT: 0.81,
    pos: [16, 86, 48],
    target: [-14, 72, -95],
  },
];

/**
 * Closed 30-second Catmull-Rom Tour Spline mirroring every camera beat of the reference video:
 * 00:00-00:04 Establishing skyline & waterfall rainbow ->
 * 00:06-00:10 Canal bridge, jumping koi & torii corridor ->
 * 00:12-00:14 Teahouse exterior, monorail & interior Kintsugi tea ceremony close-up ->
 * 00:16-00:22 Rear koi pond, giant tree roots, glowing treehouses & sunlit sakura canopy portal ->
 * 00:24-00:30 Soaring red-crowned cranes, Mount Fuji & seamless loop back to skyline!
 */
const TOUR_POS_POINTS = [
  new THREE.Vector3(14, 88, 184),       // 00:00 Aerial Skyline (full Mount Fuji summit!)
  new THREE.Vector3(8, 62, 168),        // 00:02 Descending over canal & floating island
  new THREE.Vector3(-18, 34, 144),      // 00:04 Waterfall Rainbow Basin & 5-tier Pagoda
  new THREE.Vector3(0.0, 4.4, 158),     // 00:06 Low canal approach before Front Red Bridge
  new THREE.Vector3(-0.3, 2.6, 137),    // 00:08 Right beside Leaping Koi & Torii Gate
  new THREE.Vector3(0.5, 5.2, 114),     // 00:10 Gliding under Torii Shimenawa & Kanji Banners
  new THREE.Vector3(0.0, 4.6, 62),      // 00:12 Waterfront Teahouse + Monorail gliding right
  new THREE.Vector3(0.0, 3.12, 44.15),  // 00:14 Inside Teahouse over Kintsugi Matcha Bowl
  new THREE.Vector3(-2.5, 3.3, 38.2),   // 00:15 Exiting open rear veranda over Inner Koi Pond
  new THREE.Vector3(-14, 7.2, 31.0),    // 00:16 Giant Tree Roots, Stone Toro & Red Bridge
  new THREE.Vector3(14, 20.5, 24.0),    // 00:18 Spiraling up under glowing circular Treehouses
  new THREE.Vector3(7.0, 58.8, 11.4),   // 00:20 Ascending through Sakura Canopy & Triple Lantern
  new THREE.Vector3(10.5, 76.0, 26.0),  // 00:22 Breaking above the blossom crown
  new THREE.Vector3(18.0, 86.0, 48.0),  // 00:24 Soaring among Red-Crowned Cranes & Mount Fuji
  new THREE.Vector3(24.0, 96.0, 112.0), // 00:27 Sweeping back to grand aerial panorama
];

const TOUR_LOOK_POINTS = [
  new THREE.Vector3(0, 28, -22),        // 00:00
  new THREE.Vector3(-4, 22, 12),        // 00:02
  new THREE.Vector3(-34, 10, 98),       // 00:04
  new THREE.Vector3(0, 7.2, 85),        // 00:06
  new THREE.Vector3(0, 5.4, 96),        // 00:08
  new THREE.Vector3(0, 4.6, 64),        // 00:10
  new THREE.Vector3(0, 4.2, 40),        // 00:12
  new THREE.Vector3(0.06, 2.48, 42.1),  // 00:14
  new THREE.Vector3(-4, 7.5, 12),       // 00:15
  new THREE.Vector3(0, 17.0, 4),        // 00:16
  new THREE.Vector3(0, 34.0, 0),        // 00:18
  new THREE.Vector3(8.0, 62.5, 5.4),    // 00:20
  new THREE.Vector3(-8, 74.0, -45),     // 00:22
  new THREE.Vector3(-16, 70.0, -95),    // 00:24
  new THREE.Vector3(0, 36.0, -20),      // 00:27
];

export function createCameraController(camera, domElement, onStateChange) {
  const posCurve = new THREE.CatmullRomCurve3(TOUR_POS_POINTS, true, 'centripetal', 0.5);
  const lookCurve = new THREE.CatmullRomCurve3(TOUR_LOOK_POINTS, true, 'centripetal', 0.5);

  const controls = new OrbitControls(camera, domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.06;
  controls.maxDistance = 320;
  controls.minDistance = 0.8;
  controls.maxPolarAngle = Math.PI * 0.495;
  controls.enabled = false;

  const state = {
    mode: 'tour', // 'tour' | 'fly' | 'orbit'
    playing: true,
    tourT: 0.0,
    zoneName: LANDMARKS[0].name,
  };

  // Free-Fly Euler & Keyboard state
  const euler = new THREE.Euler(0, 0, 0, 'YXZ');
  const keys = new Set();
  let isDragging = false;
  let lastMouseX = 0;
  let lastMouseY = 0;

  // Smooth teleport transition target
  let transition = null;

  function syncEulerFromCamera() {
    euler.setFromQuaternion(camera.quaternion, 'YXZ');
  }

  function setMode(newMode) {
    state.mode = newMode;
    transition = null;
    if (newMode === 'orbit') {
      controls.enabled = true;
      const forward = new THREE.Vector3(0, 0, -1).applyQuaternion(camera.quaternion);
      controls.target.copy(camera.position).addScaledVector(forward, 18);
      controls.update();
    } else {
      controls.enabled = false;
      syncEulerFromCamera();
    }
    if (onStateChange) onStateChange(state);
  }

  function setPlaying(val) {
    state.playing = Boolean(val);
    if (onStateChange) onStateChange(state);
  }

  function setTourT(tNorm) {
    state.tourT = ((tNorm % 1) + 1) % 1;
    if (state.mode === 'tour') {
      applyTourPose(state.tourT);
    }
  }

  function applyTourPose(t) {
    const p = posCurve.getPointAt(t);
    const l = lookCurve.getPointAt(t);
    camera.position.copy(p);
    camera.lookAt(l);
    syncEulerFromCamera();
  }

  function jumpToLandmark(index, immediate = false) {
    const lm = LANDMARKS[index];
    if (!lm) return;
    state.zoneName = lm.name;
    const targetPos = new THREE.Vector3(...lm.pos);
    const targetLook = new THREE.Vector3(...lm.target);

    if (immediate) {
      transition = null;
      camera.position.copy(targetPos);
      camera.lookAt(targetLook);
      syncEulerFromCamera();
      controls.target.copy(targetLook);
      controls.update();
      if (onStateChange) onStateChange(state);
      return;
    }

    // Switch smoothly to Orbit/Inspect on landmark jump so user can immediately explore the spot!
    state.mode = 'orbit';
    controls.enabled = true;
    transition = {
      startPos: camera.position.clone(),
      endPos: targetPos,
      startTarget: controls.target.clone(),
      endTarget: targetLook,
      elapsed: 0,
      duration: 0.9,
    };
    if (onStateChange) onStateChange(state);
  }

  function setRawPose(posArr, targetArr) {
    transition = null;
    state.playing = false;
    state.mode = 'orbit';
    controls.enabled = true;
    camera.position.set(...posArr);
    controls.target.set(...targetArr);
    camera.lookAt(...targetArr);
    controls.update();
    syncEulerFromCamera();
  }

  // Pointer drag for Free-Fly look (and auto-break out of Tour on mouse drag!)
  domElement.addEventListener('pointerdown', (e) => {
    if (e.button !== 0) return;
    isDragging = true;
    lastMouseX = e.clientX;
    lastMouseY = e.clientY;
    domElement.classList.add('dragging');
    if (state.mode === 'tour') {
      setMode('fly');
    }
  });

  window.addEventListener('pointerup', () => {
    isDragging = false;
    domElement.classList.remove('dragging');
  });

  window.addEventListener('pointermove', (e) => {
    if (!isDragging || state.mode !== 'fly') return;
    const dx = e.clientX - lastMouseX;
    const dy = e.clientY - lastMouseY;
    lastMouseX = e.clientX;
    lastMouseY = e.clientY;
    euler.y -= dx * 0.0032;
    euler.x = THREE.MathUtils.clamp(euler.x - dy * 0.0032, -Math.PI * 0.48, Math.PI * 0.48);
    camera.quaternion.setFromEuler(euler);
  });

  // Mouse wheel smoothly nudges forward/back in Free-Fly
  domElement.addEventListener('wheel', (e) => {
    if (state.mode === 'fly') {
      const forward = new THREE.Vector3(0, 0, -1).applyQuaternion(camera.quaternion);
      camera.position.addScaledVector(forward, -Math.sign(e.deltaY) * 2.8);
    }
  }, { passive: true });

  // Keyboard WASD + Q/E Free-Fly movement
  const moveKeys = new Set(['KeyW', 'KeyA', 'KeyS', 'KeyD', 'KeyQ', 'KeyE', 'ShiftLeft', 'ShiftRight', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight']);
  window.addEventListener('keydown', (e) => {
    if (e.target && (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA')) return;
    if (moveKeys.has(e.code)) {
      keys.add(e.code);
      if (state.mode === 'tour' && e.code !== 'ShiftLeft' && e.code !== 'ShiftRight') {
        setMode('fly');
      }
    }
  });
  window.addEventListener('keyup', (e) => {
    keys.delete(e.code);
  });

  // Determine active zone name based on tour timeline or position
  function resolveZoneName() {
    if (state.mode === 'tour') {
      const t = state.tourT;
      if (t < 0.09) return 'Skyline & Mount Fuji';
      if (t < 0.17) return 'Waterfall Rainbow Basin';
      if (t < 0.29) return 'Main Canal & Jumping Koi';
      if (t < 0.37) return 'Torii Corridor & Lanterns';
      if (t < 0.44) return 'Teahouse & Monorail';
      if (t < 0.51) return 'Tea Room — Kintsugi Set';
      if (t < 0.58) return 'Inner Koi Pond & Roots';
      if (t < 0.74) return 'Giant Treehouses & Canopy';
      return 'Cranes & Mount Fuji Sky';
    }
    // Spatial proximity in Free-Fly / Orbit
    const p = camera.position;
    if (Math.abs(p.x) < 7 && p.z > 36 && p.z < 48 && p.y < 6.5) return 'Tea Room — Kintsugi Set';
    if (p.y > 70) return 'Cranes & Mount Fuji Sky';
    if (Math.hypot(p.x, p.z) < 35 && p.y > 14) return 'Giant Treehouses & Canopy';
    if (Math.hypot(p.x + 48, p.z - 104) < 36) return 'Waterfall Rainbow Basin';
    if (Math.abs(p.x) < 16 && p.z > 65 && p.z < 140) return 'Torii Corridor & Lanterns';
    if (Math.abs(p.x) < 16 && p.z >= 140) return 'Main Canal & Jumping Koi';
    return 'Cherry Blossom City';
  }

  function update(dt, reducedMotion = false) {
    if (transition) {
      transition.elapsed += dt;
      const u = Math.min(1, transition.elapsed / transition.duration);
      const ease = 1 - Math.pow(1 - u, 3);
      camera.position.lerpVectors(transition.startPos, transition.endPos, ease);
      controls.target.lerpVectors(transition.startTarget, transition.endTarget, ease);
      controls.update();
      if (u >= 1) transition = null;
    } else if (state.mode === 'tour') {
      if (state.playing && !reducedMotion) {
        state.tourT = (state.tourT + dt / TOUR_DURATION) % 1.0;
      }
      applyTourPose(state.tourT);
    } else if (state.mode === 'fly') {
      const boost = (keys.has('ShiftLeft') || keys.has('ShiftRight')) ? 3.2 : 1.0;
      // Adaptive slower precision movement when inside the intimate Teahouse!
      const inTeahouse = Math.abs(camera.position.x) < 8 && camera.position.z > 36 && camera.position.z < 48 && camera.position.y < 6.5;
      const speed = (inTeahouse ? 4.5 : 26.0) * boost * dt;

      const forward = new THREE.Vector3(0, 0, -1).applyQuaternion(camera.quaternion);
      const right = new THREE.Vector3(1, 0, 0).applyQuaternion(camera.quaternion);

      if (keys.has('KeyW') || keys.has('ArrowUp')) camera.position.addScaledVector(forward, speed);
      if (keys.has('KeyS') || keys.has('ArrowDown')) camera.position.addScaledVector(forward, -speed);
      if (keys.has('KeyD') || keys.has('ArrowRight')) camera.position.addScaledVector(right, speed);
      if (keys.has('KeyA') || keys.has('ArrowLeft')) camera.position.addScaledVector(right, -speed);
      if (keys.has('KeyE')) camera.position.y += speed * 0.85;
      if (keys.has('KeyQ')) camera.position.y -= speed * 0.85;

      // Soft ground floor clamp so camera never falls under the canal bed
      camera.position.y = Math.max(0.7, Math.min(260, camera.position.y));
    } else if (state.mode === 'orbit') {
      controls.update();
    }

    state.zoneName = resolveZoneName();
  }

  // Initialize cleanly at t=0.03 (hero aerial opening frame!)
  applyTourPose(0.03);
  state.tourT = 0.03;

  return {
    state,
    controls,
    setMode,
    setPlaying,
    setTourT,
    jumpToLandmark,
    setRawPose,
    update,
  };
}
