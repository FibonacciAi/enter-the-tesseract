(() => {
  'use strict';

  const zeros = window.TesseractZetaZeros;
  const originT = 11;
  const unitsPerHeight = 7;
  const gateCount = 16;
  const sonarCutoff = 240;
  const sonarWidth = 512;

  const header = `
precision highp float;
uniform vec2 u_resolution;
uniform vec3 u_cameraPosition;
uniform mat3 u_cameraMatrix;
uniform float u_zoom;
const float PI = 3.141592654;
const float TAU = 6.283185307;
vec3 sightline() {
  vec2 screen = (2.0 * gl_FragCoord.xy - u_resolution) / u_resolution.y;
  return normalize(u_cameraMatrix * vec3(screen, u_zoom));
}
float ink(float distanceToLine, float width) {
  return 1.0 - smoothstep(0.0, width, abs(distanceToLine));
}
float hash(vec2 point) {
  vec3 p = fract(vec3(point.xyx) * vec3(.1031, .1030, .0973));
  p += dot(p, p.yzx + 33.33);
  return fract((p.x + p.y) * p.z);
}
float stars(vec3 ray) {
  vec2 uv = vec2(atan(ray.x, ray.z) / TAU, asin(clamp(ray.y,-1.,1.)) / PI);
  vec2 cells = uv * vec2(480., 240.);
  vec2 id = floor(cells);
  vec2 offset = vec2(hash(id), hash(id + 29.)) * .72 + .14;
  float d = length(fract(cells) - offset);
  return step(.973, hash(id + 11.)) * exp(-24. * d * d);
}
float planeDepth(float origin, float direction, float level) {
  if (abs(direction) < .0001) return 10000.;
  float t = (level - origin) / direction;
  return t > 0. ? t : 10000.;
}
`;

  const criticalLine = header + `
uniform vec4 u_gates[${gateCount / 4}];
uniform sampler2D u_sonar;
void main() {
  vec3 eye = u_cameraPosition, ray = sightline();
  vec3 ice = vec3(.25,.84,.93), gold = vec3(1.,.60,.21);
  float horizon = exp(-5.5 * abs(ray.y));
  vec3 color = vec3(.022,.026,.084) + horizon * vec3(.05,.105,.155);
  color += stars(ray) * vec3(.57,.76,.93);
  float ground = planeDepth(eye.y, ray.y, -7.2);
  if (ground < 420.) {
    vec3 p = eye + ground * ray;
    float fade = exp(-ground * .009);
    float width = max(.045, ground / u_resolution.y * 1.8);
    float height = ${originT}. - p.z / ${unitsPerHeight}.;
    float tTick = abs(fract(height + .5) - .5) * ${unitsPerHeight}.;
    float xTick = abs(fract(p.x / 4. + .5) - .5) * 4.;
    vec3 floorColor = vec3(.023,.070,.103);
    floorColor += vec3(.07,.18,.22) * max(ink(tTick,width),ink(xTick,width)) * .55;
    // A strip from log(1.5) to log(24). Its brightness follows the explorer's finite zero sum.
    float u = (p.x + 17.) / 34.;
    if (u >= 0. && u <= 1.) {
      float signal = (texture2D(u_sonar,vec2((u * ${sonarWidth-1}. + .5) / ${sonarWidth}.,.5)).r * 2. - 1.) * 8.;
      floorColor += ice * max(signal,0.) * .13 + vec3(.53,.24,.53) * max(-signal,0.) * .12;
      float trace = mod(-p.z + 14.,28.) - 14. - signal * 1.42;
      floorColor += ice * ink(trace, width + .095) * .76;
    }
    floorColor += gold * (.95 * ink(p.x, width + .09) + .13 * exp(-abs(p.x)*2.));
    color = mix(color, floorColor, fade);
  }
  if (abs(ray.z) > .0001) {
    for (int group=0; group<${gateCount / 4}; ++group) {
    for (int i=0; i<4; ++i) {
      // Each entry is the signed world-space offset to a tabulated zero, relative to the eye.
      float depth = u_gates[group][i] / ray.z;
      if (depth <= 0. || depth > min(ground,225.)) continue;
      vec2 p = eye.xy + depth * ray.xy - vec2(0.,.65);
      float radius = length(p), angle = atan(p.y,p.x);
      float width = clamp(depth / u_resolution.y * 1.7,.044,.38);
      float mainRing = abs(radius - 7.65);
      float ticks = step(.77,cos(angle * 48.)) * ink(radius - 8.24,.36 + width);
      float outer = ink(radius - 8.85,width + .045);
      float light = exp(-depth * .011);
      color += light * (gold * (1.35 * ink(mainRing, width + .13) + .42 * exp(-mainRing*2.55) + .66*ticks)
                     + ice * (.52 * outer + .16 * exp(-abs(radius-8.85)*2.2)));
    }
    }
  }
  gl_FragColor = vec4(1. - exp(-max(color,0.) * 1.35),1.);
}`;

  const spacing = 38;
  const firstTorus = 21;
  const spaceOfTori = header + `
vec2 cmul(vec2 a, vec2 b) { return vec2(a.x*b.x-a.y*b.y, a.x*b.y+a.y*b.x); }
const float spacing = ${spacing}.;
const float firstTorus = ${firstTorus}.;
float cell(float z) { return floor((-z - firstTorus) / spacing + .5); }
float centerX(float family) { return mix(3.2,-3.2,family); }
vec2 floorTau(vec3 p) {
  float progress = (-p.z - firstTorus) / spacing;
  float family = .5 - .5*cos(PI*progress);
  return vec2(.5*family + (p.x-centerX(family))*.070,
              exp(.97*sin(PI*progress) + log(.866025404)*family));
}
// The explorer's six-term E4 and Delta product on the reduced fundamental domain.
vec2 jLog(vec2 tau, out vec2 reduced) {
  vec2 t=tau;
  for (int n=0;n<14;++n) {
    t.x -= floor(t.x+.5);
    float r=dot(t,t);
    if (r >= 1.-.000001) break;
    t=vec2(-t.x,t.y)/r;
  }
  reduced=t;
  vec2 q=exp(-TAU*t.y)*vec2(cos(TAU*t.x),sin(TAU*t.x));
  vec2 e4=vec2(1.,0.), qn=vec2(1.,0.);
  float lp=0.,ap=0.;
  for (int n=1;n<=6;++n) {
    float sigma=n==1?1.:n==2?9.:n==3?28.:n==4?73.:n==5?126.:252.;
    qn=cmul(qn,q);
    e4+=240.*sigma*qn;
    vec2 w=vec2(1.,0.)-qn;
    lp+=log(length(w)); ap+=atan(w.y,w.x);
  }
  return vec2(3.*log(max(length(e4),.0000001))+TAU*t.y-24.*lp,
              3.*atan(e4.y,e4.x+.000000001)-TAU*t.x-24.*ap);
}
vec3 ringCoordinates(vec3 p, out float family) {
  float k=cell(p.z); family=mod(k,2.);
  p-=vec3(centerX(family),1.0,-firstTorus-spacing*k);
  float yaw=mix(.55,-.66,family), c=cos(yaw),s=sin(yaw);
  p.xz=mat2(c,-s,s,c)*p.xz;
  p.yz=mat2(.985,-.173,.173,.985)*p.yz;
  return p;
}
float solid(vec3 p) {
  float family; vec3 q=ringCoordinates(p,family);
  return length(vec2(length(q.xy)-5.95,q.z))-1.53;
}
vec3 woven(vec3 q, float family, vec3 n, vec3 ray, float depth) {
  float u=atan(q.y,q.x)/TAU, v=atan(q.z,length(q.xy)-5.95)/TAU;
  // In lattice coordinates the square has two shortest directions, the hexagon three.
  vec3 d=abs(fract(vec3(u,v,u+v)*12.+.5)-.5);
  float width=clamp(.033+depth/u_resolution.y*.22,.033,.17);
  float warp=ink(d.x,width),weft=ink(d.y,width);
  float bias=family*ink(d.z,width);
  vec3 base=mix(vec3(.06,.30,.31),vec3(.36,.10,.16),family);
  vec3 fiber=mix(vec3(.20,.96,.79),vec3(1.,.46,.40),family);
  float lit=.28+.74*max(dot(n,normalize(vec3(-.34,.82,.45))),0.);
  float rim=pow(clamp(1.-abs(dot(n,-ray)),0.,1.),2.);
  float joints=warp*weft;
  vec2 filaments=abs(fract(vec2(u,v)*48.+.5)-.5);
  float silk=(ink(filaments.x,.09)+ink(filaments.y,.09))*.13;
  float gleam=pow(max(dot(reflect(-normalize(vec3(-.34,.82,.45)),n),-ray),0.),18.);
  return base*(lit+.18) + fiber*(.20*rim+warp*.80+weft*.46+.56*bias+silk)
         + vec3(.64,.88,.83)*gleam + vec3(1.,.77,.40)*joints*.72 + rim*vec3(.15,.26,.30);
}
void main() {
  vec3 eye=u_cameraPosition,ray=sightline();
  float horizon=exp(-4.6*abs(ray.y));
  vec3 sky=vec3(.028,.045,.082)+vec3(.055,.13,.17)*horizon;
  sky+=stars(ray)*vec3(.55,.72,.77)*.64;
  float ground=planeDepth(eye.y,ray.y,-6.8);
  vec3 color=sky;
  if (ground<290.) {
    vec3 p=eye+ray*ground; vec2 r;
    vec2 tau=floorTau(p);
    vec2 j=jLog(tau,r);
    vec3 phase=.5+.5*cos(j.y+vec3(0.,2.1,4.2));
    phase=mat3(.41,.13,.14,.11,.48,.48,.31,.22,.48)*phase;
    float bands=.5+.5*cos(j.x*2.15);
    vec3 floorColor=vec3(.028,.064,.098) + phase*(.095+.13*bands);
    float w=clamp(ground/u_resolution.y*.036,.003,.055);
    float seams=min(abs(abs(r.x)-.5),abs(length(r)-1.));
    floorColor+=vec3(.96,.65,.22)*ink(seams,w)*.8 + vec3(.19,.69,.66)*ink(r.x,w)*.52;
    float tile=tau.y/max(r.y,.866);
    float footprint=ground*(.065+.0025*ground)/u_resolution.y;
    float resolved=smoothstep(.8,3.,tile/max(.0001,footprint));
    color=mix(sky,floorColor,exp(-ground*.010)*resolved);
  }
  float depth=.025, limit=min(ground,138.); bool hit=false;
  for (int i=0;i<76;++i) {
    if (depth>=limit) break;
    float distanceToSolid=abs(solid(eye+ray*depth));
    if (distanceToSolid < max(.012,depth/u_resolution.y*.22)) {hit=true;break;}
    depth+=min(distanceToSolid,8.);
  }
  if (hit) {
    vec3 p=eye+depth*ray; float family;
    vec3 q=ringCoordinates(p,family);
    vec2 h=vec2(.027,0.);
    vec3 n=normalize(vec3(solid(p+h.xyy)-solid(p-h.xyy),
                          solid(p+h.yxy)-solid(p-h.yxy),
                          solid(p+h.yyx)-solid(p-h.yyx)));
    color=mix(sky,woven(q,family,n,ray,depth),exp(-depth*.007));
  }
  gl_FragColor=vec4(1.-exp(-max(color,0.)*1.65),1.);
}`;

  function firstAtOrAbove(height) {
    let lo=0, hi=zeros.length;
    while (lo<hi) {
      const mid=(lo+hi)>>>1;
      if (zeros[mid]<height) lo=mid+1;
      else hi=mid;
    }
    return lo;
  }

  // The same triangularly weighted explicit-formula signal as Critical Line Deep.
  let sonarPixels;
  function getSonarPixels() {
    if (sonarPixels) return sonarPixels;
    const pixels=new Uint8Array(sonarWidth);
    const count=firstAtOrAbove(sonarCutoff);
    for (let i=0; i<sonarWidth; i++) {
      const lx=Math.log(1.5)+Math.log(16)*i/(sonarWidth-1);
      let sum=0;
      for (let j=0;j<count;j++) sum+=(1-zeros[j]/sonarCutoff)*Math.cos(zeros[j]*lx);
      const value=-sum*Math.exp(lx/2)*4*Math.PI/sonarCutoff;
      pixels[i]=Math.round(255*Math.max(0,Math.min(1,.5+value/16)));
    }
    sonarPixels=pixels;
    return pixels;
  }
  const textures=new WeakMap();
  const gates=new Float32Array(gateCount);
  function bind(gl, loc, frame) {
    if (loc.u_gates == null && loc.u_sonar == null) return;
    if (loc.u_gates != null) {
      const t=originT-frame.cameraPosition.z/unitsPerHeight;
      const pivot=firstAtOrAbove(t);
      const start=Math.max(0,Math.min(zeros.length-gateCount,pivot-gateCount/2));
      for (let i=0;i<gateCount;i++) gates[i]=(t-zeros[start+i])*unitsPerHeight;
      gl.uniform4fv(loc.u_gates,gates);
    }
    if (loc.u_sonar != null) {
      gl.activeTexture(gl.TEXTURE2);
      let tex=textures.get(gl);
      if (!tex || !gl.isTexture(tex)) {
        tex=gl.createTexture();
        if (!tex) { gl.activeTexture(gl.TEXTURE0); return; }
        gl.bindTexture(gl.TEXTURE_2D,tex);
        gl.texImage2D(gl.TEXTURE_2D,0,gl.LUMINANCE,sonarWidth,1,0,gl.LUMINANCE,gl.UNSIGNED_BYTE,getSonarPixels());
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
        textures.set(gl,tex);
      } else gl.bindTexture(gl.TEXTURE_2D,tex);
      gl.uniform1i(loc.u_sonar,2);
      gl.activeTexture(gl.TEXTURE0);
    }
  }
  const presets=[
    {slug:'critical-line',name:'Critical Line',code:criticalLine,explorer:'zeta.html',
     blurb:'Fly through the zeros of the Riemann zeta function. Each gold hoop marks a zero. On the floor, their waves add up to the prime sonar trace.',
     status:['GOLD HOOPS MARK ZEROS ON THE CRITICAL LINE.','THE SPACING BETWEEN HOOPS IS THE MEASURED GAP IN HEIGHT.','THE FLOOR SAMPLES PRIME SONAR FROM x = 1.5 TO 24, WITH HEIGHT CUTOFF 240.']},
    {slug:'space-of-tori',name:'Space of Tori',code:spaceOfTori,explorer:'tori.html',
     blurb:'Fly through a square lattice woven in aqua and a hexagonal one in coral. The floor maps the phase of the modular j-invariant.',
     status:['THE AQUA TORUS CARRIES THE SQUARE LATTICE.','THREE SHORTEST LATTICE DIRECTIONS CROSS ON THE CORAL TORUS.','FLOOR COLOR FOLLOWS THE PHASE OF THE MODULAR j-INVARIANT.']}
  ];
  function initialIndex(all,saved) {
    const slug=new URLSearchParams(location.search).get('world');
    const index=all.findIndex(p=>p.slug===slug || (slug==='tesseract'&&p.name==='Tesseract'));
    return index<0 ? Math.max(0,Math.min(all.length-1,saved|0)) : index;
  }
  function readout(world, position) {
    if (world==='Critical Line') {
      const t=originT-position.z/unitsPerHeight;
      const i=firstAtOrAbove(t);
      if (i===zeros.length) return {label:'Last zero passed',value:'#'+zeros.length};
      return {label:'Next zero · t',value:'#'+(i+1)+' · '+zeros[i].toFixed(3)};
    }
    if (world==='Space of Tori') {
      const phase=(-position.z-firstTorus)/spacing;
      const family=.5-.5*Math.cos(Math.PI*phase);
      const x=.5*family+(position.x-(3.2-6.4*family))*.070;
      const y=Math.exp(.97*Math.sin(Math.PI*phase)+Math.log(Math.sqrt(3)/2)*family);
      return {label:'Floor τ',value:x.toFixed(2)+' + '+y.toFixed(2)+'i'};
    }
    return null;
  }
  const preview={
    time:0,zoom:1.5,motion:0,warp:0,activations:[],fragments:[],
    cameraMatrix:new Float32Array([1,0,0,0,1,0,0,0,-1]),
    cameraPosition:{x:0,y:.65,z:3.5}
  };
  function previewFrame(name,width) {
    if (!presets.some(world=>world.name===name)) return null;
    preview.cameraPosition.x=width>780?-5.7:0;
    return preview;
  }
  window.TesseractMathFlight={presets,initialIndex,bind,readout,previewFrame};
})();
