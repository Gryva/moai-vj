uniform float uTime;
uniform vec4 uAudio;
uniform float uMix;
uniform vec4 uP;
layout(location = 0) out vec4 fragColor;
float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vnoise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
  return mix(mix(hash(i), hash(i+vec2(1,0)), f.x), mix(hash(i+vec2(0,1)), hash(i+vec2(1,1)), f.x), f.y); }
float fbm(vec2 p){ float v = 0.0, a = 0.5; for(int i=0;i<5;i++){ v += a*vnoise(p); p *= 2.03; a *= 0.5; } return v; }
float gA = 0.0, gA1 = -1.0;   // alpha follows the samples, so a single layer keeps its see-through parts through the effect
vec3 tex(vec2 uv){ vec4 t = texture(sTD2DInputs[0], clamp(uv, 0.0, 1.0)); if (gA1 < 0.0) gA1 = t.a; gA = max(gA, t.a); return t.rgb; }
vec3 texK(vec2 uv){ return texture(sTD2DInputs[0], clamp(uv, 0.0, 1.0)).rgb; }
vec4 outc(vec2 uv0, vec3 c){ vec3 o = mix(texK(uv0), c, uMix);
  float a = min(gA, max(max(gA1, 0.0), max(o.r, max(o.g, o.b))));
  return vec4(o, clamp(mix(texture(sTD2DInputs[0], clamp(uv0, 0.0, 1.0)).a, a, uMix), 0.0, 1.0)); }
float luma(vec3 c){ return dot(c, vec3(0.299, 0.587, 0.114)); }
vec3 hsv(float h, float s, float v){ vec3 k = clamp(abs(mod(h*6.0 + vec3(0,4,2), 6.0) - 3.0) - 1.0, 0.0, 1.0); return v * mix(vec3(1.0), k, s); }
vec2 PX(){ return uTD2DInfos[0].res.xy; }
vec2 RES(){ return uTD2DInfos[0].res.zw; }

vec3 rgb2hsv(vec3 c){ vec4 K = vec4(0.0, -1.0/3.0, 2.0/3.0, -1.0); vec4 p = mix(vec4(c.bg, K.wz), vec4(c.gb, K.xy), step(c.b, c.g)); vec4 q = mix(vec4(p.xyw, c.r), vec4(c.r, p.yzx), step(p.x, c.r)); float d = q.x - min(q.w, q.y); float e = 1.0e-10; return vec3(abs(q.z + (q.w - q.y) / (6.0 * d + e)), d / (q.x + e), q.x); }
float ASP(){ vec2 r = RES(); return r.x / r.y; }
#define OUT(c) fragColor = TDOutputSwizzle(outc(vUV.st, (c)))

