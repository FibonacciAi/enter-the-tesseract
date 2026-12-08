// Fragment shader: a 3D slice through a rotating 4D lattice of hypercube edges.
// Points in the view are lifted to 4D (x, y, z, w) and rotated by uR4; the beams are the
// lattice edges along x, y and z, the time-strands are the edges along w.
export const VERT = `#version 300 es
in vec2 aPos; void main(){ gl_Position = vec4(aPos,0.,1.); }`;

export const FRAG = `#version 300 es
precision highp float;
out vec4 outColor;
uniform vec2 uRes;
uniform float uTime;
uniform vec3 uPos;
uniform mat3 uCam;
uniform mat4 uR4;
uniform float uW;
uniform float uSteps;
uniform float uFov;
uniform vec4 uFrag;      // fragment centre, w = visible
uniform float uFlash;
uniform float uWarp;
uniform vec3 cBeam, cStrand, cShelf, cFog, cSkyA, cSkyB, cSun;
uniform vec4 uMod;       // x sun, y snow, z heat, w data
uniform float uIrid;
uniform float uShelf;
uniform float uFogD;

const float L = 4.0;
const float R = 0.075;
const float KW = 0.35;
const float FAR = 70.0;

float hash13(vec3 p){ p = fract(p*0.1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }

// beams only: used for hits and normals
float beams(vec3 p, out vec4 m, out vec3 e){
  vec4 q = uR4 * vec4(p, uW);
  m = q - L * round(q / L);
  // each beam is the worldline of a lattice edge swept along w; its thickness breathes with w
  float r = R * (0.55 + 0.45*cos(3.14159*m.w/(0.5*L)));
  e = vec3(length(m.yz), length(m.xz), length(m.xy));
  return (min(min(e.x, e.y), e.z) - r) * 0.94;
}
float beamsOnly(vec3 p){ vec4 m; vec3 e; return beams(p, m, e); }

vec3 normalAt(vec3 p){
  const vec2 k = vec2(1., -1.); const float h = 0.0015;
  return normalize(k.xyy*beamsOnly(p + k.xyy*h) + k.yyx*beamsOnly(p + k.yyx*h) + k.yxy*beamsOnly(p + k.yxy*h) + k.xxx*beamsOnly(p + k.xxx*h));
}

vec3 sky(vec3 rd){
  float h = rd.y*0.5 + 0.5;
  vec3 c = mix(cSkyB, cSkyA, smoothstep(0.0, 1.0, h));
  vec3 sd = normalize(vec3(cos(uTime*0.05), 0.35 + 0.25*sin(uTime*0.031), sin(uTime*0.05)));
  float s = max(dot(rd, sd), 0.0);
  c += cSun * (pow(s, 600.0)*6.0 + pow(s, 12.0)*0.35) * uMod.x;
  return c;
}

void main(){
  vec2 uv = (gl_FragCoord.xy - 0.5*uRes) / uRes.y;
  float fl = uFov * (1.0 - 0.45*uWarp);
  vec3 rd = normalize(uCam * vec3(uv, fl));
  if (uMod.z > 0.001) {
    rd = normalize(rd + uMod.z*0.004*vec3(sin(uv.y*38.0 + uTime*3.1), sin(uv.x*31.0 - uTime*2.3), 0.0));
  }
  vec3 ro = uPos;

  float t = 0.05, hit = 0.0;
  float gS = 0.0, gF = 0.0, gB = 0.0, gD = 0.0;
  vec4 m; vec3 e;
  float steps = uSteps;
  for (int i = 0; i < 140; i++) {
    if (float(i) >= steps) break;
    vec3 p = ro + rd*t;
    float db = beams(p, m, e);
    float ew = length(m.xyz);                       // distance to the w-strands
    float fs = abs(m.y);                             // horizontal shelf planes
    vec4 q = uR4 * vec4(p, uW);
    vec3 cell = floor(q.xyz / L + 0.5);
    float shelfOn = step(0.62, hash13(cell + floor(q.w/L + 0.5)*7.0));
    float dt = clamp(min(db, max(ew*0.8, 0.06)), 0.01, 2.0);
    float fade = exp(-t*uFogD);
    gS += dt * fade * exp(-ew*ew*900.0);
    float inCell = smoothstep(1.7, 1.2, max(abs(m.x), abs(m.z)));
    gF += dt * fade * shelfOn * uShelf * inCell * exp(-fs*fs*400.0) * (0.6 + 0.4*sin(q.x*9.0 + q.z*5.0));
    gB += dt * fade * exp(-db*14.0);
    // travelling pulses along beams (data / time)
    float along = (e.x < e.y && e.x < e.z) ? q.x : (e.y < e.z ? q.y : q.z);
    float pulse = smoothstep(0.96, 1.0, fract(along/(L*2.0) - uTime*0.18 + hash13(cell)*3.0));
    gD += dt * fade * pulse * exp(-db*22.0);
    if (db < 0.0008*t) { hit = 1.0; break; }
    t += dt;
    if (t > FAR) break;
  }

  vec3 col;
  vec3 fogc = mix(cFog, sky(rd), 0.35);
  if (hit > 0.5) {
    vec3 p = ro + rd*t;
    vec3 n = normalAt(p);
    vec3 ld = normalize(uCam * vec3(0.4, 0.7, -0.2));
    float dif = max(dot(n, -rd), 0.0);
    float key = max(dot(n, ld), 0.0);
    float rim = pow(1.0 - dif, 3.0);
    vec3 base = cBeam;
    if (uIrid > 0.001) {
      vec3 ir = 0.5 + 0.5*cos(6.2832*(vec3(0.0, 0.33, 0.67) + dot(n, rd)*1.7 + uTime*0.03));
      base = mix(base, ir, uIrid);
    }
    vec3 h = normalize(-rd + ld);
    float spec = pow(max(dot(n, h), 0.0), 48.0);
    col = base*(0.06 + 0.6*dif + 0.4*key) + cStrand*rim*0.7 + vec3(spec)*0.7;
    col *= 1.0 / (1.0 + 0.006*t*t);
    col = mix(fogc, col, exp(-t*uFogD));
  } else {
    col = sky(rd);
    col = mix(fogc, col, 0.55);
  }
  col += cStrand * gS * 2.2;
  col += cShelf * gF * 0.8;
  col += cBeam * gB * 0.10;
  col += mix(cStrand, cBeam, 0.2) * gD * 1.4 * (0.25 + uMod.w*2.0);

  // marine snow / motes: three shells of drifting points
  if (uMod.y > 0.001) {
    for (int k = 1; k <= 3; k++) {
      float d = float(k)*2.2;
      if (hit > 0.5 && d > t) break;
      vec3 p = ro + rd*d + vec3(0.0, uTime*0.12, 0.0);
      vec3 c = floor(p*1.6);
      vec3 jp = (c + vec3(hash13(c), hash13(c+3.1), hash13(c+7.7))) / 1.6;
      float r = length(cross(jp - ro, rd));
      col += cStrand * uMod.y * 0.6 * smoothstep(0.007, 0.0, r - 0.0015*d) / float(k);
    }
  }

  // the fragment: analytic sphere and halo
  if (uFrag.w > 0.5) {
    vec3 oc = uFrag.xyz - ro;
    float tc = dot(oc, rd);
    if (tc > 0.0 && (hit < 0.5 || tc < t + 0.3)) {
      float h = length(oc - rd*tc);
      float pulse = 0.8 + 0.2*sin(uTime*4.0);
      float core = smoothstep(0.26, 0.06, h);
      float halo = 0.025 / (0.0015 + h*h) * pulse;
      float dist = exp(-tc*0.025);
      col += vec3(1.0, 0.78, 0.4) * (core*4.0 + halo*0.12) * dist;
      // a faint rotating cross so it reads as an object, not a star
      vec3 w = oc - rd*tc;
      float ang = atan(dot(w, uCam[1]), dot(w, uCam[0])) + uTime;
      col += vec3(1.0, 0.8, 0.45) * smoothstep(0.6, 0.0, h) * pow(abs(cos(ang*2.0)), 40.0) * 0.6 * dist;
    }
  }

  // rift streaks
  if (uWarp > 0.001) {
    float a = atan(uv.y, uv.x);
    float s = pow(abs(sin(a*37.0 + hash13(vec3(floor(a*37.0))) * 6.0)), 30.0);
    col += cStrand * s * uWarp * smoothstep(0.05, 0.8, length(uv)) * 1.5;
  }
  col += vec3(1.0, 0.92, 0.82) * uFlash;

  // tone map, vignette, grain
  col = col*(2.51*col + 0.03) / (col*(2.43*col + 0.59) + 0.14);
  float vig = smoothstep(1.25, 0.35, length(uv*vec2(0.9, 1.1)));
  col *= mix(0.55, 1.0, vig);
  col += (hash13(vec3(gl_FragCoord.xy, fract(uTime*24.0)*91.0)) - 0.5) * 0.018;
  outColor = vec4(pow(clamp(col, 0.0, 1.0), vec3(0.4545)), 1.0);
}`;
