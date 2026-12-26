import * as THREE from 'three';
import { Reflector } from 'three/examples/jsm/objects/Reflector.js';

/**
 * Photoreal Volumetric Cumulus Cloud Sky Dome (Deep Vivid Japanese Spring Azure + Sunlit Fluffy Cloud Banks + Night Stars!)
 */
export function createSkyDome() {
  const uniforms = {
    uTime: { value: 0 },
    uSunDir: { value: new THREE.Vector3(-0.38, 0.56, -0.73).normalize() },
    uZenith: { value: new THREE.Color('#0843be') },
    uMidSky: { value: new THREE.Color('#1d7aed') },
    uHorizon: { value: new THREE.Color('#a4d8ff') },
    uSunTint: { value: new THREE.Color('#fff5dc') },
    uCloudLight: { value: new THREE.Color('#ffffff') },
    uCloudShadow: { value: new THREE.Color('#8eb7e8') },
    uNightFactor: { value: 0.0 },
  };

  const mat = new THREE.ShaderMaterial({
    side: THREE.BackSide,
    depthWrite: false,
    uniforms,
    vertexShader: /* glsl */ `
      varying vec3 vDir;
      void main() {
        vDir = normalize(position);
        vec4 wp = modelMatrix * vec4(position, 1.0);
        gl_Position = projectionMatrix * viewMatrix * wp;
      }
    `,
    fragmentShader: /* glsl */ `
      uniform float uTime;
      uniform vec3 uSunDir;
      uniform vec3 uZenith;
      uniform vec3 uMidSky;
      uniform vec3 uHorizon;
      uniform vec3 uSunTint;
      uniform vec3 uCloudLight;
      uniform vec3 uCloudShadow;
      uniform float uNightFactor;
      varying vec3 vDir;

      float hash2(vec2 p) {
        p = fract(p * vec2(127.1, 311.7));
        p += dot(p, p + 34.53);
        return fract(p.x * p.y);
      }

      float hash3(vec3 p) {
        p = fract(p * 0.3183099 + 0.1);
        p *= 17.0;
        return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
      }

      float noise2(vec2 p) {
        vec2 i = floor(p);
        vec2 f = fract(p);
        vec2 u = f * f * (3.0 - 2.0 * f);
        return mix(
          mix(hash2(i), hash2(i + vec2(1.0, 0.0)), u.x),
          mix(hash2(i + vec2(0.0, 1.0)), hash2(i + vec2(1.0, 1.0)), u.x),
          u.y
        );
      }

      float fbmCloud(vec2 p) {
        float v = 0.0;
        float a = 0.52;
        mat2 rot = mat2(0.80, -0.60, 0.60, 0.80);
        for (int i = 0; i < 5; i++) {
          v += a * noise2(p);
          p = rot * p * 2.04 + vec2(1.7, 9.2);
          a *= 0.5;
        }
        return v;
      }

      void main() {
        vec3 d = normalize(vDir);
        float h = clamp(d.y, 0.0, 1.0);

        // Saturated Makoto Shinkai / Blender spring azure sky gradient
        vec3 col = mix(uHorizon, uMidSky, smoothstep(0.0, 0.28, h));
        col = mix(col, uZenith, smoothstep(0.20, 0.82, h));

        // Sun halo & crisp solar glow
        vec3 sDir = normalize(uSunDir);
        float sunAmt = max(dot(d, sDir), 0.0);
        col += uSunTint * pow(sunAmt, 7.0) * (0.28 * (1.0 - uNightFactor * 0.88));
        col += uSunTint * smoothstep(0.994, 0.9993, sunAmt) * (1.75 * (1.0 - uNightFactor));

        // Volumetric layered sunlit cumulus clouds projected onto curved sky dome!
        if (d.y > 0.02) {
          vec2 skyUV = d.xz / (d.y + 0.24) * 1.45;
          vec2 drift = vec2(uTime * 0.008, -uTime * 0.004);
          float cBase = fbmCloud(skyUV + drift);
          float cDetail = fbmCloud(skyUV * 2.3 - drift * 1.4);
          float density = smoothstep(0.47, 0.78, cBase * 0.82 + cDetail * 0.28);

          // Sample offset toward the sun for realistic bright cloud tops & soft cool cloud undersides!
          vec2 sunOff = sDir.xz * 0.14;
          float cSun = fbmCloud(skyUV + drift + sunOff);
          float lit = clamp((cBase - cSun) * 2.8 + 0.62, 0.0, 1.0);
          float silverLining = pow(sunAmt, 5.0) * (1.0 - density * 0.6) * 0.55;

          vec3 cloudCol = mix(uCloudShadow, uCloudLight, lit) + uSunTint * silverLining * (1.0 - uNightFactor);
          // Fade smoothly near horizon so mountains blend naturally
          float horizonMask = smoothstep(0.02, 0.20, d.y) * smoothstep(0.98, 0.42, d.y);
          col = mix(col, cloudCol, density * horizonMask * (0.94 - uNightFactor * 0.45));
        }

        // Crisp starfield in Lantern Night mode
        if (uNightFactor > 0.05 && d.y > 0.04) {
          vec3 grid = floor(d * 280.0);
          float st = hash3(grid);
          float starMask = smoothstep(0.995, 0.9994, st) * smoothstep(0.04, 0.24, d.y);
          col += vec3(0.92, 0.96, 1.0) * starMask * uNightFactor * 1.5;
        }

        gl_FragColor = vec4(col, 1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }
    `,
  });

  const mesh = new THREE.Mesh(new THREE.SphereGeometry(760, 48, 28), mat);
  mesh.renderOrder = -10;
  return { mesh, uniforms };
}

