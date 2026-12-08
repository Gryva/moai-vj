// NOISE SOURCE  a generated background: 9 kinds (8 = aurora), colours, movement, warp, detail, reacting to the music.
// uN1 = (kind 0 smooth 1 clouds 2 ridges 3 cells 4 marble 5 waves 6 static 7 plasma, scale, speed, detail 1-8)
// uN2 = (warp, contrast, direction degrees, music)   uN3 = (colour mode 0 two 1 three 2 rainbow 3 mono, brightness, seed, steps 0 = smooth)
// uC1 / uC2 / uC3 = the colours (dark -> mid -> light)   uT.x = time   uA = audio (low, mid, high, kick)
uniform vec4 uT; uniform vec4 uA; uniform vec4 uN1; uniform vec4 uN2; uniform vec4 uN3; uniform vec4 uC1; uniform vec4 uC2; uniform vec4 uC3;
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
// AURORA: curtains of light along wavy horizontal lines, vertical rays rising from a bright lower edge,
// green at the edge -> violet / pink higher up (uC2 -> uC3) over a deep night sky (uC1) with stars.
// scale = how wide the folds are, speed, detail = how many curtains (1-8), warp = how much they fold, contrast = ray sharpness,
// direction = ray lean, music = pulses with the bass / kick, brightness.
vec3 aurora(vec2 uv, float asp, float t, int nl){
  float lean = sin(radians(uN2.z)) * 0.7, sc = max(0.2, uN1.y) * 0.35, fold = 0.35 + uN2.x * 0.9, sharp = clamp(uN2.y, 0.3, 3.0);
  float pulse = 1.0 + (uA.x * 0.6 + uA.w * 0.5) * uN2.w;
  vec3 sky = mix(uC1.rgb * 0.35, uC1.rgb * 1.2, smoothstep(0.0, 1.0, uv.y));     // darker at the horizon
  vec3 col = vec3(0.0);
  for (int k = 0; k < 8; k++) {
    if (k >= nl) break;
    float fk = float(k), dep = 1.0 / (1.0 + fk * 0.55);                 // further curtains: thinner, dimmer, a bit bluer
    float x = (uv.x - 0.5) * asp / sc + fk * 7.13;
    float base = 0.22 + fk * 0.1 + fold * 0.16 * (fbm(vec2(x * 0.22 + t * 0.035 * (1.0 + fk * 0.3), fk * 3.7 + t * 0.02), 4) - 0.5) * 2.0
               + 0.05 * sin(x * 0.5 + t * 0.11 + fk * 2.0);
    float d = uv.y - base;                                               // > 0 above the bright edge
    if (d < -0.16) continue;
    float xs = x + d * lean * 3.0;                                       // rays lean
    float ray = vn(vec2(xs * 9.0, d * 1.4 - t * 0.25 + fk * 5.0)) * 0.6 + vn(vec2(xs * 23.0, d * 2.5 - t * 0.4)) * 0.4;
    ray = pow(ray, 1.6 + sharp * 1.4);
    float pat = smoothstep(0.3, 0.72, fbm(vec2(x * 0.3 - t * 0.05, fk * 1.9 + t * 0.03), 4)); pat = mix(pat, pat * pat, 0.5);   // curtains come and go: dark gaps between the folds
    float hgt = 0.18 + 0.22 * fbm(vec2(x * 0.5, fk + t * 0.04), 3);                                    // how tall the rays reach
    float lower = smoothstep(-0.14, 0.01, d); lower *= lower;            // soft fade below the hem (no hard hill line)
    float body = lower * exp(-max(d, 0.0) / hgt) * (0.14 + 2.4 * ray) * pat;
    float edge = exp(-abs(d) * 55.0) * (0.4 + ray) * pat;            // the bright lower hem
    float up = smoothstep(0.02, hgt * 1.1, d);
    float haze = exp(-abs(d - 0.02) * 11.0) * pat;                    // soft glow around the hem
    vec3 pink = mix(uC3.rgb, vec3(1.0, 0.3, 0.75), 0.6);           // green hem -> pink middle -> violet top
    vec3 c = up < 0.5 ? mix(uC2.rgb, pink, smoothstep(0.15, 0.5, up) * 0.7) : mix(mix(uC2.rgb, pink, 0.7), uC3.rgb, (up - 0.5) * 2.0);
    c = mix(c, vec3(0.1, 0.55, 0.9) * length(c) * 0.6, (1.0 - dep) * 0.4);
    col += (c * body + mix(uC2.rgb, vec3(0.85, 1.0, 0.7), 0.3) * edge * 0.8 + uC2.rgb * haze * 0.35) * dep * pulse;
  }
  vec2 sg = uv * vec2(asp, 1.0) * 140.0; vec2 si = floor(sg); float sr = h1(si);                     // stars, twinkling, dimmed behind the light
  float st = step(0.985, sr) * smoothstep(0.5, 0.0, length(fract(sg) - 0.5 - (h2(si) - 0.5) * 0.6)) * (0.5 + 0.5 * sin(t * 3.0 + sr * 60.0));
  vec3 o = sky + col + vec3(st) * 0.8 * smoothstep(0.08, 0.6, uv.y) * (1.0 - clamp(length(col) * 1.5, 0.0, 1.0));
  float l = max(max(o.r, o.g), o.b), tl = 1.0 - exp(-l * 2.1);           // soft highlights that keep the colour saturated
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
