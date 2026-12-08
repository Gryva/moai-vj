// NOISE SOURCE  a generated background: 9 kinds (8 = aurora), colours, movement, warp, detail, reacting to the music.
// uN1 = (kind 0 smooth 1 clouds 2 ridges 3 cells 4 marble 5 waves 6 static 7 plasma, scale, speed, detail 1-8)
// uN2 = (warp, contrast, direction degrees, music)   uN3 = (colour mode 0 two 1 three 2 rainbow 3 mono, brightness, seed, steps 0 = smooth)
// uC1 / uC2 / uC3 = the colours (dark -> mid -> light)   uT.x = time   uA = audio (low, mid, high, kick)
uniform vec4 uT; uniform vec4 uA; uniform vec4 uN1; uniform vec4 uN2; uniform vec4 uN3; uniform vec4 uC1; uniform vec4 uC2; uniform vec4 uC3;
uniform vec4 uN4; uniform vec4 uN5; uniform vec4 uN6; uniform vec4 uN7; uniform vec4 uN8; uniform vec4 uN9;   // aurora only: uN9.x = ray curve; uN6 = clouds (amount, opacity, size, movement), uN7 = (sky rotation, moon brightness, moon every min, moon stays min), uN8 = (moon size, moon start, perspective, light from); (roughness, bottom glow, ray height, ray thinness), (stars, bottom softness, sway amount, sway speed)
layout(location = 0) out vec4 fragColor;
float h1(vec2 p){ vec3 q = fract(vec3(p.xyx) * 0.1031 + uN3.z * 0.0173); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }   // stable hash: no blocky seams
vec2 h2(vec2 p){ vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973) + uN3.z * 0.0173); q += dot(q, q.yzx + 33.33); return fract((q.xx + q.yz) * q.zy); }
float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(h1(i), h1(i + vec2(1, 0)), f.x), mix(h1(i + vec2(0, 1)), h1(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p, int oc){ float v = 0.0, a = 0.5, n = 0.0; for (int i = 0; i < 8; i++) { if (i >= oc) break; v += a * vn(p); n += a; p = p * 2.03 + 11.7; a *= 0.5; } return v / n; }
float ridge(vec2 p, int oc){ float v = 0.0, a = 0.5, n = 0.0; for (int i = 0; i < 8; i++) { if (i >= oc) break; float r = 1.0 - abs(vn(p) * 2.0 - 1.0); v += a * r * r; n += a; p = p * 2.07 + 5.3; a *= 0.5; } return v / n; }
float cells(vec2 p, float t){ vec2 i = floor(p), f = fract(p); float d = 8.0;
  for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 g = vec2(x, y), o = h2(i + g); o = 0.5 + 0.5 * sin(t + 6.2831 * o); d = min(d, length(g + o - f)); }
  return clamp(d, 0.0, 1.0); }