/**
 * REAL-TIME PLANAR MIRROR REFLECTIVE CANAL & POND WATER ENGINE!
 * Uses Three.js Reflector with a custom rippled Fresnel + Depth Absorption + Sun Sparkle + Foam shader
 * so every Torii gate, red bridge, lantern garland, cherry tree, pagoda & floating island reflects LIVE in the water!
 */
export function createReflectiveCanalWater(size = 440, texRes = 512) {
  const customShader = {
    name: 'CherryBlossomWaterReflectShader',
    uniforms: {
      color: { value: new THREE.Color('#ffffff') },
      tDiffuse: { value: null },
      textureMatrix: { value: new THREE.Matrix4() },
      uTime: { value: 0 },
      uDeep: { value: new THREE.Color('#031d34') },
      uShallow: { value: new THREE.Color('#0a5875') },
      uSunDir: { value: new THREE.Vector3(-0.38, 0.56, -0.73).normalize() },
      uSunColor: { value: new THREE.Color('#fff5dd') },
      uNightFactor: { value: 0.0 },
    },
    vertexShader: /* glsl */ `
      uniform mat4 textureMatrix;
      varying vec4 vMirrorUv;
      varying vec3 vWorldPos;
      void main() {
        vMirrorUv = textureMatrix * vec4(position, 1.0);
        vec4 wp = modelMatrix * vec4(position, 1.0);
        vWorldPos = wp.xyz;
        gl_Position = projectionMatrix * viewMatrix * wp;
      }
    `,
    fragmentShader: /* glsl */ `
      uniform sampler2D tDiffuse;
      uniform float uTime;
      uniform vec3 uDeep;
      uniform vec3 uShallow;
      uniform vec3 uSunDir;
      uniform vec3 uSunColor;
      uniform float uNightFactor;
      varying vec4 vMirrorUv;
      varying vec3 vWorldPos;

      float hash2(vec2 p) {
        p = fract(p * vec2(123.34, 456.21));
        p += dot(p, p + 45.32);
        return fract(p.x * p.y);
      }

      float vnoise(vec2 p) {
        vec2 i = floor(p);
        vec2 f = fract(p);
        vec2 u = f * f * (3.0 - 2.0 * f);
        return mix(
          mix(hash2(i + vec2(0.0, 0.0)), hash2(i + vec2(1.0, 0.0)), u.x),
          mix(hash2(i + vec2(0.0, 1.0)), hash2(i + vec2(1.0, 1.0)), u.x),
          u.y
        );
      }

      float waterH(vec2 p) {
        float t = uTime;
        float n = 0.0;
        n += vnoise(p * 1.3 + vec2(t * 0.42, -t * 0.30)) * 0.50;
        n += vnoise(p * 3.1 + vec2(-t * 0.65, t * 0.52)) * 0.28;
        n += vnoise(p * 6.8 + vec2(t * 0.90, t * 0.78)) * 0.14;
        n += vnoise(p * 13.5 + vec2(-t * 1.15, -t * 0.92)) * 0.08;
        return n;
      }

      float ringRipple(vec2 wp, vec2 center, float speed, float freq) {
        float d = length(wp - center);
        float fade = exp(-d * 0.13);
        return sin(d * freq - uTime * speed) * fade;
      }

      void main() {
        float camDist = length(cameraPosition - vWorldPos);
        float rippleFade = mix(0.45, 0.08, smoothstep(18.0, 130.0, camDist));
        vec2 p = vWorldPos.xz * 0.36;
        float e = mix(0.07, 0.24, smoothstep(18.0, 130.0, camDist));

        float h0 = waterH(p);
        float hx = waterH(p + vec2(e, 0.0));
        float hz = waterH(p + vec2(0.0, e));

        // Concentric ripples around leaping koi (main canal), inner koi pond & waterfall splash basin!
        float koiRip = ringRipple(vWorldPos.xz, vec2(-2.2, 131.5), 6.2, 2.8)
                     + ringRipple(vWorldPos.xz, vec2(2.6, 127.5), 5.6, 3.0)
                     + ringRipple(vWorldPos.xz, vec2(0.0, 32.0), 4.2, 3.4) * 0.6
                     + ringRipple(vWorldPos.xz, vec2(-48.0, 104.0), 7.8, 1.3) * 1.5;

        vec2 grad = vec2((h0 - hx), (h0 - hz)) * rippleFade * 3.4 + vec2(koiRip * 0.08);
        vec3 n = normalize(vec3(grad.x, 0.72, grad.y));
        vec3 v = normalize(cameraPosition - vWorldPos);

        // Projective planar reflection UV perturbed cleanly by real ripple gradient!
        vec4 mirrorCoord = vMirrorUv;
        float distAmt = mix(0.036, 0.010, smoothstep(15.0, 120.0, camDist)) * mirrorCoord.w;
        mirrorCoord.xy += grad * distAmt;
        vec3 mirrorCol = texture2DProj(tDiffuse, mirrorCoord).rgb;

        // Deep rich emerald-sapphire canal absorption base with subtle sunlit caustic glow
        float caustic = smoothstep(0.32, 0.84, h0);
        vec3 waterBase = mix(uDeep, uShallow, clamp(0.26 + caustic * 0.48, 0.0, 1.0));

        // Bank edge ambient occlusion shadow along stone quay walls
        float bankShadow = smoothstep(4.2, 8.6, abs(vWorldPos.x)) * smoothstep(190.0, 42.0, vWorldPos.z);
        waterBase *= (1.0 - bankShadow * 0.42);

        // Physical Fresnel blending real mirrored architecture/lanterns/blossoms with deep jewel canal water!
        float ndotv = max(dot(n, v), 0.0);
        float fresnel = 0.22 + 0.72 * pow(1.0 - ndotv, 2.6);
        // Slightly boost reflections inside the intimate canal & inner koi pond for 1:1 glossy Blender mirror look!
        float heroMirrorBoost = smoothstep(26.0, 8.0, abs(vWorldPos.x)) * smoothstep(180.0, 22.0, vWorldPos.z);
        float reflWeight = clamp(fresnel + heroMirrorBoost * 0.16, 0.24, 0.90);
        vec3 col = mix(waterBase, mirrorCol * 0.92, reflWeight);

        // Crisp sun specular sparkles across ripples
        vec3 hVec = normalize(normalize(uSunDir) + v);
        float spec = pow(max(dot(n, hVec), 0.0), mix(140.0, 48.0, smoothstep(20.0, 130.0, camDist)));
        col += uSunColor * spec * mix(1.35, 0.35, smoothstep(20.0, 140.0, camDist)) * (1.0 - uNightFactor * 0.78);

        // Frothy white aerated water ring right under Southwest Waterfall splash (-48, 104)
        float wfDist = length(vWorldPos.xz - vec2(-48.0, 104.0));
        float foam = smoothstep(12.5, 2.2, wfDist) * (0.68 + 0.32 * sin(wfDist * 1.9 - uTime * 6.5));
        col = mix(col, vec3(0.95, 0.99, 1.0), clamp(foam, 0.0, 0.90));

        gl_FragColor = vec4(col, 1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }
    `,
  };

  const geo = new THREE.PlaneGeometry(size, size);
  const reflector = new Reflector(geo, {
    textureWidth: texRes,
    textureHeight: texRes,
    shader: customShader,
    clipBias: 0.003,
    multisample: 0,
  });
  reflector.rotation.x = -Math.PI * 0.5;
  reflector.position.y = 0.0;

  return {
    mesh: reflector,
    uniforms: reflector.material.uniforms,
    setResolution: (res) => {
      const rt = reflector.getRenderTarget();
      if (rt && (rt.width !== res || rt.height !== res)) {
        rt.setSize(res, res);
      }
    },
  };
}

