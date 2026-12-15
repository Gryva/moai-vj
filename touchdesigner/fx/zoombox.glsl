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

vec3 compl(vec3 c){ vec3 h = rgb2hsv(c); return hsv(fract(h.x + 0.5), max(h.y, 0.55), max(h.z, 0.25)); }   // the opposite colour, never grey
float bayer4(vec2 p){ ivec2 q = ivec2(mod(p, 4.0)); int m[16] = int[16](0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5); return (float(m[q.y * 4 + q.x]) + 0.5) / 16.0; }
// ZOOM BOXES: boxes drift around; inside, the picture zoomed in, in its complementary colours, dithered. uP.x = how many (1..9)
void main(){
  vec2 uv = vUV.st; vec3 base = tex(uv); vec2 R = RES(); float as = R.x / R.y; vec2 px = 1.0 / R; float t = uTime; vec4 au = uAudio;
  int N = 1 + int(clamp(uP.x, 0.0, 1.0) * 8.0 + 0.5);
  vec3 c = base; float ink = 0.0;
  for (int i = 0; i < 9; i++){
    if (i >= N) break;
    float fi = float(i), h = hash(vec2(fi, 3.7)), h2 = hash(vec2(fi, 9.1));
    vec2 ctr = vec2(0.5 + 0.38 * sin(t * (0.09 + 0.08 * h) + fi * 2.1), 0.5 + 0.34 * sin(t * (0.07 + 0.07 * h2) + fi * 4.3 + 1.0));
    vec2 hs = vec2(0.06 + 0.07 * h + 0.02 * sin(t * 0.3 + fi), 0.06 + 0.06 * h2 + 0.02 * cos(t * 0.27 + fi * 2.0)) * vec2(1.0 / as, 1.0) * 1.3;
    hs *= 1.0 + au.w * 0.08;
    vec2 d = abs(uv - ctr) - hs;
    float edge = 1.0 - smoothstep(0.0, px.y * 1.6, abs(max(d.x, d.y)));
    if (max(d.x, d.y) < 0.0){
      float Z = 2.0 + 1.5 * h2;
      vec3 z = compl(texK(ctr + (uv - ctr) / Z));
      float th = bayer4(gl_FragCoord.xy / 3.0);
      c = floor(z * 3.0 + th) / 3.0 * 1.1;                             // colour ordered dither, 4 levels a channel
      ink = 0.0;                                                       // a box above hides the frames below it
    }
    ink = max(ink, edge);
    vec2 tg = uv - (ctr + vec2(-hs.x, hs.y));
    if (tg.x > 0.0 && tg.x < hs.x * 0.8 && tg.y > px.y * 4.0 && tg.y < px.y * 13.0) ink = max(ink, step(0.45, fract(tg.x / px.x / 9.0 + fi * 0.3)));
  }
  c = mix(c, vec3(1.0), ink);
  OUT(c);
}
