/** GLSL shared by the scenes. Simplex noise: Ashima Arts / Stefan Gustavson (MIT). */
export const SIMPLEX_3D = /* glsl */ `
vec3 mod289(vec3 x){return x - floor(x * (1.0 / 289.0)) * 289.0;}
vec4 mod289(vec4 x){return x - floor(x * (1.0 / 289.0)) * 289.0;}
vec4 permute(vec4 x){return mod289(((x * 34.0) + 10.0) * x);}
vec4 taylorInvSqrt(vec4 r){return 1.79284291400159 - 0.85373472095314 * r;}
float snoise(vec3 v){
  const vec2 C = vec2(1.0 / 6.0, 1.0 / 3.0);
  const vec4 D = vec4(0.0, 0.5, 1.0, 2.0);
  vec3 i = floor(v + dot(v, C.yyy));
  vec3 x0 = v - i + dot(i, C.xxx);
  vec3 g = step(x0.yzx, x0.xyz);
  vec3 l = 1.0 - g;
  vec3 i1 = min(g.xyz, l.zxy);
  vec3 i2 = max(g.xyz, l.zxy);
  vec3 x1 = x0 - i1 + C.xxx;
  vec3 x2 = x0 - i2 + C.yyy;
  vec3 x3 = x0 - D.yyy;
  i = mod289(i);
  vec4 p = permute(permute(permute(
            i.z + vec4(0.0, i1.z, i2.z, 1.0))
          + i.y + vec4(0.0, i1.y, i2.y, 1.0))
          + i.x + vec4(0.0, i1.x, i2.x, 1.0));
  float n_ = 0.142857142857;
  vec3 ns = n_ * D.wyz - D.xzx;
  vec4 j = p - 49.0 * floor(p * ns.z * ns.z);
  vec4 x_ = floor(j * ns.z);
  vec4 y_ = floor(j - 7.0 * x_);
  vec4 x = x_ * ns.x + ns.yyyy;
  vec4 y = y_ * ns.x + ns.yyyy;
  vec4 h = 1.0 - abs(x) - abs(y);
  vec4 b0 = vec4(x.xy, y.xy);
  vec4 b1 = vec4(x.zw, y.zw);
  vec4 s0 = floor(b0) * 2.0 + 1.0;
  vec4 s1 = floor(b1) * 2.0 + 1.0;
  vec4 sh = -step(h, vec4(0.0));
  vec4 a0 = b0.xzyw + s0.xzyw * sh.xxyy;
  vec4 a1 = b1.xzyw + s1.xzyw * sh.zzww;
  vec3 p0 = vec3(a0.xy, h.x);
  vec3 p1 = vec3(a0.zw, h.y);
  vec3 p2 = vec3(a1.xy, h.z);
  vec3 p3 = vec3(a1.zw, h.w);
  vec4 norm = taylorInvSqrt(vec4(dot(p0, p0), dot(p1, p1), dot(p2, p2), dot(p3, p3)));
  p0 *= norm.x; p1 *= norm.y; p2 *= norm.z; p3 *= norm.w;
  vec4 m = max(0.5 - vec4(dot(x0, x0), dot(x1, x1), dot(x2, x2), dot(x3, x3)), 0.0);
  m = m * m;
  return 105.0 * dot(m * m, vec4(dot(p0, x0), dot(p1, x1), dot(p2, x2), dot(p3, x3)));
}
`