/**
 * AAA VOLUMETRIC SPHERICAL-NORMAL SUBSURFACE-SCATTERED SAKURA CANOPY BUILDER!
 * Combines 5 crossed cupped 3D blossom cards per bouquet (whose vertex normals point radially outward
 * for cloud-like painterly shading!) + 1024x1024 painted 5-petal sakura sprig alpha texture + backlit SSS!
 */
export function createSakuraCanopyInstanced(sakuraSprigTex, transforms, colors, { castShadow = false } = {}) {
  // Build a lush 3D crossed-cupped bouquet geometry (5 intersecting curved planes -> 40 tris total!)
  const positions = [];
  const normals = [];
  const uvs = [];
  const indices = [];

  const planes = [
    { rx: 0.0,  ry: 0.0,            rz: 0.0,  scale: 1.0 },
    { rx: 0.0,  ry: Math.PI * 0.33, rz: 0.15, scale: 0.96 },
    { rx: 0.0,  ry: Math.PI * 0.66, rz: -0.15, scale: 0.96 },
    { rx: 1.05, ry: 0.35,           rz: 0.0,  scale: 0.92 },
    { rx: -1.05, ry: 1.95,          rz: 0.0,  scale: 0.92 },
  ];

  const euler = new THREE.Euler();
  const quat = new THREE.Quaternion();
  const v = new THREE.Vector3();
  const n = new THREE.Vector3();
  let vBase = 0;

  for (const pl of planes) {
    euler.set(pl.rx, pl.ry, pl.rz);
    quat.setFromEuler(euler);
    const s = 1.65 * pl.scale;
    // 3x3 cupped grid per card so silhouettes feel pillowy from every angle
    for (let j = 0; j <= 2; j++) {
      for (let i = 0; i <= 2; i++) {
        const u = i / 2;
        const w = j / 2;
        const lx = (u - 0.5) * 2.0 * s;
        const ly = (w - 0.5) * 2.0 * s;
        const lz = (1.0 - ((u - 0.5) * (u - 0.5) + (w - 0.5) * (w - 0.5)) * 2.2) * 0.32 * s;
        v.set(lx, ly, lz).applyQuaternion(quat);
        positions.push(v.x, v.y, v.z);
        // Spherical bouquet normal pointing radially outward + biased gently upward for sunlit cloud tops!
        n.copy(v).add(new THREE.Vector3(0, 0.55, 0)).normalize();
        normals.push(n.x, n.y, n.z);
        uvs.push(u, w);
      }
    }
    for (let j = 0; j < 2; j++) {
      for (let i = 0; i < 2; i++) {
        const a = vBase + j * 3 + i;
        const b = a + 1;
        const c = a + 3;
        const d = c + 1;
        indices.push(a, b, c, b, d, c);
      }
    }
    vBase += 9;
  }

  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geo.setAttribute('normal', new THREE.Float32BufferAttribute(normals, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
  geo.setIndex(indices);

  // Backlit subsurface-scattered translucent sakura material (never muddy grey in shadow!)
  const mat = new THREE.MeshStandardMaterial({
    map: sakuraSprigTex,
    alphaTest: 0.34,
    side: THREE.DoubleSide,
    roughness: 0.62,
    metalness: 0.0,
    emissive: new THREE.Color('#ffa8c8'),
    emissiveIntensity: 0.22,
  });

  // Custom depth material so alpha-tested blossoms cast authentic speckled leaf shadows!
  const depthMat = new THREE.MeshDepthMaterial({
    depthPacking: THREE.RGBADepthPacking,
    map: sakuraSprigTex,
    alphaTest: 0.42,
    side: THREE.DoubleSide,
  });

  const inst = new THREE.InstancedMesh(geo, mat, transforms.length);
  inst.castShadow = castShadow;
  inst.receiveShadow = true;
  inst.customDepthMaterial = depthMat;

  for (let i = 0; i < transforms.length; i++) {
    inst.setMatrixAt(i, transforms[i]);
    if (colors && colors[i]) inst.setColorAt(i, colors[i]);
  }
  inst.instanceMatrix.needsUpdate = true;
  if (inst.instanceColor) inst.instanceColor.needsUpdate = true;
  return { mesh: inst, mat };
}

/**
 * Cascading Animated Waterfall Sheet Shader (for floating islands plunging to the city)
 */
export function createWaterfallMaterial() {
  const uniforms = { uTime: { value: 0 } };
  const mat = new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    side: THREE.DoubleSide,
    uniforms,
    vertexShader: /* glsl */ `
      varying vec2 vUv;
      void main() {
        vUv = uv;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }
    `,
    fragmentShader: /* glsl */ `
      uniform float uTime;
      varying vec2 vUv;
      void main() {
        float y = vUv.y * 5.5 + uTime * 3.1;
        float s1 = 0.5 + 0.5 * sin(vUv.x * 28.0 + sin(y * 1.4) * 1.5);
        float s2 = 0.5 + 0.5 * cos(vUv.x * 48.0 - y * 2.6);
        float foam = smoothstep(0.22, 0.90, s1 * 0.62 + s2 * 0.48);

        float edgeX = smoothstep(0.0, 0.22, vUv.x) * smoothstep(1.0, 0.78, vUv.x);
        float fadeTop = smoothstep(1.0, 0.88, vUv.y);
        float fadeBot = smoothstep(0.0, 0.10, vUv.y);

        vec3 col = mix(vec3(0.72, 0.93, 1.0), vec3(1.0, 1.0, 1.0), foam);
        float alpha = (0.46 + foam * 0.50) * edgeX * fadeTop * fadeBot;
        gl_FragColor = vec4(col, alpha);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }
    `,
  });
  return { mat, uniforms };
}

