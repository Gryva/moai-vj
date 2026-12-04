// PROJECTION MAPPING  up to 3 surfaces (e.g. left wall, right wall, ceiling of a room corner). Everything else is pitch black.
// input 0 = the finished picture, inputs 1-6 = the six media layers (their clips)
// uAn/uBn/uCn = rows of the inverse homography of surface n (projector point -> 0-1 across the surface)
// uSn = (on, source: -1 black / 0 whole picture / 1-6 a layer, brightness, soft edge)   uG = (test grid, 0, 0, 0)
uniform vec4 uA1; uniform vec4 uB1; uniform vec4 uC1; uniform vec4 uS1;
uniform vec4 uA2; uniform vec4 uB2; uniform vec4 uC2; uniform vec4 uS2;
uniform vec4 uA3; uniform vec4 uB3; uniform vec4 uC3; uniform vec4 uS3;
uniform vec4 uG;
layout(location = 0) out vec4 fragColor;
vec3 src(int s, vec2 uv){
  if (s == 0) return texture(sTD2DInputs[0], uv).rgb;
  vec4 t = s == 1 ? texture(sTD2DInputs[1], uv) : s == 2 ? texture(sTD2DInputs[2], uv) : s == 3 ? texture(sTD2DInputs[3], uv)
         : s == 4 ? texture(sTD2DInputs[4], uv) : s == 5 ? texture(sTD2DInputs[5], uv) : texture(sTD2DInputs[6], uv);
  return t.rgb * t.a;
}
vec4 surf(vec2 p, vec4 A, vec4 B, vec4 C, vec4 Sx, vec3 tint){
  if (Sx.x < 0.5) return vec4(0.0);
  vec3 h = vec3(dot(A.xyz, vec3(p, 1.0)), dot(B.xyz, vec3(p, 1.0)), dot(C.xyz, vec3(p, 1.0)));
  if (abs(h.z) < 1e-6) return vec4(0.0);
  vec2 uv = h.xy / h.z;
  if (any(lessThan(uv, vec2(0.0))) || any(greaterThan(uv, vec2(1.0)))) return vec4(0.0);
  float f = max(1e-4, Sx.w * 0.25), e = smoothstep(0.0, f, uv.x) * smoothstep(0.0, f, 1.0 - uv.x) * smoothstep(0.0, f, uv.y) * smoothstep(0.0, f, 1.0 - uv.y);
  if (Sx.w < 0.001) e = 1.0;
  int s = int(floor(Sx.y + 0.5));
  vec3 c = s < 0 ? vec3(0.0) : src(s, clamp(uv, 0.0, 1.0)) * Sx.z;
  if (uG.x > 0.5) {                                              // TEST: the surface's colour, a grid and its edge, so you can line it up on the wall
    vec2 g = abs(fract(uv * 8.0) - 0.5); float l = 1.0 - smoothstep(0.46, 0.49, max(g.x, g.y));
    float b = 1.0 - smoothstep(0.0, 0.012, min(min(uv.x, 1.0 - uv.x), min(uv.y, 1.0 - uv.y)));
    float x = 1.0 - smoothstep(0.004, 0.01, min(abs(uv.x - uv.y), abs(uv.x + uv.y - 1.0)));
    c = mix(c * 0.35, tint, max(max(l * 0.5, b), x * 0.6));
  }
  return vec4(c, e);
}
void main(){
  vec2 p = vUV.st; vec3 o = vec3(0.0);
  vec4 s1 = surf(p, uA1, uB1, uC1, uS1, vec3(1.0, 0.3, 0.3)); o = mix(o, s1.rgb, s1.a);
  vec4 s2 = surf(p, uA2, uB2, uC2, uS2, vec3(0.3, 1.0, 0.45)); o = mix(o, s2.rgb, s2.a);
  vec4 s3 = surf(p, uA3, uB3, uC3, uS3, vec3(0.35, 0.55, 1.0)); o = mix(o, s3.rgb, s3.a);
  fragColor = TDOutputSwizzle(vec4(o, 1.0));
}
