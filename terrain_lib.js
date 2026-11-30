/* Thư viện địa hình ĐBSCL – Smooth Cartoon 3D (Mở rộng đất & rộng lòng sông K=152) */
const LON0 = 105.45,
  LAT0 = 9.85,
  K = 152,
  COS = Math.cos((10 * Math.PI) / 180);
// Mở rộng lat1 (11.1 -> 11.35) và lon1 (107.0 -> 107.25) để đất phía Bắc & phía Đông đầy đặn
const REG = { lon0: 103.7, lon1: 107.25, lat0: 8.3, lat1: 11.35, cell: 0.008 };
const NX = Math.round((REG.lon1 - REG.lon0) / REG.cell) + 1,
  NY = Math.round((REG.lat1 - REG.lat0) / REG.cell) + 1;
const wx = (lon) => (lon - LON0) * COS * K,
  wz = (lat) => -(lat - LAT0) * K;
const CELL_X = REG.cell * COS * K,
  CELL_Z = REG.cell * K;
const ID_FOREIGN = 14,
  ID_SEA = 15;

/* Vùng đất liền ngoài 13 tỉnh (Campuchia ở Bắc/Tây Bắc, TP.HCM & Đông Nam Bộ ở Đông/Đông Bắc) */
const FOREIGN = [
  [104.46, 10.4],
  [104.3, 10.5],
  [104.12, 10.6],
  [103.9, 10.66],
  [103.7, 10.62],
  [103.7, 11.35],
  [107.25, 11.35],
  [107.25, 10.42],
  [107.08, 10.38],
  [106.95, 10.36],
  [106.82, 10.38],
  [106.72, 10.45],
  [106.55, 10.5],
  [106.0, 10.5],
  [105.2, 10.55],
  [104.46, 10.4],
];

// Danh sách sông ở Long An cần loại bỏ (chỉ giữ các nhánh sông Mê Kông)
const EXCLUDED_RIVERS = new Set(["Sông Vàm Cỏ Tây", "Sông Vàm Cỏ Đông"]);

const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const smooth = (a, b, x) => {
  const t = clamp((x - a) / (b - a), 0, 1);
  return t * t * (3 - 2 * t);
};
const mix = (a, b, t) => a + (b - a) * t;

function hash2(i, j, s) {
  let h =
    (Math.imul(i | 0, 374761393) +
      Math.imul(j | 0, 668265263) +
      Math.imul((s | 0) + 1, 2147483629)) |
    0;
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  h ^= h >>> 16;
  return (h >>> 0) / 4294967296;
}
function vnoise(x, y, s) {
  const xi = Math.floor(x),
    yi = Math.floor(y),
    xf = x - xi,
    yf = y - yi;
  const u = xf * xf * (3 - 2 * xf),
    v = yf * yf * (3 - 2 * yf);
  const a = hash2(xi, yi, s),
    b = hash2(xi + 1, yi, s),
    c = hash2(xi, yi + 1, s),
    d = hash2(xi + 1, yi + 1, s);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}