/**
 * Iridescent Translucent Rainbow Arc over the Southwest Waterfall Basin (00:04)
 */
export function createRainbowMaterial() {
  return new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    side: THREE.DoubleSide,
    blending: THREE.AdditiveBlending,
    vertexShader: /* glsl */ `
      varying vec2 vUv;
      void main() {
        vUv = uv;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }
    `,
    fragmentShader: /* glsl */ `
      varying vec2 vUv;
      vec3 spectrum(float t) {
        vec3 c = clamp(abs(mod(t * 6.0 + vec3(0.0, 4.0, 2.0), 6.0) - 3.0) - 1.0, 0.0, 1.0);
        return c * c * (3.0 - 2.0 * c);
      }
      void main() {
        float band = smoothstep(0.0, 0.18, vUv.y) * smoothstep(1.0, 0.82, vUv.y);
        float ends = smoothstep(0.0, 0.16, vUv.x) * smoothstep(1.0, 0.84, vUv.x);
        vec3 col = spectrum(vUv.y * 0.82);
        float alpha = band * ends * 0.56;
        gl_FragColor = vec4(col * alpha, alpha);
      }
    `,
  });
}

/**
 * Delicate Rising Incense Smoke & Hot Kettle Steam Ribbon inside the Teahouse (00:14)
 */
