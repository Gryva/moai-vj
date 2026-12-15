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

// SPARKS: glowing dust lifts off the bright parts of the picture and floats up. uP.x = how many
void main(){
  vec2 uv = vUV.st; vec3 base = tex(uv); vec2 R = RES(); float as = R.x / R.y; vec4 au = uAudio;
  float n = clamp(uP.x, 0.0, 1.0); vec3 add = vec3(0.0);
  for (int L = 0; L < 2; L++){
    float fl = float(L); vec2 G = vec2(40.0 * as, 40.0) * (1.0 + fl * 0.6);
    float t = uTime * (0.06 + 0.03 * fl);
    vec2 p = vec2(uv.x * G.x, (uv.y - t) * G.y);
    vec2 C = floor(p);
    for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++){
      vec2 c = C + vec2(i, j); float h = hash(c + fl * 17.0);
      if (h > mix(0.1, 0.6, n)) continue;
      vec2 o = c + 0.5 + vec2(sin(uTime * 0.7 + h * 40.0) * 0.35, (hash(c * 1.9) - 0.5) * 0.6);
      vec2 world = vec2(o.x / G.x, o.y / G.y + t);                    // where the spark is on screen
      float life = fract(world.y * 1.3 + h);                          // it fades as it rises
      vec3 under = texK(vec2(world.x, fract(world.y - 0.15)));          // born where the picture is bright
      float bright = smoothstep(0.35, 0.8, luma(under));
      float d = length((p - o) * vec2(1.0, 1.0));
      float glow = exp(-d * d * 18.0) * 0.9 + exp(-d * 3.5) * 0.15;
      add += glow * bright * (1.0 - life) * mix(under * 1.4, vec3(1.0, 0.8, 0.5), 0.5) * (1.0 + au.w);
    }
  }
  OUT(base + add);
}
