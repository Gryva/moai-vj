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

// SCROLL  moves the picture in any direction; whatever leaves one edge comes back in on the opposite edge.
// uP.x = copies across (1 = one picture filling the frame, up to 10 x 10 tiles), uP.y = direction (radians), uP.z = speed, uP.w = beat push
// uO.xy = how far it has travelled (added up by the engine, so speed changes never jump)
uniform vec4 uO;
uniform vec4 uB;   // xy = blend the edges across / up-down (0 = hard seam): copies overlap and cross-fade
void main(){
  vec2 uv = vUV.st; float n = max(1.0, floor(uP.x + 0.5));
  vec2 c = (uv - uO.xy) * n; vec4 t;
  if (uB.x > 0.001 || uB.y > 0.001) {
    vec2 e = clamp(uB.xy, 0.0, 0.45), P = 1.0 - e, u = mod(c, P), a = u, w = vec2(1.0);
    if (e.x > 0.001) { a.x = u.x + P.x; w.x = smoothstep(0.0, e.x, u.x); }
    if (e.y > 0.001) { a.y = u.y + P.y; w.y = smoothstep(0.0, e.y, u.y); }
    if (e.x <= 0.001) { u.x = fract(c.x); a.x = u.x; }
    if (e.y <= 0.001) { u.y = fract(c.y); a.y = u.y; }
    t = mix(mix(texture(sTD2DInputs[0], vec2(a.x, a.y)), texture(sTD2DInputs[0], vec2(u.x, a.y)), w.x),
            mix(texture(sTD2DInputs[0], vec2(a.x, u.y)), texture(sTD2DInputs[0], vec2(u.x, u.y)), w.x), w.y);
  } else t = texture(sTD2DInputs[0], fract(c));
  vec4 o = mix(texture(sTD2DInputs[0], uv), t, uMix);
  fragColor = TDOutputSwizzle(o);
}
