import * as THREE from 'three';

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

function makeCanvas(w, h) {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  return [c, c.getContext('2d')];
}

function finalizeTex(canvas, { repeatX = 1, repeatY = 1, srgb = true } = {}) {
  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(repeatX, repeatY);
  tex.anisotropy = 4;
  if (srgb) tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

/**
 * Woven Tatami Mat PBR triplet with dark indigo brocade heri borders (00:14)
 */
export function createTatamiTextures() {
  const [cCol, gCol] = makeCanvas(512, 512);
  const [cBmp, gBmp] = makeCanvas(512, 512);
  const rng = mulberry32(101);

  // Warm greenish-straw tatami weave base
  gCol.fillStyle = '#c8c488';
  gCol.fillRect(0, 0, 512, 512);
  gBmp.fillStyle = '#808080';
  gBmp.fillRect(0, 0, 512, 512);

  // Fine rush-straw weave lines
  for (let y = 0; y < 512; y += 3) {
    const shade = Math.floor(175 + rng() * 38);
    gCol.fillStyle = `rgb(${shade + 12}, ${shade + 8}, ${Math.floor(shade * 0.66)})`;
    gCol.fillRect(0, y, 512, 2);
    const bVal = Math.floor(110 + rng() * 60);
    gBmp.fillStyle = `rgb(${bVal},${bVal},${bVal})`;
    gBmp.fillRect(0, y, 512, 2);
  }
  // Subtle cross warp weave
  for (let x = 0; x < 512; x += 8) {
    gCol.fillStyle = 'rgba(95, 92, 55, 0.08)';
    gCol.fillRect(x, 0, 2, 512);
  }

  // Authentic dark indigo brocade heri edges (left & right seams)
  gCol.fillStyle = '#141f35';
  gCol.fillRect(0, 0, 22, 512);
  gCol.fillRect(490, 0, 22, 512);
  gCol.fillRect(0, 0, 512, 10);
  gCol.fillRect(0, 502, 512, 10);

  // Gold subtle diamond pattern inside heri borders
  gCol.fillStyle = 'rgba(215, 178, 86, 0.45)';
  for (let y = 14; y < 500; y += 16) {
    gCol.fillRect(8, y, 6, 6);
    gCol.fillRect(498, y, 6, 6);
  }

  return {
    map: finalizeTex(cCol, { repeatX: 4, repeatY: 3, srgb: true }),
    bumpMap: finalizeTex(cBmp, { repeatX: 4, repeatY: 3, srgb: false }),
  };
}

/**
 * Indigo & Pink Sakura Silk Table Runner with Golden Fringe (00:14)
 */
export function createTableRunnerTexture() {
  const [c, g] = makeCanvas(512, 512);
  const rng = mulberry32(404);

  // Rich textured indigo silk base
  const grad = g.createLinearGradient(0, 0, 512, 512);
  grad.addColorStop(0, '#363b64');
  grad.addColorStop(0.5, '#424775');
  grad.addColorStop(1, '#2f3458');
  g.fillStyle = grad;
  g.fillRect(0, 0, 512, 512);

  // Fine woven silk slub lines
  g.fillStyle = 'rgba(255,255,255,0.035)';
  for (let y = 0; y < 512; y += 4) g.fillRect(0, y, 512, 1);

  // Golden border trim stripes
  g.strokeStyle = '#d4a63a';
  g.lineWidth = 6;
  g.strokeRect(18, 28, 476, 456);
  g.strokeStyle = 'rgba(255, 220, 130, 0.5)';
  g.lineWidth = 2;
  g.strokeRect(28, 38, 456, 436);

  // Embroidered 5-petal sakura blossoms & falling petals across the runner
  for (let i = 0; i < 65; i++) {
    const cx = 42 + rng() * 428;
    const cy = 52 + rng() * 408;
    const rad = 7 + rng() * 11;
    const rot = rng() * Math.PI * 2;
    g.save();
    g.translate(cx, cy);
    g.rotate(rot);
    for (let p = 0; p < 5; p++) {
      g.rotate((Math.PI * 2) / 5);
      g.fillStyle = i % 3 === 0 ? '#ffd7e6' : '#f49ebc';
      g.beginPath();
      g.ellipse(rad * 0.55, 0, rad * 0.48, rad * 0.28, 0, 0, Math.PI * 2);
      g.fill();
    }
    g.fillStyle = '#e8c456';
    g.beginPath();
    g.arc(0, 0, rad * 0.16, 0, Math.PI * 2);
    g.fill();
    g.restore();
  }

  // Golden fringe tassels along top and bottom edge
  for (let x = 4; x < 512; x += 8) {
    g.fillStyle = x % 16 === 0 ? '#e3b53f' : '#c09028';
    g.fillRect(x, 0, 4, 20);
    g.fillRect(x, 492, 4, 20);
  }

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  return tex;
}

/**
 * Crisp Japanese Vertical Calligraphy Texture for Torii Plaques, Shop Banners, Wind Chime & Lanterns
 */
export function createKanjiSignTexture(text, {
  bg = '#11131a',
  fg = '#e8c152',
  border = '#d4a63a',
  width = 256,
  height = 512,
  fontScale = 0.56,
} = {}) {
  const [c, g] = makeCanvas(width, height);
  g.fillStyle = bg;
  g.fillRect(0, 0, width, height);

  // Subtle paper/wood texture grain
  g.fillStyle = 'rgba(0,0,0,0.04)';
  for (let y = 0; y < height; y += 6) g.fillRect(0, y, width, 2);

  if (border) {
    g.strokeStyle = border;
    g.lineWidth = Math.max(6, width * 0.045);
    g.strokeRect(10, 10, width - 20, height - 20);
  }

  const chars = [...text];
  const fontSize = Math.floor(Math.min(width * fontScale, (height - 56) / Math.max(1, chars.length) * 0.92));
  g.fillStyle = fg;
  g.font = `700 ${fontSize}px "Noto Serif JP", "Yu Mincho", "MS Mincho", serif`;
  g.textAlign = 'center';
  g.textBaseline = 'middle';

  const step = (height - 64) / Math.max(1, chars.length);
  chars.forEach((ch, idx) => {
    const cy = 32 + step * (idx + 0.5);
    g.fillText(ch, width * 0.5, cy);
  });

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  return tex;
}

/**
 * Stone Quay Masonry Wall Texture (canal walls & plazas)
 */
export function createStoneWallTextures() {
  const [cCol, gCol] = makeCanvas(512, 512);
  const [cBmp, gBmp] = makeCanvas(512, 512);
  const rng = mulberry32(202);

  gCol.fillStyle = '#5c6164';
  gCol.fillRect(0, 0, 512, 512);
  gBmp.fillStyle = '#303030';
  gBmp.fillRect(0, 0, 512, 512);

  const rows = 8;
  const rh = 512 / rows;
  for (let r = 0; r < rows; r++) {
    let x = (r % 2) * -42;
    while (x < 512) {
      const bw = 72 + Math.floor(rng() * 58);
      const base = 112 + Math.floor(rng() * 44);
      const warm = Math.floor(rng() * 14);
      gCol.fillStyle = `rgb(${base + warm}, ${base + 4}, ${base - 4})`;
      gCol.fillRect(x + 3, r * rh + 3, bw - 6, rh - 6);

      // Moss hint near lower courses
      if (r >= 5 && rng() > 0.45) {
        gCol.fillStyle = 'rgba(72, 110, 42, 0.34)';
        gCol.fillRect(x + 3, r * rh + 3, bw - 6, rh - 6);
      }

      const bShade = 165 + Math.floor(rng() * 65);
      gBmp.fillStyle = `rgb(${bShade},${bShade},${bShade})`;
      gBmp.fillRect(x + 4, r * rh + 4, bw - 8, rh - 8);
      x += bw;
    }
  }

  return {
    map: finalizeTex(cCol, { repeatX: 6, repeatY: 1, srgb: true }),
    bumpMap: finalizeTex(cBmp, { repeatX: 6, repeatY: 1, srgb: false }),
  };
}

/**
 * Stone Paving Plaza Texture for city walkways & canal promenades
 */
export function createPlazaPavingTextures() {
  const [cCol, gCol] = makeCanvas(512, 512);
  const [cBmp, gBmp] = makeCanvas(512, 512);
  const rng = mulberry32(808);

  gCol.fillStyle = '#9a8f7b';
  gCol.fillRect(0, 0, 512, 512);
  gBmp.fillStyle = '#404040';
  gBmp.fillRect(0, 0, 512, 512);

  const grid = 8;
  const step = 512 / grid;
  for (let gy = 0; gy < grid; gy++) {
    for (let gx = 0; gx < grid; gx++) {
      const v = 188 + Math.floor(rng() * 34);
      gCol.fillStyle = `rgb(${v + 12}, ${v + 4}, ${v - 14})`;
      gCol.fillRect(gx * step + 2, gy * step + 2, step - 4, step - 4);
      const b = 175 + Math.floor(rng() * 55);
      gBmp.fillStyle = `rgb(${b},${b},${b})`;
      gBmp.fillRect(gx * step + 3, gy * step + 3, step - 6, step - 6);
    }
  }

  return {
    map: finalizeTex(cCol, { repeatX: 48, repeatY: 48, srgb: true }),
    bumpMap: finalizeTex(cBmp, { repeatX: 48, repeatY: 48, srgb: false }),
  };
}

/**
 * Sakura Petal Raft Texture (floating pink clusters on canal surface, matching 00:06, 00:08, 00:12!)
 */
export function createPetalRaftTexture() {
  const [c, g] = makeCanvas(256, 256);
  const rng = mulberry32(909);
  g.clearRect(0, 0, 256, 256);

  for (let i = 0; i < 85; i++) {
    const a = rng() * Math.PI * 2;
    const dist = Math.sqrt(rng()) * 104;
    const px = 128 + Math.cos(a) * dist;
    const py = 128 + Math.sin(a) * dist;
    const rx = 5 + rng() * 9;
    const ry = rx * (0.55 + rng() * 0.25);
    g.save();
    g.translate(px, py);
    g.rotate(rng() * Math.PI * 2);
    g.fillStyle = rng() > 0.35 ? 'rgba(255, 205, 224, 0.92)' : 'rgba(255, 165, 198, 0.88)';
    g.beginPath();
    g.ellipse(0, 0, rx, ry, 0, 0, Math.PI * 2);
    g.fill();
    g.restore();
  }

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

/**
 * Lantern Paper Texture with Subtle Horizontal Bamboo Ribs + Optional Kanji Character
 */
export function createLanternTexture({
  colorTop = '#f0341c',
  colorMid = '#ff5730',
  kanji = '',
  kanjiColor = '#180c08',
} = {}) {
  const [c, g] = makeCanvas(256, 256);
  const grad = g.createLinearGradient(0, 0, 0, 256);
  grad.addColorStop(0, colorTop);
  grad.addColorStop(0.5, colorMid);
  grad.addColorStop(1, colorTop);
  g.fillStyle = grad;
  g.fillRect(0, 0, 256, 256);

  // Subtle horizontal bamboo ribs
  g.fillStyle = 'rgba(0,0,0,0.14)';
  for (let y = 16; y < 256; y += 22) {
    g.fillRect(0, y, 256, 2);
  }

  if (kanji) {
    g.fillStyle = kanjiColor;
    g.font = '700 112px "Noto Serif JP", "Yu Mincho", serif';
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    // Paint twice around cylinder so visible from front and back
    g.fillText(kanji, 64, 132);
    g.fillText(kanji, 192, 132);
  }

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

/**
 * Furrowed Ancient Sakura Bark PBR Texture with Mossy Crevices (00:16, 00:18!)
 */
export function createBarkTextures() {
  const [cCol, gCol] = makeCanvas(512, 512);
  const [cBmp, gBmp] = makeCanvas(512, 512);
  const rng = mulberry32(612);

  gCol.fillStyle = '#5a3d2a';
  gCol.fillRect(0, 0, 512, 512);
  gBmp.fillStyle = '#707070';
  gBmp.fillRect(0, 0, 512, 512);

  // Longitudinal gnarled bark ridges & dark fissures
  for (let i = 0; i < 160; i++) {
    const x = rng() * 512;
    const w = 3 + rng() * 14;
    const shade = Math.floor(54 + rng() * 68);
    gCol.fillStyle = `rgb(${shade + 26}, ${Math.floor(shade * 0.86)}, ${Math.floor(shade * 0.56)})`;
    gCol.fillRect(x, 0, w, 512);
    const bv = Math.floor(80 + rng() * 140);
    gBmp.fillStyle = `rgb(${bv},${bv},${bv})`;
    gBmp.fillRect(x, 0, w, 512);
  }
  // Horizontal cherry-tree lenticel bands
  for (let i = 0; i < 240; i++) {
    const x = rng() * 512;
    const y = rng() * 512;
    const w = 14 + rng() * 44;
    gCol.fillStyle = rng() > 0.35 ? 'rgba(34, 20, 12, 0.42)' : 'rgba(130, 96, 68, 0.35)';
    gCol.fillRect(x, y, w, 3);
    gBmp.fillStyle = 'rgba(20,20,20,0.5)';
    gBmp.fillRect(x, y, w, 3);
  }
  // Subtle mossy green patches tucked in bark crevices
  for (let i = 0; i < 36; i++) {
    const cx = rng() * 512;
    const cy = rng() * 512;
    const rad = 12 + rng() * 28;
    const grad = gCol.createRadialGradient(cx, cy, 2, cx, cy, rad);
    grad.addColorStop(0, 'rgba(84, 132, 42, 0.55)');
    grad.addColorStop(1, 'rgba(84, 132, 42, 0.0)');
    gCol.fillStyle = grad;
    gCol.fillRect(cx - rad, cy - rad, rad * 2, rad * 2);
  }

  return {
    map: finalizeTex(cCol, { repeatX: 4, repeatY: 6, srgb: true }),
    bumpMap: finalizeTex(cBmp, { repeatX: 4, repeatY: 6, srgb: false }),
  };
}

/**
 * Draped Lavender-Purple Wisteria Blossom Curtain Texture with Transparent Feathered Tendrils (00:02, 00:06, 00:26!)
 */
export function createWisteriaCurtainTexture() {
  const [c, g] = makeCanvas(256, 512);
  const rng = mulberry32(733);
  g.clearRect(0, 0, 256, 512);

  // Draw 11 graceful hanging wisteria racemes (tapering cascades of lavender/violet florets + top green leaves!)
  for (let s = 0; s < 11; s++) {
    const sx = 18 + s * 22 + (rng() - 0.5) * 8;
    const len = 240 + rng() * 255;

    // Slender green stem
    g.strokeStyle = 'rgba(72, 132, 48, 0.85)';
    g.lineWidth = 2.5;
    g.beginPath();
    g.moveTo(sx, 0);
    g.quadraticCurveTo(sx + (rng() - 0.5) * 18, len * 0.5, sx + (rng() - 0.5) * 14, len);
    g.stroke();

    // Lush green foliage crown at top of hanging curtain
    for (let lf = 0; lf < 7; lf++) {
      g.fillStyle = lf % 2 === 0 ? '#4d8e2e' : '#65ab3c';
      g.beginPath();
      g.ellipse(sx + (rng() - 0.5) * 24, 12 + rng() * 64, 10 + rng() * 7, 5 + rng() * 4, (rng() - 0.5) * 1.4, 0, Math.PI * 2);
      g.fill();
    }

    // Cascading purple/lavender/lilac flower droplets tapering down the raceme!
    for (let y = 36; y < len; y += 9) {
      const t = (y - 36) / Math.max(1, len - 36);
      const spread = (1.0 - t * 0.68) * 12;
      const dots = t < 0.7 ? 3 : 2;
      for (let d = 0; d < dots; d++) {
        const px = sx + (rng() - 0.5) * spread * 2.0;
        const py = y + (rng() - 0.5) * 6;
        const r = (4.5 + rng() * 4.5) * (1.0 - t * 0.45);
        const colors = ['#b47aff', '#9b59e6', '#d6b2ff', '#8744cf', '#e9d2ff'];
        g.fillStyle = colors[Math.floor(rng() * colors.length)];
        g.beginPath();
        g.ellipse(px, py, r * 0.82, r * 1.15, (rng() - 0.5) * 0.5, 0, Math.PI * 2);
        g.fill();
      }
    }
  }

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

/**
 * Warm Backlit Japanese Shoji Kumiko Wooden Lattice Window Texture (00:18!)
 */
export function createShojiGridTexture() {
  const [c, g] = makeCanvas(256, 256);
  const grad = g.createLinearGradient(0, 0, 0, 256);
  grad.addColorStop(0, '#ffe39e');
  grad.addColorStop(0.55, '#fff4cf');
  grad.addColorStop(1, '#ffd070');
  g.fillStyle = grad;
  g.fillRect(0, 0, 256, 256);

  // Crisp cedar kumiko lattice bars
  g.fillStyle = '#381e10';
  for (let x = 0; x <= 256; x += 32) g.fillRect(x - 3, 0, 6, 256);
  for (let y = 0; y <= 256; y += 32) g.fillRect(0, y - 3, 256, 6);
  // Thicker perimeter frame
  g.lineWidth = 14;
  g.strokeStyle = '#2a150b';
  g.strokeRect(0, 0, 256, 256);

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

/**
 * Golden Leaf Byobu Folding Screen painted with Sakura Branches (Teahouse Interior Left Wall, 00:13!)
 */
export function createByobuScreenTexture() {
  const [c, g] = makeCanvas(512, 256);
  const grad = g.createLinearGradient(0, 0, 512, 256);
  grad.addColorStop(0, '#d8b048');
  grad.addColorStop(0.5, '#f2d472');
  grad.addColorStop(1, '#c99c38');
  g.fillStyle = grad;
  g.fillRect(0, 0, 512, 256);

  // Folding panel seams
  g.strokeStyle = '#472a12';
  g.lineWidth = 6;
  for (let x = 0; x <= 512; x += 128) {
    g.beginPath();
    g.moveTo(x, 0);
    g.lineTo(x, 256);
    g.stroke();
  }
  g.strokeRect(3, 3, 506, 250);

  // Sweeping painted dark sumi-e branch + pink sakura blossoms
  g.strokeStyle = '#382214';
  g.lineWidth = 10;
  g.beginPath();
  g.moveTo(20, 220);
  g.bezierCurveTo(140, 170, 250, 90, 460, 72);
  g.stroke();
  g.lineWidth = 5;
  g.beginPath();
  g.moveTo(190, 130);
  g.quadraticCurveTo(270, 165, 360, 195);
  g.stroke();

  const rng = mulberry32(991);
  for (let i = 0; i < 55; i++) {
    const bx = 90 + rng() * 380;
    const by = 45 + rng() * 165;
    g.fillStyle = i % 2 === 0 ? '#ffdbe8' : '#f7a2c2';
    g.beginPath();
    g.arc(bx, by, 5 + rng() * 7, 0, Math.PI * 2);
    g.fill();
  }

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}


/**
 * 1024x1024 High-Resolution Painted 5-Petal Sakura Blossom Sprig Atlas (Alpha Cutout + Color-Padded Edges!)
 * Delivers lush, soft, backlit volumetric million-blossom foliage for the Giant Tree & Street Cherry Trees!
 */
export function createSakuraSprigTexture() {
  const size = 1024;
  const [c, g] = makeCanvas(size, size);
  const rng = mulberry32(31415);

  // Clear transparent canvas
  g.clearRect(0, 0, size, size);

  // Draw subtle dark gnarled twigs radiating from center behind the flowers
  g.strokeStyle = '#3d2419';
  g.lineCap = 'round';
  for (let b = 0; b < 7; b++) {
    const a = (b / 7) * Math.PI * 2 + rng() * 0.4;
    const len = 240 + rng() * 145;
    g.lineWidth = 7 + rng() * 5;
    g.beginPath();
    g.moveTo(size * 0.5, size * 0.5);
    g.quadraticCurveTo(
      size * 0.5 + Math.cos(a + 0.2) * len * 0.55,
      size * 0.5 + Math.sin(a + 0.2) * len * 0.55,
      size * 0.5 + Math.cos(a) * len,
      size * 0.5 + Math.sin(a) * len
    );
    g.stroke();
  }

  // Helper to paint an exquisite translucent 5-petal notched cherry blossom
  function paintSakuraFlower(cx, cy, rad, rot, shadeMix) {
    g.save();
    g.translate(cx, cy);
    g.rotate(rot);

    // 5 heart-notched cupped sakura petals
    for (let p = 0; p < 5; p++) {
      g.save();
      g.rotate((p * Math.PI * 2) / 5);
      const grad = g.createRadialGradient(rad * 0.12, 0, rad * 0.04, rad * 0.52, 0, rad * 0.65);
      if (shadeMix < 0.35) {
        grad.addColorStop(0, '#f278a4');
        grad.addColorStop(0.35, '#ffbdd6');
        grad.addColorStop(0.85, '#ffe7f1');
        grad.addColorStop(1, '#fff6fa');
      } else if (shadeMix < 0.72) {
        grad.addColorStop(0, '#eb6395');
        grad.addColorStop(0.40, '#ffadc9');
        grad.addColorStop(0.88, '#ffd9e8');
        grad.addColorStop(1, '#fff0f6');
      } else {
        grad.addColorStop(0, '#e3558a');
        grad.addColorStop(0.45, '#ff99be');
        grad.addColorStop(0.90, '#ffc7dc');
        grad.addColorStop(1, '#ffe6f0');
      }
      g.fillStyle = grad;
      g.beginPath();
      g.moveTo(0, 0);
      g.bezierCurveTo(rad * 0.25, -rad * 0.36, rad * 0.78, -rad * 0.40, rad * 0.96, -rad * 0.14);
      g.lineTo(rad * 0.80, 0); // authentic sakura heart-tip notch!
      g.lineTo(rad * 0.96, rad * 0.14);
      g.bezierCurveTo(rad * 0.78, rad * 0.40, rad * 0.25, rad * 0.36, 0, 0);
      g.closePath();
      g.fill();

      // Delicate translucent edge highlight
      g.strokeStyle = 'rgba(255, 250, 252, 0.35)';
      g.lineWidth = 1.4;
      g.stroke();
      g.restore();
    }

    // Rosy star center throat
    const cGrad = g.createRadialGradient(0, 0, 1, 0, 0, rad * 0.24);
    cGrad.addColorStop(0, '#d62c65');
    cGrad.addColorStop(0.7, 'rgba(235, 92, 140, 0.75)');
    cGrad.addColorStop(1, 'rgba(235, 92, 140, 0)');
    g.fillStyle = cGrad;
    g.beginPath();
    g.arc(0, 0, rad * 0.24, 0, Math.PI * 2);
    g.fill();

    // Fine radiating golden-tipped stamens
    for (let s = 0; s < 10; s++) {
      const sa = (s * Math.PI * 2) / 10 + 0.15;
      const sl = rad * (0.18 + (s % 2) * 0.08);
      g.strokeStyle = 'rgba(255, 224, 232, 0.85)';
      g.lineWidth = 1.1;
      g.beginPath();
      g.moveTo(0, 0);
      g.lineTo(Math.cos(sa) * sl, Math.sin(sa) * sl);
      g.stroke();
      g.fillStyle = '#ffe066';
      g.beginPath();
      g.arc(Math.cos(sa) * sl, Math.sin(sa) * sl, Math.max(2.0, rad * 0.032), 0, Math.PI * 2);
      g.fill();
    }
    g.restore();
  }

  // Paint 44 lush overlapping blossoms forming a soft billowing circular bouquet cluster
  const flowers = [];
  for (let i = 0; i < 44; i++) {
    const a = rng() * Math.PI * 2;
    const dist = Math.sqrt(rng()) * 370;
    const fx = size * 0.5 + Math.cos(a) * dist;
    const fy = size * 0.5 + Math.sin(a) * dist;
    const rad = 52 + rng() * 54;
    flowers.push({ fx, fy, rad, rot: rng() * Math.PI * 2, shade: rng() });
  }
  // Sort outer-to-inner slightly so center feels pillowy & 3D
  flowers.sort((a, b) => Math.hypot(b.fx - 512, b.fy - 512) - Math.hypot(a.fx - 512, a.fy - 512));
  for (const fl of flowers) {
    paintSakuraFlower(fl.fx, fl.fy, fl.rad, fl.rot, fl.shade);
  }

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  return tex;
}

/**
 * High-Detail Japanese Ceramic Kawara Roof Tile PBR Triplet (Indigo or Verdigris Teal!)
 */
export function createKawaraRoofTextures({ baseRGB = [14, 30, 76], highlightRGB = [42, 72, 138] } = {}) {
  const size = 512;
  const [cCol, gCol] = makeCanvas(size, size);
  const [cBmp, gBmp] = makeCanvas(size, size);
  const [cRgh, gRgh] = makeCanvas(size, size);
  const rng = mulberry32(baseRGB[0] * 31 + baseRGB[1] * 17);

  gCol.fillStyle = `rgb(${baseRGB[0]},${baseRGB[1]},${baseRGB[2]})`;
  gCol.fillRect(0, 0, size, size);
  gBmp.fillStyle = '#505050';
  gBmp.fillRect(0, 0, size, size);
  gRgh.fillStyle = '#606060';
  gRgh.fillRect(0, 0, size, size);

  const cols = 10;
  const rows = 14;
  const cw = size / cols;
  const rh = size / rows;

  for (let r = 0; r < rows; r++) {
    for (let col = 0; col < cols; col++) {
      const x = col * cw;
      const y = r * rh;
      const v = (rng() - 0.5) * 14;
      // Curved concave pan tile gradient across column width (creates authentic scalloped shadow ribs!)
      const grad = gCol.createLinearGradient(x, y, x + cw, y);
      grad.addColorStop(0.0, `rgb(${Math.max(4, baseRGB[0] - 10 + v)},${Math.max(6, baseRGB[1] - 12 + v)},${Math.max(12, baseRGB[2] - 16 + v)})`);
      grad.addColorStop(0.32, `rgb(${Math.min(255, highlightRGB[0] + v)},${Math.min(255, highlightRGB[1] + v)},${Math.min(255, highlightRGB[2] + v)})`);
      grad.addColorStop(0.70, `rgb(${Math.max(4, baseRGB[0] + v)},${Math.max(6, baseRGB[1] + v)},${Math.max(12, baseRGB[2] + v)})`);
      grad.addColorStop(1.0, `rgb(${Math.max(2, baseRGB[0] - 14)},${Math.max(4, baseRGB[1] - 16)},${Math.max(8, baseRGB[2] - 20)})`);
      gCol.fillStyle = grad;
      gCol.fillRect(x, y, cw, rh - 2);

      // Horizontal overlapping tile lip shadow
      gCol.fillStyle = 'rgba(0,0,0,0.42)';
      gCol.fillRect(x, y + rh - 4, cw, 4);

      // Bump map ridge for cylindrical marugawara ribs
      const bGrad = gBmp.createLinearGradient(x, y, x + cw, y);
      bGrad.addColorStop(0.0, '#222222');
      bGrad.addColorStop(0.28, '#f0f0f0');
      bGrad.addColorStop(0.55, '#787878');
      bGrad.addColorStop(1.0, '#1a1a1a');
      gBmp.fillStyle = bGrad;
      gBmp.fillRect(x, y, cw, rh - 3);
      gBmp.fillStyle = '#101010';
      gBmp.fillRect(x, y + rh - 3, cw, 3);

      // Glazed ceramic tile roughness variation (glossy sunlit curves, slightly dustier crevices)
      const rv = Math.floor(68 + rng() * 38);
      gRgh.fillStyle = `rgb(${rv},${rv},${rv})`;
      gRgh.fillRect(x + 2, y + 2, cw - 4, rh - 4);
    }
  }

  return {
    map: finalizeTex(cCol, { repeatX: 1, repeatY: 1, srgb: true }),
    bumpMap: finalizeTex(cBmp, { repeatX: 1, repeatY: 1, srgb: false }),
    roughnessMap: finalizeTex(cRgh, { repeatX: 1, repeatY: 1, srgb: false }),
  };
}

/**
 * Frothy Whipped Ceremonial Emerald Matcha Tea Surface Texture (00:14 close-up!)
 */
export function createMatchaFoamTexture() {
  const [c, g] = makeCanvas(512, 512);
  const rng = mulberry32(4242);
  const grad = g.createRadialGradient(256, 256, 20, 256, 256, 256);
  grad.addColorStop(0, '#5ea832');
  grad.addColorStop(0.6, '#3a841e');
  grad.addColorStop(1, '#235e12');
  g.fillStyle = grad;
  g.fillRect(0, 0, 512, 512);

  // Delicate whisked creamy micro-foam swirls & tiny bubbles
  for (let i = 0; i < 650; i++) {
    const a = rng() * Math.PI * 2;
    const r = Math.sqrt(rng()) * 235;
    const px = 256 + Math.cos(a) * r;
    const py = 256 + Math.sin(a) * r;
    const rad = 1.5 + rng() * 5.5;
    g.fillStyle = rng() > 0.4 ? 'rgba(170, 224, 110, 0.34)' : 'rgba(225, 250, 185, 0.25)';
    g.beginPath();
    g.arc(px, py, rad, 0, Math.PI * 2);
    g.fill();
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

/**
 * Volumetric Billowing Waterfall Spray & Mist Puff Soft Sprite Texture (00:04!)
 */
export function createMistPuffTexture() {
  const [c, g] = makeCanvas(256, 256);
  const rng = mulberry32(8181);
  g.clearRect(0, 0, 256, 256);
  for (let i = 0; i < 24; i++) {
    const ox = 128 + (rng() - 0.5) * 90;
    const oy = 128 + (rng() - 0.5) * 90;
    const r = 36 + rng() * 54;
    const grad = g.createRadialGradient(ox, oy, 2, ox, oy, r);
    grad.addColorStop(0, 'rgba(255, 255, 255, 0.42)');
    grad.addColorStop(0.55, 'rgba(235, 248, 255, 0.20)');
    grad.addColorStop(1, 'rgba(220, 242, 255, 0.0)');
    g.fillStyle = grad;
    g.fillRect(ox - r, oy - r, r * 2, r * 2);
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}
