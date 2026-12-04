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

void main(){
  vec4 a = uAudio; vec2 uv = vUV.st; vec2 px = PX();
  float col = floor(uv.x * RES().x / 3.0);
  float len = (30.0 + a.x * 260.0) * (0.3 + hash(vec2(col, floor(uTime * 4.0 * uP.w)))) * (uP.x * 2.0);   // x length, w how fast the drips change
  float thr = 0.7 - uP.y * 0.7 - a.y * 0.2;                                   // y: more of the picture drips
  vec3 best = tex(uv);
  for(int i = 1; i <= 40; i++){
    vec3 s = tex(uv + vec2(0.0, float(i) / 40.0 * len * px.y));
    float f = 1.0 - float(i) / 40.0;
    if(luma(s) > thr && luma(s) * f > luma(best) * 0.9) best = mix(best, s, f);
  }
  best = mix(best, best * hsv(fract(uv.x + uTime * 0.1), 0.6, 1.3), (0.4 + a.z * 0.4) * uP.z * 2.0);                                            // z: rainbow wash
  fragColor = TDOutputSwizzle(outc(vUV.st, best));
}