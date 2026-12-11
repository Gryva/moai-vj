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

// ZOOM  in or out, from the middle or from any point you move it to (uZ). uP.x = zoom (0.25 = far out ... 1 = none ... 4 = 4x in); uP.y = outside the picture when zoomed out: 0 empty, 1 mirrored, 2 repeated
// uP.z = beat push (0..1). Older presets stored 0..1 (read as 1 + value) or 1..4: the engine turns both into a zoom.
uniform vec4 uZ;   // xy = where the zoom looks (0 = the middle, -0.5 .. 0.5 across / up)
void main(){
  float k = max(0.05, uP.x) * (1.0 + uAudio.w * uP.z * 0.25);
  vec2 p = (vUV.st - 0.5) / k + 0.5 + uZ.xy;
  int m = int(uP.y + 0.5);
  if (m == 1) p = 1.0 - abs(mod(p, 2.0) - 1.0);                    // mirrored tiles: no seams
  else if (m == 2) p = fract(p);
  vec3 c = tex(p);
  if (m == 0 && (any(lessThan(p, vec2(0.0))) || any(greaterThan(p, vec2(1.0))))) { fragColor = TDOutputSwizzle(vec4(texK(vUV.st) * (1.0 - uMix), texture(sTD2DInputs[0], vUV.st).a * (1.0 - uMix))); return; }
  OUT(c);
}
