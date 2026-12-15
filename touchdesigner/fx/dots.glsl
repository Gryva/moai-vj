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

vec3 compl(vec3 c){ vec3 h = rgb2hsv(c); return hsv(fract(h.x + 0.5), max(h.y, 0.55), max(h.z, 0.25)); }
float bayer4(vec2 p){ ivec2 q = ivec2(mod(p, 4.0)); int m[16] = int[16](0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5); return (float(m[q.y * 4 + q.x]) + 0.5) / 16.0; }
vec3 areaFx(int m, vec2 uv, vec2 ctr, vec2 px){             // the effect a closed cell / a dot gets
  vec3 c = texK(uv);
  if (m == 0) return compl(c);
  if (m == 1) return vec3(1.0) - c;
  if (m == 2) { float th = bayer4(gl_FragCoord.xy / 3.0); return floor(compl(c) * 2.0 + th) / 2.0; }
  if (m == 3) { vec2 b = px * 18.0; return texK((floor(uv / b) + 0.5) * b); }
  if (m == 4) return vec3(texK(uv + vec2(px.x * 10.0, 0)).r, c.g, texK(uv - vec2(px.x * 10.0, 0)).b);
  if (m == 5) return texK(ctr + (uv - ctr) * 0.45);                                   // zoomed in
  if (m == 6) { float l = luma(c); return hsv(0.66 - l * 0.7, 1.0, 0.35 + l); }        // thermal
  return vec3(luma(c)) * vec3(1.0, 0.95, 0.85);                                        // old film mono
}
// DOTS: rows of dots pop in one after another, like an old film intro, hold, then go out in order; each dot is a window with an effect inside. uP.x = dot size
void main(){
  vec2 uv = vUV.st; vec3 base = tex(uv); vec2 R = RES(); float as = R.x / R.y; vec2 px = 1.0 / R; float t = uTime; vec4 au = uAudio;
  vec3 c = base; float ink = 0.0;
  float r = mix(0.025, 0.09, clamp(uP.x, 0.0, 1.0));
  for (int row = 0; row < 3; row++){
    float fr = float(row);
    float period = 7.0 + fr * 1.7;                                   // each row has its own rhythm
    float cyc = floor((t + fr * 2.3) / period), ph = mod(t + fr * 2.3, period);
    float hy = hash(vec2(cyc, fr * 3.0 + 1.0));
    float y = 0.18 + 0.64 * hy;                                      // a new height every round
    int N = 3 + int(hash(vec2(cyc, fr)) * 5.0);                      // 3-7 dots
    float gap = r * 2.6 / as;
    float x0 = 0.5 - gap * (float(N) - 1.0) * 0.5 + (hash(vec2(cyc, fr + 9.0)) - 0.5) * 0.3;
    int mode = int(hash(vec2(cyc * 1.3, fr + 4.0)) * 8.0);
    for (int i = 0; i < 7; i++){
      if (i >= N) break;
      float fi = float(i);
      float tin = 0.4 + fi * 0.32, tout = 4.2 + fi * 0.22;           // pop in one by one, hold, go out in order
      float s = smoothstep(tin, tin + 0.18, ph) * (1.0 - smoothstep(tout, tout + 0.18, ph));
      if (s <= 0.001) continue;
      float pop = 1.0 + 0.25 * sin(clamp((ph - tin) / 0.3, 0.0, 1.0) * 3.14159);   // a little overshoot as it lands
      vec2 ctr = vec2(x0 + gap * fi, y);
      float rr = r * s * pop * (1.0 + au.w * 0.08);
      float d = length((uv - ctr) * vec2(as, 1.0));
      if (d < rr) c = areaFx(mode, uv, ctr, px);
      ink = max(ink, (1.0 - smoothstep(0.0, px.y * 1.8, abs(d - rr))) * s);
    }
  }
  c = mix(c, vec3(1.0), ink * 0.9);
  OUT(c);
}
