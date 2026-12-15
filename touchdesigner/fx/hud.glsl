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

// HUD overlay: corner brackets, rulers, a turning reticle that kicks with the beat, a scan bar, level meters. uP.x = size of the reticle (0..1)
float sbox(vec2 p, vec2 a, vec2 b){ return float(all(greaterThan(p, a)) && all(lessThan(p, b))); }
void main(){
  vec2 uv = vUV.st; vec3 base = tex(uv); vec2 R = RES(); vec2 px = 1.0 / R; vec4 au = uAudio; float as = R.x / R.y;
  float w = px.y * 1.6, ink = 0.0;
  vec2 m = vec2(0.045 * R.y / R.x, 0.045);                            // margin
  vec2 q = min(uv - m, 1.0 - m - uv);                                 // distance to the frame
  float L = 0.09;                                                     // bracket arm length
  vec2 e = abs(uv - 0.5), arm = 0.5 - m;
  if (q.x > -w && q.y > -w) {
    float onV = 1.0 - smoothstep(0.0, w, abs(q.x)), onH = 1.0 - smoothstep(0.0, w, abs(q.y));
    float nearC = step(arm.x - L * R.y / R.x, e.x) * step(arm.y - L, e.y);
    ink = max(ink, max(onV, onH) * nearC);
  }
  // rulers: ticks along the bottom and the left
  float tx = step(fract(uv.x * 40.0), 0.06 * 40.0 * px.x * 20.0) * step(m.y * 0.55, uv.y) * step(uv.y, m.y * (0.55 + 0.25 + 0.35 * step(0.9, fract(uv.x * 4.0 + 0.0001))));
  float ty = step(fract(uv.y * 24.0), 0.06 * 24.0 * px.y * 20.0) * step(m.x * 0.55, uv.x) * step(uv.x, m.x * 0.8);
  ink = max(ink, max(tx, ty) * 0.7);
  // reticle
  vec2 p = (uv - 0.5) * vec2(as, 1.0); float r = mix(0.06, 0.2, clamp(uP.x, 0.0, 1.0)) * (1.0 + au.w * 0.25);
  float a = atan(p.y, p.x) + uTime * 0.6, d = length(p);
  float ring = 1.0 - smoothstep(0.0, w * 1.2, abs(d - r));
  ring *= step(0.35, fract(a / 6.2831853 * 4.0));                    // a broken ring of four arcs
  float ring2 = (1.0 - smoothstep(0.0, w, abs(d - r * 0.55))) * 0.6;
  float cross = (1.0 - smoothstep(0.0, w, abs(p.x))) * step(r * 0.2, abs(p.y)) * step(abs(p.y), r * 1.35)
              + (1.0 - smoothstep(0.0, w, abs(p.y))) * step(r * 0.2, abs(p.x)) * step(abs(p.x), r * 1.35);
  ink = max(ink, max(max(ring, ring2), clamp(cross, 0.0, 1.0)));
  // scan bar
  float sy = fract(uTime * 0.18); float sb = exp(-abs(uv.y - sy) * 120.0) * 0.35; 
  // REC dot and level meters
  vec2 rc = vec2(m.x * 1.6, 1.0 - m.y * 1.6); float rec = (1.0 - smoothstep(0.004, 0.0055, length((uv - rc) * vec2(as, 1.0)))) * step(0.5, fract(uTime * 0.8));
  float met = 0.0; for (int i = 0; i < 3; i++){ float lv = i == 0 ? au.x : i == 1 ? au.y : au.z; float x0 = 1.0 - m.x * 1.2 - float(3 - i) * m.x * 0.35;
    met = max(met, sbox(uv, vec2(x0, m.y * 1.2), vec2(x0 + m.x * 0.22, m.y * 1.2 + clamp(lv, 0.0, 1.0) * 0.16))); }
  vec3 col = vec3(0.92, 1.0, 0.9);
  vec3 c = base + col * sb;
  c = mix(c, col, clamp(ink, 0.0, 1.0));
  c = mix(c, vec3(1.0, 0.15, 0.1), rec);
  c = mix(c, vec3(0.78, 1.0, 0.24), met * 0.9);
  OUT(c);
}
