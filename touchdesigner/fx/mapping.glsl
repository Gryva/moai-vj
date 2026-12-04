// PROJECTION MAPPING  up to 3 surfaces (e.g. left wall, right wall, ceiling of a room corner). Everything else is pitch black.
// input 0 = the finished picture, inputs 1-6 = the six media layers (their clips)
// uAn/uBn/uCn = rows of the inverse homography of surface n (projector point -> 0-1 across the surface)
// uSn = (on, source: -1 black / 0 whole picture / 1-6 a layer, brightness, soft edge)   uG = (test grid, 0, 0, 0)
uniform vec4 uA1; uniform vec4 uB1; uniform vec4 uC1; uniform vec4 uS1;
uniform vec4 uA2; uniform vec4 uB2; uniform vec4 uC2; uniform vec4 uS2;
uniform vec4 uA3; uniform vec4 uB3; uniform vec4 uC3; uniform vec4 uS3;
uniform vec4 uV1; uniform vec4 uV2; uniform vec4 uV3;   // uVn = (look: 0 normal 1 mirror 2 upside down 3 kaleido 4 tiles 5 zoom in 6 sideways, hue shift 0-1, colour: 0 normal 1 mono 2 invert 3 duo, 0)
uniform vec4 uT1; uniform vec4 uT2; uniform vec4 uT3;   // uTn = the picture inside surface n: (move x, move y, size, turn degrees)
uniform vec4 uG;   // (test grid, surface on top: 0 = walls over the ceiling, 1-3 = that one, 0, 0)
layout(location = 0) out vec4 fragColor;
vec3 src(int s, vec2 uv){
  if (s == 0) return texture(sTD2DInputs[0], uv).rgb;
  vec4 t = s == 1 ? texture(sTD2DInputs[1], uv) : s == 2 ? texture(sTD2DInputs[2], uv) : s == 3 ? texture(sTD2DInputs[3], uv)
         : s == 4 ? texture(sTD2DInputs[4], uv) : s == 5 ? texture(sTD2DInputs[5], uv) : texture(sTD2DInputs[6], uv);
  return t.rgb * t.a;
}
vec2 look(int m, vec2 uv){
  if (m == 1) return vec2(0.5 - abs(uv.x - 0.5), uv.y);                         // mirror: left half folded onto the right
  if (m == 2) return vec2(uv.x, 1.0 - uv.y);                                    // upside down
  if (m == 3) { vec2 d = uv - 0.5; float a = atan(d.y, d.x), r = length(d), k = 6.2831853 / 6.0;
                a = abs(mod(a, k) - k * 0.5); return clamp(0.5 + r * vec2(cos(a), sin(a)), 0.0, 1.0); }   // kaleido, 6 slices
  if (m == 4) return fract(uv * 2.0);                                           // 2x2 tiles
  if (m == 5) return 0.25 + uv * 0.5;                                           // zoom in on the middle
  if (m == 6) return vec2(uv.y, 1.0 - uv.x);                                    // turned sideways
  return uv;
}
vec3 hue(vec3 c, float h){
  if (h < 0.001) return c;
  const vec3 k = vec3(0.57735); float a = h * 6.2831853, ca = cos(a);
  return c * ca + cross(k, c) * sin(a) + k * dot(k, c) * (1.0 - ca);
}
vec3 colr(int m, vec3 c){
  float l = dot(c, vec3(0.299, 0.587, 0.114));
  if (m == 1) return vec3(l);
  if (m == 2) return clamp(1.0 - c, 0.0, 1.0) * smoothstep(0.0, 0.08, l + 0.02);
  if (m == 3) return mix(vec3(0.08, 0.0, 0.35), vec3(1.0, 0.55, 0.1), l);
  return c;
}
vec2 place(vec2 uv, vec4 T, float asp){                                     // move / size / turn the picture inside its surface; past the edge it mirrors
  float z = max(0.05, T.z), a = radians(T.w), c = cos(a), s = sin(a);
  vec2 d = (uv - 0.5) / z; d.x /= max(0.05, asp);          // asp > 1: picture wider, < 1: taller d = vec2(c * d.x - s * d.y, s * d.x + c * d.y);
  vec2 q = d + 0.5 - T.xy;
  return 1.0 - abs(1.0 - mod(q, 2.0));
}
vec4 surf(vec2 p, vec4 A, vec4 B, vec4 C, vec4 Sx, vec4 V, vec4 T, vec3 tint){
  if (Sx.x < 0.5) return vec4(0.0);
  vec3 h = vec3(dot(A.xyz, vec3(p, 1.0)), dot(B.xyz, vec3(p, 1.0)), dot(C.xyz, vec3(p, 1.0)));
  if (abs(h.z) < 1e-6) return vec4(0.0);
  vec2 uv = h.xy / h.z;
  if (any(lessThan(uv, vec2(0.0))) || any(greaterThan(uv, vec2(1.0)))) return vec4(0.0);
  float f = max(1e-4, Sx.w * 0.25), e = smoothstep(0.0, f, uv.x) * smoothstep(0.0, f, 1.0 - uv.x) * smoothstep(0.0, f, uv.y) * smoothstep(0.0, f, 1.0 - uv.y);
  if (Sx.w < 0.001) e = 1.0;
  int s = int(floor(Sx.y + 0.5));
  vec3 c = s < 0 ? vec3(0.0) : max(hue(colr(int(V.z + 0.5), src(s, look(int(V.x + 0.5), place(clamp(uv, 0.0, 1.0), T, V.w <= 0.0 ? 1.0 : V.w)))), V.y), 0.0) * Sx.z;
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
  vec4 s1 = surf(p, uA1, uB1, uC1, uS1, uV1, uT1, vec3(1.0, 0.3, 0.3));
  vec4 s2 = surf(p, uA2, uB2, uC2, uS2, uV2, uT2, vec3(0.3, 1.0, 0.45));
  vec4 s3 = surf(p, uA3, uB3, uC3, uS3, uV3, uT3, vec3(0.35, 0.55, 1.0));
  int top = int(uG.y + 0.5);                                     // walls cover the ceiling, unless one surface is put on top
  if (top != 3) o = mix(o, s3.rgb, s3.a);
  if (top != 1) o = mix(o, s1.rgb, s1.a);
  if (top != 2) o = mix(o, s2.rgb, s2.a);
  if (top == 1) o = mix(o, s1.rgb, s1.a); else if (top == 2) o = mix(o, s2.rgb, s2.a); else if (top == 3) o = mix(o, s3.rgb, s3.a);
  fragColor = TDOutputSwizzle(vec4(o, 1.0));
}