function fbm(x, y, s, o) {
  let a = 0.5,
    f = 1,
    t = 0,
    n = 0;
  for (let i = 0; i < (o || 3); i++) {
    t += a * vnoise(x * f, y * f, s + i * 7);
    n += a;
    a *= 0.5;
    f *= 2.03;
  }
  return t / n;
}
function rng(a) {
  return () => {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
function polys(g) {
  return g.type === "Polygon" ? [g.coordinates] : g.coordinates;
}
function hexRGB(h) {
  const n = parseInt(h.slice(1), 16);
  return [((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255];
}
const mixC = (a, b, t) => [
  mix(a[0], b[0], t),
  mix(a[1], b[1], t),
  mix(a[2], b[2], t),
];

function smoothPolyline(pts, iterations = 2) {
  let c = pts;
  for (let it = 0; it < iterations; it++) {
    if (c.length < 3) break;
    const nxt = [c[0]];
    for (let i = 0; i < c.length - 1; i++) {
      nxt.push([
        0.75 * c[i][0] + 0.25 * c[i + 1][0],
        0.75 * c[i][1] + 0.25 * c[i + 1][1],
      ]);
      nxt.push([
        0.25 * c[i][0] + 0.75 * c[i + 1][0],
        0.25 * c[i][1] + 0.75 * c[i + 1][1],
      ]);
    }
    nxt.push(c[c.length - 1]);
    c = nxt;
  }
  return c;
}

function extendRiverMouth(pts, extraLen = 0.065) {
  if (pts.length < 2) return pts;
  const out = pts.slice();
  const a = out[out.length - 2],
    b = out[out.length - 1];
  const dx = b[0] - a[0],
    dy = b[1] - a[1],
    l = Math.hypot(dx, dy) || 1;
  out.push([
    b[0] + (dx / l) * (extraLen * 0.5),
    b[1] + (dy / l) * (extraLen * 0.5),
  ]);
  out.push([b[0] + (dx / l) * extraLen, b[1] + (dy / l) * extraLen]);
  return out;
}

const BUMPS = [
  [105.02, 10.5, 710, 0.034],
  [104.99, 10.41, 530, 0.03],
  [105.07, 10.43, 310, 0.028],
  [105.08, 10.67, 240, 0.022],
  [105.27, 10.28, 210, 0.022],
  [105.17, 10.37, 130, 0.018],
  [104.6, 10.43, 180, 0.032],
  [104.52, 10.37, 150, 0.022],
  [104.62, 10.19, 120, 0.018],
  [103.99, 10.33, 600, 0.055],
  [103.97, 10.2, 380, 0.058],
  [103.93, 10.08, 250, 0.048],
  [104.05, 10.66, 680, 0.058],
  [104.5, 10.82, 160, 0.062],
];

const vis = (m) =>
  m <= 4 ? Math.sqrt(Math.max(0, m)) * 0.85 : 1.7 + 1.35 * Math.log(m / 4);
const trendM = (lon, lat, s) => {
  const inl = 1 - Math.exp(-Math.max(0, s) / 0.42);
  const dn = Math.hypot(lon - 105.0, lat - 11.0);
  const up = 1 - smooth(0, 1.15, dn);
  return 0.22 + 1.2 * inl + 2.4 * up * up;
};
const waterLevel = (lon, lat, s) =>
  Math.max(0.06, vis(trendM(lon, lat, s)) - 0.26);

function rasterize(list) {
  const pid = new Int8Array(NX * NY).fill(-1);
  list.forEach(({ id, rings }) => {
    let ymin = 1e9,
      ymax = -1e9;
    rings[0].forEach((p) => {
      ymin = Math.min(ymin, p[1]);
      ymax = Math.max(ymax, p[1]);
    });
    const j0 = Math.max(0, Math.ceil((ymin - REG.lat0) / REG.cell)),
      j1 = Math.min(NY - 1, Math.floor((ymax - REG.lat0) / REG.cell));
    for (let j = j0; j <= j1; j++) {
      const y = REG.lat0 + j * REG.cell + 1e-7,
        xs = [];
      rings.forEach((r) => {
        for (let k = 0, l = r.length - 1; k < r.length; l = k++) {
          const a = r[k],
            b = r[l];
          if (a[1] > y !== b[1] > y)
            xs.push(a[0] + ((y - a[1]) * (b[0] - a[0])) / (b[1] - a[1]));
        }
      });
      xs.sort((a, b) => a - b);
      for (let q = 0; q + 1 < xs.length; q += 2) {
        const i0 = Math.max(0, Math.ceil((xs[q] - REG.lon0) / REG.cell)),
          i1 = Math.min(NX - 1, Math.floor((xs[q + 1] - REG.lon0) / REG.cell));
        for (let i = i0; i <= i1; i++) pid[j * NX + i] = id;
      }
    }
  });
  return pid;
}

function chamfer(seed) {
  const d = new Float32Array(NX * NY),
    a = 1,
    b = 1.4142;
  for (let k = 0; k < d.length; k++) d[k] = seed[k] ? 0 : 1e4;
  for (let j = 0; j < NY; j++)
    for (let i = 0; i < NX; i++) {
      const k = j * NX + i;
      let v = d[k];
      if (i > 0) v = Math.min(v, d[k - 1] + a);
      if (j > 0) {
        v = Math.min(v, d[k - NX] + a);
        if (i > 0) v = Math.min(v, d[k - NX - 1] + b);
        if (i < NX - 1) v = Math.min(v, d[k - NX + 1] + b);
      }
      d[k] = v;
    }
  for (let j = NY - 1; j >= 0; j--)
    for (let i = NX - 1; i >= 0; i--) {
      const k = j * NX + i;
      let v = d[k];
      if (i < NX - 1) v = Math.min(v, d[k + 1] + a);
      if (j < NY - 1) {
        v = Math.min(v, d[k + NX] + a);
        if (i < NX - 1) v = Math.min(v, d[k + NX + 1] + b);
        if (i > 0) v = Math.min(v, d[k + NX - 1] + b);
      }
      d[k] = v;
    }
  return d;
}

function blur(src) {
  const o = new Float32Array(src.length),
    w = [1, 2, 1];
  for (let j = 0; j < NY; j++)
    for (let i = 0; i < NX; i++) {
      let s = 0,
        t = 0;
      for (let dj = -1; dj <= 1; dj++)
        for (let di = -1; di <= 1; di++) {
          const ii = i + di,
            jj = j + dj;
          if (ii < 0 || jj < 0 || ii >= NX || jj >= NY) continue;
          const q = w[di + 1] * w[dj + 1];
          s += src[jj * NX + ii] * q;
          t += q;
        }
      o[j * NX + i] = s / t;
    }
  return o;
}

function sampleGrid(arr, lon, lat) {
  const fx = clamp((lon - REG.lon0) / REG.cell, 0, NX - 1.001),
    fy = clamp((lat - REG.lat0) / REG.cell, 0, NY - 1.001);
  const i = Math.floor(fx),
    j = Math.floor(fy),
    u = fx - i,
    v = fy - j,
    k = j * NX + i;
  return (
    (arr[k] * (1 - u) + arr[k + 1] * u) * (1 - v) +
    (arr[k + NX] * (1 - u) + arr[k + NX + 1] * u) * v
  );
}
function sampleXZ(arr, x, z) {
  return sampleGrid(arr, LON0 + x / (COS * K), LAT0 - z / K);
}

function cleanRiverNetwork(feats) {
  const order = feats
    .slice()
    .sort((a, b) => (b.properties.w1 || 0) - (a.properties.w1 || 0));
  const kept = [],
    out = new Map();
  const inter = (p, q, s, t2) => {
    const dx = q[0] - p[0],
      dy = q[1] - p[1],
      ex = t2[0] - s[0],
      ey = t2[1] - s[1],
      den = dx * ey - dy * ex;
    if (Math.abs(den) < 1e-12) return null;
    const u = ((s[0] - p[0]) * ey - (s[1] - p[1]) * ex) / den,
      v = ((s[0] - p[0]) * dy - (s[1] - p[1]) * dx) / den;
    return u >= 0 && u <= 1 && v >= 0 && v <= 1
      ? [p[0] + u * dx, p[1] + u * dy]
      : null;
  };
  order.forEach((f) => {
    let c = f.geometry.coordinates;
    outer: for (let i = 1; i < c.length; i++)
      for (const k of kept)
        for (let j = 1; j < k.length; j++) {
          const x = inter(c[i - 1], c[i], k[j - 1], k[j]);
          if (x && Math.hypot(x[0] - c[0][0], x[1] - c[0][1]) > 0.045) {
            c = c.slice(0, i).concat([x]);
            break outer;
          }
        }
    kept.push(c);
    out.set(f, { ...f, geometry: { ...f.geometry, coordinates: c } });
  });
  return feats.map((f) => out.get(f));
}

const riverHalfWidth = (p, t) => {
  if (p.isCanal) return mix(p.w0, p.w1, t) * 1.25;
  if (p.isEstuary) return mix(p.w0, p.w1, Math.pow(t, 1.15)) * 1.25;
  const estuaryFlare = 1.0 + 0.38 * Math.pow(t, 2.1);
  return Math.max(
    0.0098,
    mix(p.w0, p.w1, Math.pow(t, 1.25)) * 1.38 * estuaryFlare,
  );
};

function rasterRivers(allFeatures) {
  const rd = new Float32Array(NX * NY).fill(1);
  allFeatures.forEach((f) => {
    const c = f.geometry.coordinates,
      p = f.properties,
      cum = [0];
    for (let i = 1; i < c.length; i++)
      cum.push(
        cum[i - 1] + Math.hypot(c[i][0] - c[i - 1][0], c[i][1] - c[i - 1][1]),
      );
    const tot = cum[cum.length - 1] || 1;
    c.forEach((q, n) => {
      const w = riverHalfWidth(p, cum[n] / tot),
        R = w + 0.036,
        rc = Math.ceil(R / REG.cell);
      const ci = Math.round((q[0] - REG.lon0) / REG.cell),
        cj = Math.round((q[1] - REG.lat0) / REG.cell);
      for (let j = Math.max(0, cj - rc); j <= Math.min(NY - 1, cj + rc); j++) {
        for (
          let i = Math.max(0, ci - rc);
          i <= Math.min(NX - 1, ci + rc);
          i++
        ) {
          const d =
            Math.hypot(
              REG.lon0 + i * REG.cell - q[0],
              REG.lat0 + j * REG.cell - q[1],
            ) - w;
          const k = j * NX + i;
          if (d < rd[k]) rd[k] = d;
        }
      }
    });
  });
  return blur(rd);
}

function landM(lon, lat, s, p, isl, ridge) {
  const inl = 1 - Math.exp(-s / 0.45),
    dn = Math.hypot(lon - 105.0, lat - 11.0),
    up = 1 - smooth(0, 1.15, dn);
  let m = 0.18 + 1.1 * inl + 2.2 * up * up;
  m += (fbm(lon * 6.5, lat * 6.5, 11, 3) - 0.5) * 1.45 * inl;
  m += (fbm(lon * 38, lat * 38, 23, 3) - 0.5) * 0.55 * (0.3 + inl);
  const G = (cx, cy, r) =>
    Math.exp(-((lon - cx) ** 2 + (lat - cy) ** 2) / (r * r));
  m -=
    0.75 * G(105.85, 10.72, 0.3) +
    0.55 * G(105.3, 10.38, 0.2) +
    0.48 * G(104.98, 9.45, 0.3);
  if (ridge) {
    const a = lon * 0.62 - lat * 0.78,
      b = lon * 0.78 + lat * 0.62;
    const r = 1 - Math.abs(2 * vnoise(a * 52, b * 6.5, 3) - 1);
    m += 1.4 * r * r * smooth(0.03, 0.25, s) * (1 - smooth(0.5, 0.9, s));
  }
  m *= smooth(0, 0.045, s);
  for (const B of BUMPS) {
    const d = Math.hypot(lon - B[0], lat - B[1]),
      r = B[3] * 1.85;
    if (d < r * 3.2)
      m +=
        B[2] *
        Math.exp(-Math.pow(d / r, 2)) *
        (0.82 + 0.36 * fbm(lon * 55, lat * 55, 5, 2));
  }
  if (isl)
    m +=
      95 * smooth(0, 0.05, s) * (0.75 + 0.5 * fbm(lon * 48, lat * 48, 31, 2));
  if (m < 0.22) m = 0.22 - (0.22 - m) * 0.1;
  return Math.max(m, 0.06);
}

const C = {
  sand: hexRGB("#facc15"),
  teal: hexRGB("#06b6d4"),
  deep: hexRGB("#0369a1"),
  bank: hexRGB("#d97706"),
  coast: hexRGB("#fde047"),
  lowl: hexRGB("#4ade80"),
  forest: hexRGB("#16a34a"),
  forest2: hexRGB("#15803d"),
  rock: hexRGB("#78716c"),
  peak: hexRGB("#e7e5e4"),
};

function buildField(geo, riv) {
  const N = NX * NY,
    names = geo.features.map((f) => f.properties.province);
  const ridgeSet = new Set(
    ["Trà Vinh", "Sóc Trăng", "Bến Tre", "Tiền Giang"].map((n) =>
      names.indexOf(n),
    ),
  );

  const list = [{ id: ID_FOREIGN, rings: [FOREIGN] }];
  geo.features.forEach((f, i) =>
    polys(f.geometry).forEach((r) => list.push({ id: i, rings: r })),
  );

  const pid0 = rasterize(list),
    seaSeed = new Uint8Array(N),
    landSeed = new Uint8Array(N);
  for (let k = 0; k < N; k++) (pid0[k] < 0 ? seaSeed : landSeed)[k] = 1;
  const dS = chamfer(seaSeed),
    dL = chamfer(landSeed);
  let sd = new Float32Array(N);
  for (let k = 0; k < N; k++)
    sd[k] = (pid0[k] >= 0 ? dS[k] - 0.5 : -(dL[k] - 0.5)) * REG.cell;
  sd = blur(sd);

  const pid = new Uint8Array(N);
  for (let j = 0; j < NY; j++)
    for (let i = 0; i < NX; i++) {
      const k = j * NX + i;
      if (sd[k] <= 0) {
        pid[k] = ID_SEA;
        continue;
      }
      let p = pid0[k];
      if (p < 0 && sd[k] > 0.006) {
        for (let dj = -1; dj <= 1 && p < 0; dj++)
          for (let di = -1; di <= 1; di++) {
            const ii = i + di,
              jj = j + dj;
            if (ii < 0 || jj < 0 || ii >= NX || jj >= NY) continue;
            const q = pid0[jj * NX + ii];
            if (q >= 0 && q < 13) {
              p = q;
              break;
            }
          }
      }
      pid[k] = p >= 0 ? p : ID_SEA;
    }

  /* Chỉ giữ các nhánh sông Mê Kông; loại bỏ kênh đào và các sông ở Long An */
  const mekongOnly = riv.features.filter(
    (f) =>
      f.properties.kind !== "canal" && !EXCLUDED_RIVERS.has(f.properties.name),
  );
  const cleaned = cleanRiverNetwork(mekongOnly).filter(
    (f) => f.geometry.coordinates.length >= 2,
  );
  const prep = (f, canal) => {
    const sm = smoothPolyline(f.geometry.coordinates, 2);
    const tail = sm[sm.length - 1];
    const nearSea = !canal && tail && sampleGrid(sd, tail[0], tail[1]) < 0.16;
    const mergeEnd = !canal && tail && sampleGrid(sd, tail[0], tail[1]) > 0.02;
    return {
      ...f,
      properties: { ...f.properties, isCanal: canal, mergeEnd: !!mergeEnd },
      geometry: {
        ...f.geometry,
        coordinates: nearSea ? extendRiverMouth(sm, 0.065) : sm,
      },
    };
  };
  const allRivers = cleaned.map((f) => prep(f, false));
  const canals = [];
  const allWaterFeatures = [...allRivers, ...canals];
  const rd = rasterRivers(allWaterFeatures);

  let H = new Float32Array(N);
  const dep = new Float32Array(N),
    col = new Float32Array(N * 3),
    pad = new Float32Array(N * 2),
    hm = new Float32Array(N);

  for (let j = 0; j < NY; j++)
    for (let i = 0; i < NX; i++) {
      const k = j * NX + i,
        lon = REG.lon0 + i * REG.cell,
        lat = REG.lat0 + j * REG.cell,
        s = sd[k],
        p = pid[k],
        r = rd[k];
      let hv,
        mM = 0;
      if (s > 0) {
        const isl = p !== ID_FOREIGN && (lon < 104.45 || lat < 8.55);
        mM = landM(lon, lat, s, p, isl, ridgeSet.has(p));
        hv = vis(mM) * smooth(0.0, 0.022, s);
      } else {
        hv =
          -3.0 * (1 - Math.exp(Math.min(0, s) / 0.16)) +
          0.08 * (fbm(lon * 22, lat * 22, 41, 2) - 0.5) * smooth(0, 0.25, -s);
      }

      if (r < 0.048) {
        const wl = waterLevel(lon, lat, s),
          bed = wl - 0.65,
          rb = 0.022;
        const bankTop =
          hv +
          (s > 0.02
            ? 0.12 * Math.exp(-Math.max(r, 0) / 0.015) * smooth(0.02, 0.06, s)
            : 0);
        hv = Math.min(bankTop, bed + (bankTop - bed) * smooth(0, rb, r));
      }
      H[k] = hv;
      hm[k] = mM;
    }

  H = blur(blur(H));

  for (let j = 0; j < NY; j++)
    for (let i = 0; i < NX; i++) {
      const k = j * NX + i,
        lon = REG.lon0 + i * REG.cell,
        lat = REG.lat0 + j * REG.cell,
        s = sd[k],
        p = pid[k],
        r = rd[k];
      const hv = H[k],
        mM = hm[k];
      dep[k] = Math.max(0, -hv);
      let c;
      if (s <= 0) {
        const dd = Math.max(0, -hv);
        c = mixC(
          mixC(C.sand, C.teal, smooth(0, 0.9, dd)),
          C.deep,
          smooth(0.9, 2.8, dd),
        );
      } else if (p === ID_FOREIGN) {
        c = mixC(
          hexRGB("#c9cacc"),
          hexRGB("#a3a5a8"),
          0.35 + 0.65 * fbm(lon * 30, lat * 30, 61, 2),
        );
        if (mM > 60) c = mixC(c, hexRGB("#8b8d90"), smooth(60, 300, mM));
        if (mM > 450) c = mixC(c, hexRGB("#eeeeee"), smooth(450, 700, mM));
        if (r < 0.018) c = mixC(hexRGB("#9ea0a3"), c, smooth(0.0, 0.018, r));
      } else {
        c = C.lowl;
        if (mM > 8) c = mixC(C.forest, C.forest2, smooth(8, 85, mM));
        if (mM > 150) c = mixC(c, C.rock, smooth(150, 390, mM));
        if (mM > 450) c = mixC(c, C.peak, smooth(450, 700, mM));
        if (s < 0.032) c = mixC(C.coast, c, smooth(0.0, 0.032, s));
        if (r < 0.018) c = mixC(C.bank, c, smooth(0.0, 0.018, r));
      }
      col[3 * k] = c[0];
      col[3 * k + 1] = c[1];
      col[3 * k + 2] = c[2];

      let pv = 0;
      if (s > 0.01 && p < 13)
        pv =
          (1 - smooth(3, 7, mM)) *
          smooth(0.01, 0.03, s) *
          smooth(0.004, 0.016, r);
      const wob = fbm(lon * 9, lat * 9, 77, 2) * 2.2;
      pad[2 * k] = pv;
      pad[2 * k + 1] = hash2(
        Math.floor(lon * 36 + wob),
        Math.floor(lat * 36 + wob * 0.7),
        5,
      );
    }

  const bSeed = new Uint8Array(N);
  for (let j = 1; j < NY - 1; j++)
    for (let i = 1; i < NX - 1; i++) {
      const k = j * NX + i,
        p0 = pid[k];
      if (p0 === ID_SEA) continue;
      if (
        pid[k - 1] !== p0 ||
        pid[k + 1] !== p0 ||
        pid[k - NX] !== p0 ||
        pid[k + NX] !== p0
      )
        bSeed[k] = 1;
    }
  const dB = chamfer(bSeed);
  const padv = new Float32Array(N);
  for (let k = 0; k < N; k++) padv[k] = pad[2 * k] * smooth(0.25, 1.05, dB[k]);
  return {
    H,
    sd,
    rd,
    pid,
    dep,
    col,
    pad,
    padv,
    hm,
    names,
    smoothRivers: allRivers,
    canals,
  };
}

function buildRice(F, perCell) {
  const R = rng(1234),
    out = [];
  for (let j = 1; j < NY - 1; j++)
    for (let i = 1; i < NX - 1; i++) {
      const k = j * NX + i;
      if (F.pad[2 * k] < 0.12) continue;
      for (let n = 0; n < perCell; n++) {
        const u = R(),
          v = R(),
          lon = REG.lon0 + (i + u - 0.5) * REG.cell,
          lat = REG.lat0 + (j + v - 0.5) * REG.cell;
        if (R() > sampleGrid(F.padv, lon, lat) * 1.08) continue;
        const patch = F.pad[2 * k + 1];
        out.push([
          wx(lon),
          sampleGrid(F.H, lon, lat) - 0.02,
          wz(lat),
          R() * 6.283,
          R(),
          patch,
          F.pid[k],
        ]);
      }
    }
  for (let a = out.length - 1; a > 0; a--) {
    const b = Math.floor(R() * (a + 1));
    [out[a], out[b]] = [out[b], out[a]];
  }
  const pos = new Float32Array(out.length * 3),
    rnd = new Float32Array(out.length * 4);
  out.forEach((o, q) => {
    pos[3 * q] = o[0];
    pos[3 * q + 1] = o[1];
    pos[3 * q + 2] = o[2];
    rnd[4 * q] = o[3];
    rnd[4 * q + 1] = o[4];
    rnd[4 * q + 2] = o[5];
    rnd[4 * q + 3] = o[6];
  });
  return { pos, rnd, n: out.length };
}

function buildRibbon(f, F) {
  const rawC = f.geometry.coordinates,
    p = f.properties;
  const c = [];
  for (let i = 0; i < rawC.length - 1; i++) {
    const a = rawC[i],
      b = rawC[i + 1];
    const segs = Math.max(
      1,
      Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 0.004),
    );
    for (let s = 0; s < segs; s++) {
      const t = s / segs;
      c.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]);
    }
  }
  c.push(rawC[rawC.length - 1]);
  // làm mượt đường tim sông (giữ nguyên 2 đầu) để bờ sông cong mềm, không gãy khúc
  for (let pass = 0; pass < 16; pass++) {
    const q = c.map((v) => v.slice());
    for (let i = 1; i < c.length - 1; i++) {
      q[i][0] = (c[i - 1][0] + 2 * c[i][0] + c[i + 1][0]) / 4;
      q[i][1] = (c[i - 1][1] + 2 * c[i][1] + c[i + 1][1]) / 4;
    }
    for (let i = 0; i < c.length; i++) c[i] = q[i];
  }

  const n = c.length,
    cum = [0];
  for (let i = 1; i < n; i++)
    cum.push(
      cum[i - 1] + Math.hypot(c[i][0] - c[i - 1][0], c[i][1] - c[i - 1][1]),
    );
  const tot = cum[n - 1] || 1,
    pos = [],
    uv = [],
    al = [],
    idx = [];
  let len = 0;
  const isBr0 = p.kind === "branch";
  const smoothArr = (arr, passes) => {
    for (let ps = 0; ps < passes; ps++) {
      const q = arr.slice();
      for (let i = 1; i < arr.length - 1; i++)
        q[i] = (arr[i - 1] + 2 * arr[i] + arr[i + 1]) / 4;
      for (let i = 0; i < arr.length; i++) arr[i] = q[i];
    }
  };
  const WS = [],
    YS = [];
  for (let i = 0; i < n; i++) {
    const t = cum[i] / tot;
    const flare =
      (isBr0 ? 1 + 0.9 * (1 - smooth(0, 0.1, t)) : 1) *
      (p.mergeEnd ? 1 + 0.7 * smooth(0.9, 1, t) : 1);
    WS.push((riverHalfWidth(p, t) + 0.0052) * K * flare);
    const s0 = sampleGrid(F.sd, c[i][0], c[i][1]);
    YS.push(
      Math.max(
        waterLevel(c[i][0], c[i][1], s0) + 0.045,
        sampleGrid(F.H, c[i][0], c[i][1]) + 0.065,
      ),
    );
  }
  smoothArr(WS, 8);
  smoothArr(YS, 10);
  for (let i = 0; i < n; i++) {
    const a = c[Math.max(0, i - 1)],
      b = c[Math.min(n - 1, i + 1)];
    let dx = (b[0] - a[0]) * COS,
      dz = -(b[1] - a[1]);
    const l = Math.hypot(dx, dz) || 1;
    dx /= l;
    dz /= l;
    const t = cum[i] / tot;
    const isBr = p.kind === "branch";
    const w = WS[i];
    const x = wx(c[i][0]),
      z = wz(c[i][1]),
      s = sampleGrid(F.sd, c[i][0], c[i][1]);
    const y = YS[i];
    if (i) len += Math.hypot(x - pos[pos.length - 9], z - pos[pos.length - 7]);
    pos.push(x - dz * w, y, z + dx * w, x, y, z, x + dz * w, y, z - dx * w);
    uv.push(0, len, 0.5, len, 1, len);
    const seaBlend = s >= 0 ? 1 : 1 - smooth(0.01, 0.22, -s);
    const headBlend =
      smooth(0, isBr ? 0.14 : 0.05, t) * (p.mergeEnd ? smooth(1, 0.88, t) : 1);
    const a1 = seaBlend * headBlend;
    al.push(a1, a1, a1);
    if (i) {
      const r0 = 3 * (i - 1),
        r1 = 3 * i;
      idx.push(
        r0,
        r0 + 1,
        r1,
        r0 + 1,
        r1 + 1,
        r1,
        r0 + 1,
        r0 + 2,
        r1 + 1,
        r0 + 2,
        r1 + 2,
        r1 + 1,
      );
    }
  }
  return {
    pos: new Float32Array(pos),
    uv: new Float32Array(uv),
    al: new Float32Array(al),
    idx: new Uint32Array(idx),
  };
}

function borderLines(geo, F) {
  return geo.features.map((f) => {
    const segs = [];
    polys(f.geometry).forEach((rings) =>
      rings.forEach((r) => {
        const pts = [];
        for (let i = 1; i < r.length; i++) {
          const a = r[i - 1],
            b = r[i],
            n = Math.max(
              1,
              Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 0.01),
            );
          for (let q = 0; q < n; q++) {
            const t = q / n;
            pts.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]);
          }
        }
        for (let i = 0; i < pts.length; i++) {
          const a = pts[i],
            b = pts[(i + 1) % pts.length];
          if (
            a[0] < REG.lon0 ||
            a[0] > REG.lon1 ||
            a[1] < REG.lat0 ||
            a[1] > REG.lat1 ||
            b[0] < REG.lon0 ||
            b[0] > REG.lon1 ||
            b[1] < REG.lat0 ||
            b[1] > REG.lat1
          )
            continue;
          segs.push(
            wx(a[0]),
            Math.max(0.05, sampleGrid(F.H, a[0], a[1])) + 0.1,
            wz(a[1]),
            wx(b[0]),
            Math.max(0.05, sampleGrid(F.H, b[0], b[1])) + 0.1,
            wz(b[1]),
          );
        }
      }),
    );
    return new Float32Array(segs);
  });
}

