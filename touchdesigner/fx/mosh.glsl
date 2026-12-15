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

// DATAMOSH (input 1 = previous frame): blocks hold the old picture and smear; the kick lets new picture through. uP.x = how sticky
void main(){
  vec2 uv = vUV.st; vec2 R = RES(); vec2 px = 1.0 / R; vec4 au = uAudio;
  vec3 cur = tex(uv);
  vec2 b = floor(uv * R / 24.0); float ep = floor(uTime * 6.0);
  float keep = mix(0.55, 0.97, clamp(uP.x, 0.0, 1.0)) - au.w * 0.5;
  float refresh = step(keep, hash(b + ep * 0.73));
  vec2 g = vec2(luma(texK(uv + vec2(px.x * 3.0, 0))) - luma(texK(uv - vec2(px.x * 3.0, 0))), luma(texK(uv + vec2(0, px.y * 3.0))) - luma(texK(uv - vec2(0, px.y * 3.0))));
  vec2 drift = (vec2(hash(b * 1.7 + ep), hash(b * 2.3 - ep)) - 0.5) * px * 5.0 + g * px * 40.0;
  vec3 prev = texture(sTD2DInputs[1], uv - drift).rgb;
  vec3 c = mix(prev, cur, refresh);
  c = mix(c, max(c, cur), 0.08);                                     // a ghost of the live picture keeps it readable
  OUT(c);
}