export function createIncenseSmokeMaterial() {
  const uniforms = { uTime: { value: 0 } };
  const mat = new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    side: THREE.DoubleSide,
    uniforms,
    vertexShader: /* glsl */ `
      uniform float uTime;
      varying vec2 vUv;
      void main() {
        vUv = uv;
        vec3 p = position;
        p.x += sin(uv.y * 6.0 - uTime * 2.2) * 0.038 * uv.y;
        p.z += cos(uv.y * 4.5 - uTime * 1.7) * 0.026 * uv.y;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0);
      }
    `,
    fragmentShader: /* glsl */ `
      uniform float uTime;
      varying vec2 vUv;
      void main() {
        float wisp = smoothstep(0.45, 0.0, abs(vUv.x - 0.5));
        float vertical = smoothstep(0.0, 0.12, vUv.y) * smoothstep(1.0, 0.24, vUv.y);
        float pulse = 0.74 + 0.26 * sin(vUv.y * 8.0 - uTime * 3.0);
        float alpha = wisp * vertical * pulse * 0.42;
        gl_FragColor = vec4(vec3(0.95, 0.96, 1.0), alpha);
      }
    `,
  });
  return { mat, uniforms };
}

/**
 * 3D Tumbling & Drifting Falling Sakura Petals System (per 3d-falling-leaves skill)
 */
