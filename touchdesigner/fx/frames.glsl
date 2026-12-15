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

// FRAMES: the picture inside itself, frame in frame, endlessly falling inwards. uP.x = how fast it falls
void main(){
  vec2 uv = vUV.st; vec2 R = RES(); float as = R.x / R.y; vec2 px = 1.0 / R; float t = uTime; vec4 au = uAudio;
  float f = 0.72;                                                     // each frame is 72% of the one around it
  float z = fract(t * mix(0.02, 0.2, clamp(uP.x, 0.0, 1.0)));
  vec2 p = (uv - 0.5) * vec2(as, 1.0) * pow(f, z);
  float m = max(abs(p.x) / (0.5 * as), abs(p.y) / 0.5);
  float lvl = clamp(floor(log(max(m, 1e-4)) / log(f)), 0.0, 8.0);    // how many frames deep this pixel is
  float s = pow(f, -lvl);
  vec2 uq = (p * s) / vec2(as, 1.0) + 0.5;
  vec3 c = tex(clamp(uq, 0.0, 1.0)) * (1.0 - lvl * 0.05);
  vec2 e = 0.5 - abs(uq - 0.5);
  float dpx = min(e.x * as, e.y) / s / pow(f, z) / px.y;              // distance to this frame's edge, in screen pixels
  c = mix(c, vec3(1.0), (1.0 - smoothstep(0.6, 1.8, dpx)) * step(0.5, lvl) * (0.7 + au.w * 0.3));
  OUT(c);
}