/** The AI core: a sphere of particles that the noise field breathes through. */
export const CORE_VERTEX = /* glsl */ `
uniform float uTime;
uniform float uAmp;
uniform float uEnergy;
uniform float uSize;
uniform float uPixelRatio;
uniform vec3 uColorA;
uniform vec3 uColorB;
uniform vec3 uColorC;
attribute float aRandom;
varying vec3 vColor;
varying float vAlpha;
${SIMPLEX_3D}
void main() {
  vec3 p = position;
  float n = snoise(p * 1.5 + vec3(uTime * 0.22, uTime * 0.17, -uTime * 0.2));
  float fine = snoise(p * 4.2 - vec3(uTime * 0.45));
  float d = n * uAmp + fine * uAmp * 0.3;
  p *= 1.0 + d + 0.012 * sin(uTime * 2.2 + aRandom * 6.2831);
  vec4 mv = modelViewMatrix * vec4(p, 1.0);
  gl_Position = projectionMatrix * mv;
  gl_PointSize = uSize * uPixelRatio * (0.55 + aRandom * 0.9) * (1.0 + max(d, 0.0) * 3.0) / -mv.z;
  float t = clamp(n * 0.5 + 0.5, 0.0, 1.0);
  vColor = mix(uColorA, uColorB, t);
  vColor = mix(vColor, uColorC, smoothstep(0.72, 1.0, t) * 0.9);
  vec3 nrm = normalize(normalMatrix * normalize(position));
  float rim = 1.0 - abs(nrm.z);
  float depth = length(position);
  vAlpha = (0.16 + rim * rim * 0.85) * uEnergy * mix(0.4, 1.0, depth);
}
`

export const SOFT_POINT_FRAGMENT = /* glsl */ `
varying vec3 vColor;
varying float vAlpha;
void main() {
  float d = length(gl_PointCoord - 0.5);
  float a = pow(smoothstep(0.5, 0.0, d), 1.7) * vAlpha;
  if (a < 0.003) discard;
  gl_FragColor = vec4(vColor * a, 1.0);
  #include <colorspace_fragment>
}
`

/** Dust and network nodes: soft points that twinkle and, for dust, drift upward. */
export const DRIFT_VERTEX = /* glsl */ `
uniform float uTime;
uniform float uSize;
uniform float uPixelRatio;
uniform float uDrift;
uniform float uOpacity;
uniform vec3 uColor;
uniform vec3 uColor2;
attribute float aRandom;
varying vec3 vColor;
varying float vAlpha;
void main() {
  vec3 p = position;
  p.y = mod(p.y + uTime * uDrift * (0.3 + aRandom) + 12.0, 24.0) - 12.0;
  p.x += sin(uTime * 0.2 + aRandom * 20.0) * 0.15 * uDrift;
  vec4 mv = modelViewMatrix * vec4(p, 1.0);
  gl_Position = projectionMatrix * mv;
  gl_PointSize = uSize * uPixelRatio * (0.4 + aRandom) / -mv.z;
  vColor = mix(uColor, uColor2, step(0.82, aRandom));
  float twinkle = 0.55 + 0.45 * sin(uTime * (1.0 + aRandom * 2.5) + aRandom * 40.0);
  vAlpha = uOpacity * twinkle;
}
`

/** An endless engineering grid that scrolls toward the viewer and fades into fog. */
export const GRID_VERTEX = /* glsl */ `
varying vec3 vWorld;
void main() {
  vec4 world = modelMatrix * vec4(position, 1.0);
  vWorld = world.xyz;
  gl_Position = projectionMatrix * viewMatrix * world;
}
`

export const GRID_FRAGMENT = /* glsl */ `
uniform float uTime;
uniform float uOpacity;
uniform float uSpeed;
uniform vec3 uColor;
uniform vec3 uColor2;
varying vec3 vWorld;
float gridLine(vec2 coord) {
  vec2 g = abs(fract(coord - 0.5) - 0.5) / fwidth(coord);
  return 1.0 - min(min(g.x, g.y), 1.0);
}
void main() {
  vec2 coord = vWorld.xz + vec2(0.0, uSpeed);
  float minor = gridLine(coord);
  float major = gridLine(coord / 5.0);
  float dist = length(vWorld.xz - cameraPosition.xz);
  float fade = exp(-dist * 0.085) * smoothstep(0.0, 4.0, dist);
  float pulse = smoothstep(0.96, 1.0, sin(vWorld.z * 0.35 - uTime * 1.6)) * 0.8;
  vec3 col = mix(uColor, uColor2, clamp(vWorld.x * 0.05 + 0.5, 0.0, 1.0));
  float a = (minor * 0.22 + major * 0.55 + pulse * major) * fade * uOpacity;
  if (a < 0.002) discard;
  gl_FragColor = vec4(col * a, 1.0);
  #include <colorspace_fragment>
}
`