vec3 compl(vec3 c){ vec3 h = rgb2hsv(c); return hsv(fract(h.x + 0.5), max(h.y, 0.55), max(h.z, 0.25)); }
float bayer4(vec2 p){ ivec2 q = ivec2(mod(p, 4.0)); int m[16] = int[16](0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5); return (float(m[q.y * 4 + q.x]) + 0.5) / 16.0; }
vec3 areaFx(int m, vec2 uv, vec2 ctr, vec2 px){             // the effect a closed cell / a dot gets
  vec3 c = texK(uv);
  if (m == 0) return compl(c);
  if (m == 1) return vec3(1.0) - c;
  if (m == 2) { float th = bayer4(gl_FragCoord.xy / 3.0); return floor(compl(c) * 2.0 + th) / 2.0; }
  if (m == 3) { vec2 b = px * 18.0; return texK((floor(uv / b) + 0.5) * b); }
  if (m == 4) return vec3(texK(uv + vec2(px.x * 10.0, 0)).r, c.g, texK(uv - vec2(px.x * 10.0, 0)).b);
  if (m == 5) return texK(ctr + (uv - ctr) * 0.45);                                   // zoomed in
  if (m == 6) { float l = luma(c); return hsv(0.66 - l * 0.7, 1.0, 0.35 + l); }        // thermal
  return vec3(luma(c)) * vec3(1.0, 0.95, 0.85);                                        // old film mono
}
// GRID: lines slide right and down, each its own thickness and colour, fading in and out; where four lines close a cell, the cell gets an effect until a line goes. uP.x = how many lines
float life(float k, float t, float seed){                   // 0..1: is this line there right now
  float h = hash(vec2(k, seed)); float ph = fract(t * (0.05 + 0.08 * h) + hash(vec2(seed, k * 1.7)));
  return smoothstep(0.0, 0.08, ph) * (1.0 - smoothstep(0.55, 0.65, ph));
}
float linePos(float k, float w, float seed){ return (k + 0.1 + 0.8 * hash(vec2(k * 3.1, seed + 1.0))) * w; }
void main(){
  vec2 uv = vUV.st; vec3 base = tex(uv); vec2 R = RES(); float as = R.x / R.y; vec2 px = 1.0 / R; float t = uTime; vec4 au = uAudio;
  float n = clamp(uP.x, 0.0, 1.0);
  float wx = mix(0.22, 0.07, n), wy = wx * as;                // slot width (one possible line per slot)
  float u = uv.x - t * 0.035, v = (1.0 - uv.y) - t * 0.028;    // lines travel right and down
  float kx = floor(u / wx), ky = floor(v / wy);
  vec3 c = base; float ink = 0.0; vec3 inkc = vec3(1.0);
  // nearest living line on each side of this pixel
  float L = -1e9, Rr = 1e9, T = -1e9, B = 1e9, lL = 0.0, lR = 0.0, lT = 0.0, lB = 0.0, iL = 0.0, iR = 0.0, iT = 0.0, iB = 0.0;
  for (int j = -4; j <= 4; j++){
    float k = kx + float(j), p = linePos(k, wx, 1.0), a = life(k, t, 1.0);
    if (a > 0.5) { if (p <= u && p > L) { L = p; lL = a; iL = k; } if (p > u && p < Rr) { Rr = p; lR = a; iR = k; } }
    float th = (1.0 + 6.0 * pow(hash(vec2(k, 7.0)), 3.0)) * px.x;                // thickness 1-7 px, mostly thin
    float d = abs(u - p);
    float ln = (1.0 - smoothstep(th * 0.5, th * 0.5 + px.x, d)) * a;
    if (ln > ink) { ink = ln; inkc = hash(vec2(k, 2.0)) < 0.35 ? vec3(1.0) : hsv(hash(vec2(k, 5.0)), 0.75, 1.0); }
    float k2 = ky + float(j), p2 = linePos(k2, wy, 9.0), a2 = life(k2, t, 9.0);
    if (a2 > 0.5) { if (p2 <= v && p2 > T) { T = p2; lT = a2; iT = k2; } if (p2 > v && p2 < B) { B = p2; lB = a2; iB = k2; } }
    float th2 = (1.0 + 6.0 * pow(hash(vec2(k2, 17.0)), 3.0)) * px.y;
    float d2 = abs(v - p2);
    float ln2 = (1.0 - smoothstep(th2 * 0.5, th2 * 0.5 + px.y, d2)) * a2;
    if (ln2 > ink) { ink = ln2; inkc = hash(vec2(k2, 12.0)) < 0.35 ? vec3(1.0) : hsv(hash(vec2(k2, 15.0)), 0.75, 1.0); }
  }
  bool closed = L > -1e8 && Rr < 1e8 && T > -1e8 && B < 1e8;
  if (closed){
    vec2 id = vec2(iL * 13.0 + iR, iT * 7.0 + iB);
    float pick = hash(id);
    if (pick < mix(0.35, 0.6, n)){
      float a = min(min(lL, lR), min(lT, lB));
      vec2 ctr = vec2((L + Rr) * 0.5 + t * 0.035, 1.0 - ((T + B) * 0.5 + t * 0.028));
      vec3 e = areaFx(int(hash(id * 1.7) * 8.0), uv, ctr, px);
      c = mix(c, e, smoothstep(0.5, 0.9, a) * (0.85 + au.w * 0.15));
    }
  }
  c = mix(c, inkc, clamp(ink, 0.0, 1.0));
  OUT(c);
}
