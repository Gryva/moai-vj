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

// BLOB TRACK overlay: boxes lock onto the brightest spots, thin lines link them. uP.x = how many (0..1)
float cellL(vec2 c, vec2 G){ vec2 uv = (c + 0.5) / G; return luma(texK(uv) * 0.5 + texK(uv + 0.25 / G) * 0.25 + texK(uv - 0.25 / G) * 0.25); }
bool pick(vec2 c, vec2 G, float ep, float thr){
  if (c.x < 0.0 || c.y < 0.0 || c.x >= G.x || c.y >= G.y) return false;
  float h = hash(c + ep * 7.13);
  return cellL(c, G) * (0.55 + 0.9 * h) > thr;
}
float box(vec2 p, vec2 a, vec2 b, float w){ vec2 d = max(a - p, p - b); float o = max(d.x, d.y); return 1.0 - smoothstep(0.0, w, abs(o)); }
float seg(vec2 p, vec2 a, vec2 b, float w){ vec2 pa = p - a, ba = b - a; float h = clamp(dot(pa, ba) / max(1e-6, dot(ba, ba)), 0.0, 1.0); return 1.0 - smoothstep(0.0, w, length(pa - ba * h)); }
void main(){
  vec2 uv = vUV.st; vec3 base = tex(uv); float as = ASP(); vec4 au = uAudio;
  float n = clamp(uP.x, 0.0, 1.0);
  vec2 G = vec2(floor(9.0 * as + 0.5), 9.0);
  float ep = floor(uTime * 0.45);                                  // the picks change calmly, about every two seconds
  float thr = mix(0.95, 0.4, n);
  vec2 P = uv * G, C = floor(P);
  vec2 px = 1.0 / RES(); float lw = 1.6 * px.y * G.y;              // line width in cell units
  float ink = 0.0, fill = 0.0;
  for (int j = -2; j <= 2; j++) for (int i = -2; i <= 2; i++){
    if (hash(C + vec2(i, j) + 0.37) > 0.55) continue;                 // only some cells can ever hold a box: fewer, calmer boxes
    vec2 c = C + vec2(i, j); if (!pick(c, G, ep, thr)) continue;
    float h = hash(c * 1.7 + ep), h2 = hash(c * 3.1 - ep);
    vec2 sz = vec2(0.35 + 0.9 * h, 0.35 + 0.9 * h2) * vec2(1.0 / as * G.x / G.y, 1.0) * 0.9;
    vec2 ctr = c + 0.5 + (vec2(h2, h) - 0.5) * 0.6;
    vec2 a = ctr - sz * 0.5, b = ctr + sz * 0.5;
    float bx = box(P, a, b, lw);
    ink = max(ink, bx);
    if (P.x > a.x && P.x < b.x && P.y > a.y && P.y < b.y) fill = max(fill, 1.0);
    // a short tag on top of each box
    if (P.x > a.x && P.x < a.x + sz.x * 0.45 && P.y > b.y && P.y < b.y + 0.12) ink = max(ink, step(0.5, fract((P.x - a.x) * 9.0 + h * 3.0)) * 0.9);
    // a small cross at the centre
    vec2 dc = abs(P - ctr); ink = max(ink, (1.0 - smoothstep(0.0, lw, min(dc.x, dc.y))) * step(max(dc.x, dc.y), 0.09));
    // thin lines to the neighbours that are picked too
    for (int k = 0; k < 3; k++){
      vec2 o = k == 0 ? vec2(1.0 + floor(h * 2.0), floor(h2 * 3.0) - 1.0) : k == 1 ? vec2(floor(h2 * 3.0) - 1.0, 2.0) : vec2(2.0, floor(h * 5.0) - 2.0);
      vec2 c2 = c + o;
      if (pick(c2, G, ep, thr)) { float h3 = hash(c2 * 1.7 + ep), h4 = hash(c2 * 3.1 - ep); vec2 ctr2 = c2 + 0.5 + (vec2(h4, h3) - 0.5) * 0.6;
        ink = max(ink, seg(P, ctr, ctr2, lw * 0.6) * 0.7); }
    }
  }
  vec3 c = base * (1.0 + fill * 0.35);                                // inside a box the picture lights up a little
  c = mix(c, vec3(1.0), clamp(ink, 0.0, 1.0));
  OUT(c);
}
