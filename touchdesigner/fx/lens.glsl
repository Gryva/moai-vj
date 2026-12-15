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

// LENS: two round magnifiers wander over the picture, bulging it, with colour fringes at the rim. uP.x = size
void main(){
  vec2 uv = vUV.st; vec3 base = tex(uv); vec2 R = RES(); float as = R.x / R.y; vec2 px = 1.0 / R; float t = uTime; vec4 au = uAudio;
  vec3 c = base; float ink = 0.0;
  for (int i = 0; i < 2; i++){
    float fi = float(i);
    vec2 ctr = vec2(0.5 + 0.33 * sin(t * (0.11 + fi * 0.05) + fi * 2.5), 0.5 + 0.3 * sin(t * (0.08 + fi * 0.04) + fi * 1.3 + 0.7));
    float r = mix(0.1, 0.28, clamp(uP.x, 0.0, 1.0)) * (1.0 - fi * 0.3) * (1.0 + au.w * 0.06);
    vec2 d = (uv - ctr) * vec2(as, 1.0); float l = length(d);
    if (l < r){
      float k = l / r; float bend = mix(0.35, 1.0, k * k);              // strong in the middle, none at the rim
      vec2 q = ctr + (uv - ctr) * bend;
      vec2 dir = normalize(d + 1e-5) * vec2(1.0 / as, 1.0) * px.y * 6.0 * k * k;
      c = vec3(texK(q + dir).r, texK(q).g, texK(q - dir).b) * (1.05 + 0.15 * (1.0 - k));
    }
    ink = max(ink, (1.0 - smoothstep(0.0, px.y * 1.8, abs(l - r))) * 0.8);
  }
  c = mix(c, vec3(1.0), ink);
  OUT(c);
}