/* Ranh giới quốc gia Việt Nam – Campuchia (giữa 13 tỉnh ĐBSCL với Campuchia ở phía Bắc/Tây Bắc) */
function countryBorderLines(F) {
  const segs = [];
  const pushSeg = (lonA, latA, lonB, latB) => {
    // Loại trừ ranh giới hành chính nội địa giữa Long An/Tiền Giang với TP.HCM/Đông Nam Bộ ở phía Đông (lon >= 106.56)
    const midLon = 0.5 * (lonA + lonB);
    if (midLon >= 106.18) return;
    const hA = Math.max(0.05, sampleGrid(F.H, lonA, latA)) + 0.22;
    const hB = Math.max(0.05, sampleGrid(F.H, lonB, latB)) + 0.22;
    segs.push(wx(lonA), hA, wz(latA), wx(lonB), hB, wz(latB));
  };

  for (let j = 1; j < NY - 1; j++) {
    for (let i = 1; i < NX - 1; i++) {
      const k = j * NX + i;
      const p0 = F.pid[k];
      if (p0 >= 13) continue; // chỉ xét ô thuộc lãnh thổ Việt Nam (0..12)

      // Cạnh phải tiếp giáp Campuchia (ID_FOREIGN)
      if (F.pid[k + 1] === ID_FOREIGN) {
        const lon = REG.lon0 + (i + 0.5) * REG.cell;
        const lat0 = REG.lat0 + (j - 0.5) * REG.cell;
        const lat1 = REG.lat0 + (j + 0.5) * REG.cell;
        pushSeg(lon, lat0, lon, lat1);
      }
      // Cạnh trái tiếp giáp Campuchia
      if (F.pid[k - 1] === ID_FOREIGN) {
        const lon = REG.lon0 + (i - 0.5) * REG.cell;
        const lat0 = REG.lat0 + (j - 0.5) * REG.cell;
        const lat1 = REG.lat0 + (j + 0.5) * REG.cell;
        pushSeg(lon, lat0, lon, lat1);
      }
      // Cạnh trên tiếp giáp Campuchia
      if (F.pid[k + NX] === ID_FOREIGN) {
        const lon0 = REG.lon0 + (i - 0.5) * REG.cell;
        const lon1 = REG.lon0 + (i + 0.5) * REG.cell;
        const lat = REG.lat0 + (j + 0.5) * REG.cell;
        pushSeg(lon0, lat, lon1, lat);
      }
      // Cạnh dưới tiếp giáp Campuchia
      if (F.pid[k - NX] === ID_FOREIGN) {
        const lon0 = REG.lon0 + (i - 0.5) * REG.cell;
        const lon1 = REG.lon0 + (i + 0.5) * REG.cell;
        const lat = REG.lat0 + (j - 0.5) * REG.cell;
        pushSeg(lon0, lat, lon1, lat);
      }
    }
  }
  return new Float32Array(segs);
}

if (typeof module !== "undefined")
  module.exports = {
    NX,
    NY,
    REG,
    wx,
    wz,
    CELL_X,
    CELL_Z,
    K,
    COS,
    LON0,
    LAT0,
    buildField,
    buildRice,
    buildRibbon,
    borderLines,
    countryBorderLines,
    sampleGrid,
    sampleXZ,
    vis,
    waterLevel,
    polys,
    rng,
    smooth,
    mix,
  };
