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
// SPLIT BLOCKS: cells of different sizes; some show the picture moved, zoomed or mirrored, some get their own effect; each cell re-rolls at its own time. uP.x = how wild
vec3 cellFx(int m, vec2 q, vec2 px, float t){
  vec3 c = texK(q);
  if (m == 1) { float th = bayer4(gl_FragCoord.xy / 3.0); return floor(c * 2.0 + th) / 2.0; }                 // dither
  if (m == 2) return vec3(1.0) - c;                                                                         // invert
  if (m == 3) return floor(compl(c) * 4.0) / 4.0;                                                           // complementary poster
  if (m == 4) { float l = luma(c); float e = abs(luma(texK(q + vec2(px.x * 2.0, 0))) - l) + abs(luma(texK(q + vec2(0, px.y * 2.0))) - l);
                return hsv(fract(t * 0.05 + q.y), 0.8, 1.0) * smoothstep(0.03, 0.2, e) * 1.6; }               // neon edges
  if (m == 5) { vec2 b = px * 22.0; return texK((floor(q / b) + 0.5) * b); }                                // pixelate
  if (m == 6) return vec3(texK(q + vec2(px.x * 9.0, 0)).r, c.g, texK(q - vec2(px.x * 9.0, 0)).b);            // rgb split
  if (m == 7) { float l = luma(c); return hsv(0.66 - l * 0.7, 1.0, 0.35 + l); }                              // thermal
  if (m == 8) return c * (0.55 + 0.45 * step(0.5, fract(gl_FragCoord.y / 3.0)));                            // scanlines
  return c;
}
void main(){
  vec2 uv = vUV.st; vec2 R = RES(); float as = R.x / R.y; vec2 px = 1.0 / R; vec4 au = uAudio; float t = uTime;
  float n = clamp(uP.x, 0.0, 1.0);
  vec2 G = vec2(floor(3.0 * as + 0.5), 3.0);
  vec2 cell = floor(uv * G), f = fract(uv * G); vec2 cg = G;
  float ep0 = floor(t * 0.35 + hash(cell) * 3.0);
  if (hash(cell + ep0 * 0.37) < 0.45) { cell = cell * 2.0 + floor(f * 2.0); f = fract(f * 2.0); cg = G * 2.0; }   // some cells split in four
  float ep = floor(t * 0.5 + hash(cell * 1.3) * 4.0 + au.w * 0.5);                                            // every cell changes at its own moment
  float h = hash(cell + ep * 1.31), h2 = hash(cell * 2.7 - ep), h3 = hash(cell * 5.3 + ep * 0.7), h4 = hash(cell * 7.9 + ep * 1.9);
  vec2 cc = (cell + 0.5) / cg; vec2 q = uv;
  if (h < mix(0.3, 0.9, n)){
    int m = int(h2 * 5.0);
    if (m == 0) q = uv + (vec2(h3, h2) - 0.5) * 0.25;
    else if (m == 1) q = cc + (uv - cc) * 0.45;
    else if (m == 2) q = (cell + vec2(1.0 - f.x, f.y)) / cg;
    else if (m == 3) q = (floor(vec2(h3, h) * cg) + f) / cg;
    else q = uv + vec2(t * 0.04 * (h3 - 0.5), 0.0);                    // a cell whose picture slides
  }
  q = fract(q);
  int fm = h4 < mix(0.25, 0.75, n) ? 1 + int(h3 * 8.0) : 0;
  vec3 c = cellFx(fm, q, px, t);
  tex(uv);
  vec2 e = min(f, 1.0 - f) * R / cg;
  c *= mix(0.2, 1.0, smoothstep(0.5, 1.6, min(e.x, e.y)));
  OUT(c);
}