export function createFallingPetals(maxCount = 2600) {
  const shape = new THREE.Shape();
  shape.moveTo(0, 0);
  shape.quadraticCurveTo(0.11, 0.09, 0.10, 0.22);
  shape.lineTo(0.03, 0.27);
  shape.lineTo(0.0, 0.22);
  shape.lineTo(-0.03, 0.27);
  shape.lineTo(-0.10, 0.22);
  shape.quadraticCurveTo(-0.11, 0.09, 0, 0);

  const geo = new THREE.ShapeGeometry(shape, 4);
  const pos = geo.attributes.position;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const y = pos.getY(i);
    pos.setZ(i, x * x * 1.4 + y * y * 0.35);
  }
  geo.computeVertexNormals();

  const mat = new THREE.MeshStandardMaterial({
    color: 0xffd2e4,
    emissive: 0xffb3cf,
    emissiveIntensity: 0.22,
    roughness: 0.45,
    metalness: 0.0,
    side: THREE.DoubleSide,
  });

  const mesh = new THREE.InstancedMesh(geo, mat, maxCount);
  mesh.frustumCulled = false;

  let seed = 777;
  const rand = () => {
    seed = (seed * 1664525 + 1013904223) >>> 0;
    return seed / 4294967296;
  };

  const data = [];
  const palette = [
    new THREE.Color('#ffe0ec'),
    new THREE.Color('#ffbfd6'),
    new THREE.Color('#ff9fc3'),
    new THREE.Color('#fff4f8'),
  ];
  for (let i = 0; i < maxCount; i++) {
    data.push({
      ox: (rand() - 0.5) * 140,
      oy: rand() * 88,
      oz: (rand() - 0.5) * 140,
      scale: 0.60 + rand() * 0.85,
      phase: rand() * Math.PI * 2,
      omega: 1.4 + rand() * 2.2,
      rollSpeed: (rand() - 0.5) * 2.4,
      fallSpeed: 1.4 + rand() * 1.9,
      slip: 0.8 + rand() * 1.4,
      driftDir: rand() * Math.PI * 2,
    });
    mesh.setColorAt(i, palette[Math.floor(rand() * palette.length)]);
  }
  mesh.instanceColor.needsUpdate = true;

  const dummy = new THREE.Object3D();
  let activeCount = Math.floor(maxCount * 0.62);

  function setQuality(mode) {
    activeCount = mode === 'ultra' ? maxCount : Math.floor(maxCount * 0.62);
    mesh.count = activeCount;
  }
  setQuality('balanced');

  function update(time, camPos) {
    const halfXZ = 70;
    const heightSpan = 88;
    const cx = camPos.x;
    const cz = camPos.z;
    const cy = Math.max(25, camPos.y);

    for (let i = 0; i < activeCount; i++) {
      const p = data[i];
      const ang = p.phase + p.omega * time;
      const slipOffset = -(p.slip / p.omega) * Math.cos(ang);
      const windX = time * 1.85;
      const windZ = time * 0.95;

      let wx = p.ox + windX + Math.cos(p.driftDir) * slipOffset;
      let wz = p.oz + windZ + Math.sin(p.driftDir) * slipOffset;
      let wy = p.oy - time * p.fallSpeed;

      wx = cx + ((((wx - cx) + halfXZ) % (halfXZ * 2) + (halfXZ * 2)) % (halfXZ * 2) - halfXZ);
      wz = cz + ((((wz - cz) + halfXZ) % (halfXZ * 2) + (halfXZ * 2)) % (halfXZ * 2) - halfXZ);
      wy = (cy - 42) + ((((wy - (cy - 42)) % heightSpan) + heightSpan) % heightSpan);

      // Exclude Teahouse covered interior volume
      if (wx > -7.2 && wx < 7.2 && wz > 36.8 && wz < 47.2 && wy > 1.5 && wy < 7.0) {
        wy += 6.2;
      }

      dummy.position.set(wx, Math.max(0.25, wy), wz);
      dummy.rotation.set(ang, p.phase + time * p.rollSpeed, Math.sin(ang * 0.7) * 0.9);
      dummy.scale.setScalar(p.scale);
      dummy.updateMatrix();
      mesh.setMatrixAt(i, dummy.matrix);
    }
    mesh.instanceMatrix.needsUpdate = true;
  }

  return { mesh, update, setQuality };
}