// AURORA, seen from below looking up: rays run toward a vanishing point above the picture, the curtains are arcs around it
// with a bright green lower hem (uC2) that turns pink, then violet (uC3) higher up, over a near-black night sky (uC1) with stars.
// scale = how wide the folds are, speed, detail = how many curtains (1-8), warp = how much they fold,
// contrast = colour strength (how vivid the green / pink / violet are), direction = where the vanishing point sits (lean), music, brightness.
vec3 aurora(vec2 uv, float asp, float t, int nl){
  float lean = sin(radians(uN2.z)) * 0.9, sc = max(0.2, uN1.y), fold = 0.35 + uN2.x * 0.9, vivid = clamp(uN2.y, 0.2, 4.0);
  float rough = clamp(uN4.x, 0.0, 1.0), glow = max(uN4.y, 0.0), tall = clamp(uN4.z, 0.2, 2.5), thin = clamp(uN4.w, 0.3, 3.0);
  float stars = clamp(uN5.x, 0.0, 1.0), soft = clamp(uN5.y, 0.0, 1.0), sway = clamp(uN5.z, 0.0, 2.0), ts = t * uN5.w;
  float pulse = 1.0 + (uA.x * 0.7 + uA.w * 0.6) * uN2.w;
  vec2 q = vec2((uv.x - 0.5) * asp, uv.y);
  float persp = clamp(uN8.z, 0.0, 1.0), Vy = mix(7.0, 1.9, persp), curve = uN9.x;         // perspective: far vanishing point = rays nearly parallel, near = strongly converging
  vec2 V = vec2(clamp(uN8.w, -1.0, 1.0) * asp * 0.6, Vy);               // vanishing point above the picture: we look up into the light
  float wx = (vn(vec2(ts * 0.045, 3.1)) * 0.7 + vn(vec2(ts * 0.11, 8.7)) * 0.3) * 2.0 - 1.0;          // a slow wander across the whole sky...
  float wy = vn(vec2(ts * 0.06, 5.3)) * 2.0 - 1.0;
  V += sway * vec2(asp * 0.42 * wx * (0.6 + 0.4 * Vy / 1.9), 0.2 * wy * Vy / 1.9);                           // ...so the light comes from a different side over time
  float tilt = 0.09 * clamp(V.x / (asp * 0.3), -1.4, 1.4) + 0.035 * sway * sin(ts * 0.105 + 2.0);    // per unit across the sky   // the curtain sweeps up toward wherever the light comes from
  vec2 dv = q - V; float r = length(dv), th = atan(dv.x, -dv.y);
  vec3 sky = mix(uC1.rgb * 0.12, uC1.rgb * 0.75, smoothstep(0.0, 1.0, uv.y));
  vec3 col = vec3(0.0);
  for (int k = 0; k < 8; k++) {
    if (k >= nl) break;
    float fk = float(k), dep = 1.0 / (1.0 + fk * 0.45);
    float d0 = max((Vy - (0.1 + fk * 0.15)) - r, 0.0);                    // roughly how far up this curtain we are
    float thb = th - curve * 0.6 * pow(d0, 1.4) / Vy;   // rays bend as they rise (ray curve)
    float sx = thb * Vy, x = sx * 1.9 / sc + fk * 7.13;                   // position along the curtain
    float xr = x + t * 0.14 * (fk + 1.0);                                // rays drift along the curtain
    float r0 = Vy - (0.1 + fk * 0.15) + fold * 0.13 * (fbm(vec2(x * 0.45 + t * 0.09 * (1.0 + fk * 0.35), fk * 3.7 + t * 0.05), 4) - 0.5) * 2.0
             + 0.035 * sin(x * 1.3 + t * 0.6 + fk * 2.0) - sx * tilt;
    r0 -= rough * (0.07 * (vn(vec2(xr * 7.0 * thin, fk * 9.0 + t * 0.2)) - 0.5) + 0.016 * (vn(vec2(xr * 23.0 * thin, fk * 4.0)) - 0.5));   // ragged bottom: every ray starts a bit higher or lower
    float d = r0 - r;                                                     // 0 = where this ray starts (its brightest point), > 0 = higher up
    float kb = mix(110.0, 14.0, soft);                                    // how quickly the light dies below the bottom
    if (d * kb < -6.0) continue;
    float ray = vn(vec2(xr * 11.0 * thin, d * 1.1 - t * 0.1 + fk * 5.0)) * 0.6 + vn(vec2(xr * 29.0 * thin - t * 0.25, d * 2.0 - t * 0.14)) * 0.4;   // slow along the ray: no zipping
    ray = pow(ray, 1.4 + thin * 1.2);
    float clump = 0.35 + 1.3 * pow(vn(vec2(xr * 3.2, fk * 2.3 + t * 0.15)), 1.5);                        // bundles of brighter rays
    float grain = 1.0 + rough * 0.35 * (vn(vec2(xr * 90.0, d * 25.0 - t * 0.15)) - 0.5);                          // fine streaks along the rays
    float pat = smoothstep(0.3, 0.72, fbm(vec2(x * 0.32 - t * 0.12, fk * 1.9 + t * 0.07), 4)); pat = mix(pat, pat * pat, 0.5);
    float H = (0.2 + 0.32 * fbm(vec2(x * 0.6, fk + t * 0.08), 3)) * tall * mix(1.7, 1.0, persp);   // rays reach up toward the top                                // how far up the light reaches
    float prof = d >= 0.0 ? exp(-d / H) * (1.0 + glow * 1.4 * exp(-d / (H * 0.22))) : exp(d * kb) * (1.0 + glow * 1.4);   // brightest at the bottom, fading up
    float I = prof * (0.12 + 2.4 * ray) * clump * grain * pat;
    float up = clamp(smoothstep(0.0, H * 1.6, d) + fk * 0.12, 0.0, 1.0);
    vec3 pink = mix(uC3.rgb, vec3(1.0, 0.15, 0.72), 0.65);
    vec3 c = up < 0.45 ? mix(uC2.rgb, pink, smoothstep(0.1, 0.45, up)) : mix(pink, uC3.rgb, smoothstep(0.45, 0.9, up));
    c = mix(c, mix(uC2.rgb, vec3(0.9, 1.0, 0.75), 0.45), exp(-max(d, 0.0) / (H * 0.12)) * 0.35 * min(glow, 1.5));   // the very bottom burns a lighter lime
    c = mix(c, vec3(0.05, 0.6, 0.85) * length(c) * 0.6, (1.0 - dep) * 0.35);
    col += c * I * dep * pulse;
  }
  float lc = dot(col, vec3(0.299, 0.587, 0.114)); col = max(mix(vec3(lc), col, 0.55 + vivid * 0.45), 0.0);
  float mA = 0.0, mDisc = 0.0, mHalo = 0.0;                               // THE MOON: comes up every N minutes, crosses the sky on an arc, stays M minutes
  vec3 mCol = vec3(0.0);
  if (uN7.y > 0.001) {
    float per = max(uN7.z, 1.0) * 60.0, stay = clamp(uN7.w, 0.5, uN7.z) * 60.0, ph = mod(t - uN8.y, per);
    if (ph < stay) {
      float pm = ph / stay; mA = smoothstep(0.0, 0.07, pm) * smoothstep(1.0, 0.93, pm) * uN7.y;
      vec2 mp = vec2((mix(-0.1, 1.1, pm) - 0.5) * asp, 0.48 + 0.36 * sin(3.14159 * pm));
      float R = 0.055 * max(uN8.x, 0.2), dm = length(q - mp);
      vec2 lc = (q - mp) / R;
      mDisc = smoothstep(R, R * 0.97, dm);
      float maria = smoothstep(0.45, 0.68, fbm(lc * 1.6 + 3.0, 4)), crat = fbm(lc * 6.0 + 9.0, 4);
      float limb = sqrt(max(0.0, 1.0 - dot(lc, lc)));                    // a little darker toward the edge, like a ball
      mCol = vec3(1.0, 0.98, 0.92) * (0.72 + 0.28 * limb) * (1.0 - maria * 0.32) * (0.9 + 0.2 * crat);
      mHalo = (exp(-max(dm - R, 0.0) / (R * 0.9)) * 0.35 + exp(-max(dm - R, 0.0) / (R * 6.0)) * 0.12) * (1.0 - mDisc);
    }
  }
  float st = 0.0;                                                        // stars: two layers, every star its own size and brightness, steady
  vec2 pole = vec2(-asp * 0.35, 1.45), sq = q - pole;                    // the sky turns around a point up left, at the real speed of the Earth (15 degrees an hour)
  float ra = t * 0.0000727 * max(uN7.x, 0.0), cr = cos(ra), sr0 = sin(ra);
  sq = vec2(cr * sq.x - sr0 * sq.y, sr0 * sq.x + cr * sq.y) + pole;
  vec2 suv = vec2(sq.x / asp + 0.5, sq.y);
  for (int L = 0; L < 2; L++) {
    float dens = L == 0 ? 90.0 : 210.0, keep = (L == 0 ? 0.03 : 0.06) * stars;
    vec2 sg = suv * vec2(asp, 1.0) * dens + float(L) * 17.3; vec2 si = floor(sg); float sr = h1(si + float(L) * 41.0);
    if (sr > 1.0 - keep) {
      float k = (sr - (1.0 - keep)) / max(keep, 1e-4);                   // 0..1 within the stars that exist
      float sz = mix(0.08, L == 0 ? 0.36 : 0.16, pow(fract(sr * 91.7), 2.0)), br = mix(0.3, 1.4, pow(fract(sr * 53.3), 2.5)) * (L == 0 ? 1.0 : 0.55);
      float sm = 0.78 + 0.22 * sin(uT.x * mix(0.25, 0.9, fract(sr * 17.9)) + sr * 113.0) * (0.6 + 0.4 * sin(uT.x * mix(0.11, 0.4, fract(sr * 7.3)) + sr * 29.0));   // smoulder: slow, each star its own pace
      st += br * sm * smoothstep(sz, 0.0, length(fract(sg) - 0.5 - (h2(si) - 0.5) * 0.7));
    }
  }
  vec3 o = sky + col + vec3(0.9, 0.95, 1.0) * st * (1.0 - mDisc * mA) * (1.0 - clamp(mHalo * mA * 2.0, 0.0, 0.8)) * smoothstep(0.05, 0.5, uv.y) * (1.0 - clamp(length(col) * 1.5, 0.0, 1.0));
  o = mix(o, mCol + col * 0.35, mDisc * mA) + vec3(0.55, 0.65, 0.85) * mHalo * mA;   // the aurora is in front of the moon, so its light still shows over it
  float camt = clamp(uN6.x, 0.0, 1.0);
  if (camt > 0.001) {                                                    // night clouds: drift across, hide the stars and the light, glow a little at their edges
    float csz = max(uN6.z, 0.1), tc = t * uN6.w;
    vec2 pc = q * 1.8 / csz + vec2(tc * 0.05, tc * 0.006);
    float cn = fbm(pc + (vec2(fbm(pc * 0.6 - tc * 0.02, 3), fbm(pc * 0.6 + 4.7 + tc * 0.015, 3)) - 0.5) * 1.6, 5);
    float th0 = 0.72 - camt * 0.5, cov = smoothstep(th0, th0 + 0.22, cn) * clamp(uN6.y, 0.0, 1.0);
    float thick = smoothstep(th0, th0 + 0.35, cn);
    vec3 lit = col * mix(0.75, 0.25, thick) + uC2.rgb * 0.05 * (0.4 + uv.y);   // lit by the aurora (thin edges glow most) and faint sky light
    vec3 cc = uC1.rgb * 1.3 + vec3(0.03, 0.034, 0.048) * (1.0 - thick * 0.5) + lit;
    cc += vec3(0.7, 0.75, 0.85) * mHalo * mA * mix(1.6, 0.5, thick);      // moonlit cloud edges
    o = mix(o, cc, cov);
  }
  float l = max(max(o.r, o.g), o.b), tl = 1.0 - exp(-l * 2.1);
  return o * (tl / max(l, 1e-4));
}
vec3 rainbow(float t){ return 0.5 + 0.5 * cos(6.2831 * (t + vec3(0.0, 0.33, 0.67))); }
void main(){
  vec2 uv = vUV.st; vec2 res = uTDOutputInfo.res.zw; float asp = res.x / res.y;
  int kind = int(uN1.x + 0.5); int oc = int(clamp(uN1.w, 1.0, 8.0) + 0.5);
  float mus = uN2.w, t = uT.x * uN1.z * (1.0 + uA.x * mus * 0.8);
  if (kind == 8) { fragColor = TDOutputSwizzle(vec4(clamp(aurora(uv, asp, uT.x * uN1.z, oc) * uN3.y, 0.0, 1.0), 1.0)); return; }
  float an = radians(uN2.z); vec2 dir = vec2(cos(an), sin(an));
  vec2 p = (uv - 0.5) * vec2(asp, 1.0) * uN1.y * (1.0 - uA.w * mus * 0.06) + dir * t;
  if (uN2.x > 0.001) p += uN2.x * (vec2(fbm(p * 0.7 + t * 0.3, 4), fbm(p * 0.7 + 9.1 - t * 0.3, 4)) - 0.5) * 3.0;   // warp: the pattern swirls into itself
  float v;
  if (kind == 0) v = vn(p + t * 0.2);
  else if (kind == 1) v = fbm(p, oc);
  else if (kind == 2) v = ridge(p, oc);
  else if (kind == 3) v = cells(p, t * 2.0);
  else if (kind == 4) v = 0.5 + 0.5 * sin(p.x * 2.0 + fbm(p, oc) * 9.0);
  else if (kind == 5) v = 0.5 + 0.5 * sin((p.x * dir.x + p.y * dir.y) * 3.0 + fbm(p * 0.5, oc) * 4.0 - t * 3.0);
  else if (kind == 6) v = h1(floor(uv * res / max(1.0, 6.0 - uN1.y)) + floor(uT.x * 24.0));
  else v = 0.5 + 0.25 * (sin(p.x * 1.7 + t) + sin(p.y * 2.3 - t * 1.3) + sin((p.x + p.y) * 1.1 + t * 0.7) + sin(length(p) * 2.0 - t)) * 0.5;
  v = clamp((v - 0.5) * uN2.y + 0.5, 0.0, 1.0);                     // contrast
  if (uN3.w > 0.5) v = floor(v * uN3.w + 0.5) / uN3.w;              // steps: flat bands
  v = clamp(v + uA.w * mus * 0.15 * v, 0.0, 1.0);
  int cm = int(uN3.x + 0.5); vec3 c;
  if (cm == 0) c = mix(uC1.rgb, uC2.rgb, v);
  else if (cm == 1) c = v < 0.5 ? mix(uC1.rgb, uC2.rgb, v * 2.0) : mix(uC2.rgb, uC3.rgb, v * 2.0 - 1.0);
  else if (cm == 2) c = rainbow(v + t * 0.05) * (0.25 + 0.75 * v);
  else c = vec3(v);
  c *= uN3.y;
  fragColor = TDOutputSwizzle(vec4(clamp(c, 0.0, 1.0), 1.0));
}
