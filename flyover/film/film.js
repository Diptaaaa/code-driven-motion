// A web page filmed as if it were a landscape. Every frame is computed from time in seek(t): no timers, no transitions.
const W = 1440, HH = 1152, F = 1880, LEN = 14.5, TILT = 56 * Math.PI / 180;
const HERO = 900, CARD_S = 1018 / 1440, CARD_TOP = 283;
const COPY = { brand: "Bakmi Contoh", line1: "Hangatnya sampai sini.", line2: "Semangkuk dulu, baru cerita." };
const FONT1 = '500 74px Geist, "Segoe UI Variable Display Semib", "Segoe UI Semibold"';
const FONT2 = 'italic 400 82px "Instrument Serif", "Sitka Display", Georgia';

const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const mix = (a, b, k) => a + (b - a) * k;
const ss = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const ss5 = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * x * (x * (6 * x - 15) + 10); };
const outC = (a, b, x) => 1 - Math.pow(1 - clamp((x - a) / (b - a)), 3);

// ------------------------------------------------------------------ camera
const CRUISE = 775, LY0 = 430;
const share = t => t < 1.25 ? .5 * ss(0, .6, t) : t < 7.3 ? mix(.5, 1, ss(1.25, 1.6, t)) : mix(1, .12, ss(7.3, 8.3, t)) * (1 - ss(8.4, 9, t));
const DT = 1 / 960, glideTab = [LY0], zoomTab = [0];
for (let i = 1; i <= LEN / DT; i++) {
  const t = (i - .5) * DT;
  glideTab.push(glideTab[i - 1] + share(t) * CRUISE * DT);
  zoomTab.push(zoomTab[i - 1] + ss(7.75, 8.35, t) * (1 - ss(8.95, 9.25, t)) * DT);
}
const tab = (T, t) => { const x = clamp(t / DT, 0, T.length - 1.001), i = x | 0; return mix(T[i], T[i + 1], x - i); };
const zoomEnd = zoomTab[zoomTab.length - 1];
let PH = 6550;                                   // page height, set from layers.json

function camera(t) {
  const dOver = PH * F / (HH - 84);
  const th = TILT * (1 - ss5(8.15, 8.95, t));
  let d = mix(1360, 1700, ss5(0, 6.5, t)), ly = tab(glideTab, t);
  d = Math.exp(mix(Math.log(d), Math.log(dOver), tab(zoomTab, t) / zoomEnd));
  const hold = PH - 534 * d / (F * Math.cos(th) + 534 * Math.sin(th));
  ly = mix(ly, hold, ss5(8.3, 8.65, t));
  let s = F / d, dive = 0;
  if (t > 9.25) {
    const s0 = F / dOver, c = clamp((t - 9.25) / .22);
    s = s0 * (1 + .035 * c * c * (2 - c)); ly = PH / 2;
    if (t > 9.47) {
      const u = clamp((t - 9.47) / .5), e = u < .5 ? 2 * u * u : 1 - 2 * (1 - u) * (1 - u);
      dive = u;
      const s1 = s0 * 1.035, hold2 = 1 + .02 * clamp((t - 9.97) / 4.53);
      s = Math.exp(mix(Math.log(s1), Math.log(CARD_S), e)) * hold2;
      const top0 = 576 - PH / 2 * s1, top1 = 601 - (601 - CARD_TOP) * hold2;
      const top = mix(mix(top0, 0, ss(0, .25, u)), top1, ss5(.5, 1, u));
      ly = (576 - top) / s;
    }
    d = F / s;
  }
  return { t, th, d, ly, s: Math.sin(th), c: Math.cos(th), dive };
}
window.camera = camera;

// ------------------------------------------------------------------ GL
const cv = document.createElement("canvas"); cv.width = W; cv.height = HH;
const gl = cv.getContext("webgl2", { alpha: false, antialias: false, preserveDrawingBuffer: true, powerPreference: "high-performance" });
gl.getExtension("EXT_color_buffer_float"); gl.getExtension("OES_texture_float_linear");
const ANI = gl.getExtension("EXT_texture_filter_anisotropic");
const out = document.getElementById("out"), g2 = out.getContext("2d", { willReadFrequently: true });

const HEAD = `#version 300 es
precision highp float; precision highp int;`;
const VS = HEAD + `
layout(location=0) in vec2 q;            // -1..1
uniform vec3 uP; uniform vec2 uHalf, uGrow; uniform vec2 uStand; // centre, half size, margin, (cos,sin)
uniform vec4 uCam; uniform vec2 uTh, uJit;                      // (ly,d,F,-), (sin,cos)
out vec2 vL;
void main(){
  vec2 l=q*(uHalf+uGrow); vL=l;
  vec3 p=vec3(uP.x+l.x, uP.y+l.y*uStand.x, uP.z-l.y*uStand.y);
  float dy=p.y-uCam.x;
  float dep=uCam.y-dy*uTh.x-p.z*uTh.y;
  float up=-dy*uTh.y+p.z*uTh.x;
  gl_Position=vec4(uCam.z*p.x/720.+uJit.x*dep, uCam.z*up/576.+uJit.y*dep, 0., dep);
}`;
const FS = HEAD + `
in vec2 vL; out vec4 o;
uniform sampler2D uT; uniform vec2 uHalf, uTex; uniform int uMode; // 0 piece 1 page 2 piece shadow 3 page shadow
uniform float uFocus, uSoft, uAlpha, uHaze, uRot, uFade, uBlur; uniform vec4 uRect; // rect: top,bottom,radius,-
const vec3 HAZE=vec3(.965,.972,.977), SH=vec3(.102,.129,.2);
float rr(vec2 p, vec2 c, vec2 h, float r){ vec2 d=abs(p-c)-h+r; return length(max(d,0.))+min(max(d.x,d.y),0.)-r; }
void main(){
  vec2 jx=dFdx(vL), jy=dFdy(vL);
  float dep=1./gl_FragCoord.w, px=max(length(jx),length(jy));
  float r = dep<uFocus ? 75.*(uFocus-dep)/dep : 6.*(dep-uFocus)/dep;
  r=min(max(r,uBlur),120.);
  if(uMode==3){
    float d=rr(vL,vec2(0.,(uRect.x+uRect.y)*.5),vec2(uHalf.x,(uRect.y-uRect.x)*.5),uRect.z);
    float a=1.-smoothstep(-uSoft,uSoft,d); o=vec4(SH*a,a)*uAlpha; return;
  }
  vec4 acc=vec4(0.); float ws=0.;
  bool sh=uMode==2;
  int n = (!sh && r<.7) ? 1 : 40;
  float k = n==1 ? 1. : max(1., r*.36);
  vec2 gx=jx*k, gy=jy*k;
  if(sh){ float e=max(uSoft*.34, r*px*.3); gx=vec2(e,0.); gy=vec2(0.,e); }
  gx/=uTex; gy/=uTex;
  for(int i=0;i<n;i++){
    float q=sqrt((float(i)+.5)/float(n)), a=float(i)*2.39996323+uRot;
    vec2 u=n==1?vec2(0.):q*vec2(cos(a),sin(a));
    vec2 l=vL + (jx*u.x+jy*u.y)*r;
    float w=1.;
    if(sh){ l=vL+(jx*u.x+jy*u.y)*r+u*uSoft; w=exp(-2.2*q*q); }
    vec4 c=textureGrad(uT, l/uTex+.5, gx, gy);
    if(uMode!=1){ vec2 e=abs(l)-uTex*.5; c*=step(max(e.x,e.y),0.); }   // nothing outside the captured tile
    if(uMode==1){
      float aa=max(px*.5,.3), y=l.y+uHalf.y;
      float full=clamp(.5-rr(l,vec2(0.),uHalf,24.)/aa,0.,1.)*uFade;
      float hero=clamp(.5-rr(vec2(l.x,y),vec2(0.,450.),vec2(720.,450.),uRect.z)/aa,0.,1.);
      vec3 col=mix(HAZE,c.rgb,y<900.?1.:uHaze);
      float m=max(hero,full); if(y<900. && uFade<1.) m=uRect.w>0.?hero:m;
      c=vec4(col*m,m);
    } else if(!sh) c.rgb=mix(HAZE*c.a,c.rgb,uHaze);
    acc+=c*w; ws+=w;
  }
  acc/=ws;
  o = sh ? vec4(SH*acc.a,acc.a)*uAlpha : acc*uAlpha;
}`;
const VQ = HEAD + `layout(location=0) in vec2 q; out vec2 v; void main(){ v=q*.5+.5; gl_Position=vec4(q,0.,1.); }`;
const FBG = HEAD + `in vec2 v; out vec4 o; void main(){ vec2 p=(v-.5)*vec2(1.25,1.); float k=smoothstep(.12,.8,length(p));
 o=vec4(mix(vec3(249.,251.,251.),vec3(242.,243.,246.),k)/255.,1.); }`;
const FCP = HEAD + `in vec2 v; out vec4 o; uniform sampler2D uT; uniform float uK,uN;
 float h(vec2 p){ p=fract(p*vec2(.1031,.11369)); p+=dot(p,p.yx+19.19); return fract((p.x+p.y)*p.x*43.7); }
 void main(){ vec3 c=texture(uT,v).rgb*uK; if(uN>0.) c+=(h(gl_FragCoord.xy)-.5)/255.; o=vec4(c,1.); }`;
function prog(vs, fs) {
  const p = gl.createProgram();
  for (const [ty, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) {
    const o = gl.createShader(ty); gl.shaderSource(o, s); gl.compileShader(o);
    if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(o));
    gl.attachShader(p, o);
  }
  gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(p));
  const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i).name; u[n] = gl.getUniformLocation(p, n); }
  return { p, u };
}
const PQ = prog(VS, FS), PB = prog(VQ, FBG), PC = prog(VQ, FCP);
const vb = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, vb);
gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
function target(fmt, type) {
  const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t);
  gl.texImage2D(gl.TEXTURE_2D, 0, fmt, W, HH, 0, gl.RGBA, type, null);
  for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, k, gl.NEAREST);
  const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f);
  gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0);
  return { t, f };
}
const SCN = target(gl.RGBA16F, gl.HALF_FLOAT), ACC = target(gl.RGBA16F, gl.HALF_FLOAT);
function texture(src) {
  const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t);
  gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, src); gl.generateMipmap(gl.TEXTURE_2D);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  if (ANI) gl.texParameterf(gl.TEXTURE_2D, ANI.TEXTURE_MAX_ANISOTROPY_EXT, 16);
  return t;
}
const img = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(Error(src)); i.src = src; });

// ------------------------------------------------------------------ scene
let page, L = {}, order = [], tileTex = [], markImg;
const TILE_BG = ["#ffffff", "#1d3e9e", "#ffd95a", "#1b2a5c"];
async function boot() {
  const J = await (await fetch("cap/layers.json")).json(); PH = J.H;
  page = texture(await img("cap/page.png"));
  const mk = await img("../../art/hasil/tanda.svg"), mc = await img("../../art/hasil/tanda-krem.svg"); markImg = mk;
  for (let i = 0; i < 4; i++) {
    const c = document.createElement("canvas"); c.width = c.height = 640; const x = c.getContext("2d");
    x.fillStyle = TILE_BG[i]; x.beginPath(); x.roundRect(64, 64, 512, 512, 124); x.fill();
    const m = i % 2 ? mc : mk, w = 330; x.imageSmoothingQuality = "high"; x.drawImage(m, 320 - w / 2, 320 - w * m.height / m.width / 2, w, w * m.height / m.width);
    tileTex.push(texture(c));
  }
  for (const l of J.layers) {
    if (l.id.startsWith("tile")) { L[l.id] = l; continue; }
    const im = await img(`cap/${l.id}.png`);
    L[l.id] = Object.assign(l, { tex: texture(im), cx: l.x + l.w / 2 - 720, cy: l.y + l.h / 2, tw: l.w + 2 * J.pad, th: l.h + 2 * J.pad }); order.push(l);
  }
  await document.fonts.ready;
  for (const f of [FONT1, FONT2]) await document.fonts.load(f).catch(() => 0);
  return { H: PH, layers: order.length, gpu: gl.getParameter(gl.getExtension("WEBGL_debug_renderer_info").UNMASKED_RENDERER_WEBGL), maxTex: gl.getParameter(gl.MAX_TEXTURE_SIZE) };
}

// height, stand-up angle and nudge of each captured piece at time t
const DEG = Math.PI / 180;
function pose(l, t, cam) {
  const id = l.id, flat = 1 - ss5(8.1, 8.9, t);        // everything lies down again for the overhead view
  let z = 24, a = 0, x = 0, y = 0;
  if (id === "bowl") { z = mix(30, 44, ss5(.1, 1.3, t)); a = 7 * ss5(.1, 1.3, t); }
  else if (id === "btn") z = 20;
  else if (/^chip_[abc]/.test(id)) { const k = ss5(.1 + .12 * (id.charCodeAt(5) - 97), 1.15 + .1 * (id.charCodeAt(5) - 97), t); z = mix(34, { a: 80, b: 66, c: 72 }[id[5]], k); a = 30 * k; }
  else if (id === "photo_a") { const k = ss5(1.35, 2.7, t); z = mix(24, 130, k); a = 46 * k; }
  else if (id === "photo_b") { const k = ss5(1.45, 2.75, t); z = mix(24, 104, k); a = 46 * k; }
  else if (id === "chip_d" || id === "chip_f") { const k = ss5(1.35, 2.6, t), sg = id === "chip_d" ? 1 : -1; z = mix(38, 200, k); a = 54 * k; x = sg * 92 * k; y = 130 * k; }
  else if (id === "chip_e") { const k = ss5(1.4, 2.6, t); z = mix(38, 150, k); a = 46 * k; }
  else if (id === "feature") { const k = ss5(5.45, 6.3, t); z = mix(22, 112, k); a = 30 * k; }
  else {
    const mid = { m: 2430, r: 3515, o: 5270 }[id[0]], p = ss5(-700, 100, cam.gl - mid);   // each group rises together as the camera reaches it
    const big = id[0] !== "m"; z = mix(20, big ? 34 : 28, p); a = (big ? 3 : 2) * p;
  }
  const back = 1 - ss5(650, 1350, cam.gl - l.cy);       // and settles again once it is far behind
  if (t > 2.7) { z = mix(24, z, back); a *= back; }
  const base = /^chip/.test(id) ? 26 : 20;
  return { x: l.cx + x * flat, y: l.cy + y * flat, z: mix(base, z, flat), a: a * DEG * flat };
}

// tiles: page seats -> corners -> out of the top; a passer-by at 5.4s; five on the end card
const SEAT = [[-668, -40, 120, 190], [-452, -104, 60, 146], [672, -34, 124, 178], [470, -108, 64, 140]];
function tiles(t, cam) {
  const r = [];
  if (t < 3.6) for (let i = 0; i < 4; i++) {
    const l = L["tile" + i], j = [0, 1, 3, 2][i], S = SEAT[j];
    const k = ss5(.1 + .05 * i, 1.2 + .05 * i, t), trail = 300 * ss(1.2, 2.4, t) + 120 * ss(2.2, 3.6, t);
    const arc = Math.sin(Math.PI * k);
    r.push({ tex: i, x: mix(l.x + 16 - 720, S[0], k), y: mix(l.y + 16, S[1], k) + trail, z: mix(5, S[2], k) + 70 * arc,
      size: mix(32, S[3], k), a: (34 * k) * DEG, alpha: 1 });
  }
  if (t > 4.3 && t < 6.6) r.push({ tex: 0, x: -455 - 170 * (t - 5.4) - 560 * Math.max(0, t - 5.4) ** 2, y: tab(glideTab, t) + 340 - 620 * (t - 5.4), z: 330, size: 170, a: 50 * DEG, alpha: 1 });
  if (t > 9.55) {
    const w = t - 9.97, kk = (a, b) => outC(a, b, t);
    const P = [ // sx, sy, size on screen, z, extra blur, enter-from
      [214, 300, 118, 70, 0, 9.62, -90, -60, 0], [1226, 292, 132, 90, 0, 9.66, 90, -70, 2],
      [1338, 650, 146, 130, 0, 9.72, 190, 20, 1],
      [70, 1092, 430, 700, 78, 9.6, -330, 190, 3], [1392, 1130, 480, 760, 92, 9.64, 330, 210, 1]];
    P.forEach(([sx, sy, sz, z, bl, t0, ox, oy, tex], i) => {
      const k = kk(t0, t0 + .62), dep = cam.d - z, q = dep / F;
      const X = sx + ox * (1 - k) + 5 * Math.sin(w * .7 + i * 1.7), Y = sy + oy * (1 - k) + 6 * Math.sin(w * .55 + i * 2.3);
      r.push({ tex, x: (X - 720) * q, y: cam.ly + (Y - 576) * q, z, size: sz * q, a: 0, alpha: ss(t0, t0 + .16, t), blur: bl, end: 1, rot: 0 });
    });
  }
  return r;
}

function quad(o) {
  const u = PQ.u;
  gl.uniform3f(u.uP, o.x, o.y, o.z); gl.uniform2f(u.uHalf, o.hx, o.hy); gl.uniform2f(u.uGrow, o.gx || 0, o.gy || 0);
  gl.uniform2f(u.uStand, Math.cos(o.a || 0), Math.sin(o.a || 0)); gl.uniform2f(u.uTex, o.tx || 1, o.ty || 1);
  gl.uniform1i(u.uMode, o.mode); gl.uniform1f(u.uAlpha, o.alpha ?? 1); gl.uniform1f(u.uHaze, o.haze ?? 1);
  gl.uniform1f(u.uSoft, o.soft || 0); gl.uniform1f(u.uFade, o.fade ?? 1); gl.uniform1f(u.uBlur, o.blur || 0);
  gl.uniform4f(u.uRect, ...(o.rect || [0, 0, 0, 0]));
  if (o.tex) gl.bindTexture(gl.TEXTURE_2D, o.tex);
  gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
}

function scene(t, jit, rot) {
  const cam = camera(t); cam.gl = tab(glideTab, t);
  gl.disable(gl.BLEND); gl.useProgram(PB.p); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
  gl.useProgram(PQ.p); const u = PQ.u;
  gl.uniform4f(u.uCam, cam.ly, cam.d, F, 0); gl.uniform2f(u.uTh, cam.s, cam.c); gl.uniform2f(u.uJit, jit[0] / 720, jit[1] / 576); gl.uniform1f(u.uRot, rot);
  const pcs = order.map(l => ({ l, ...pose(l, t, cam) }));
  // focus rides on whatever crosses the middle of the frame
  let zf = 0; for (const p of pcs) if (/^(photo|m\d|r\d|o\d|feature|bowl)/.test(p.l.id)) zf = Math.max(zf, p.z * Math.exp(-Math.pow((p.y - cam.ly) / (p.l.h * .55), 2)));
  gl.uniform1f(u.uFocus, cam.d - zf * cam.c);
  const v = cam.dive, haze = 1 - ss(0, .42, v), fade = 1 - ss(.34, .54, v), landed = v > .54 ? 1 : 0;
  const rad = mix(24, 38 / CARD_S, ss(.3, 1, v));
  const deep = Math.max(1, cam.d / 3200);
  for (const [soft, off, al] of [[150 * deep, 60, .2], [46, 16, .13]])
    for (const [bottom, k] of [[PH, fade], [HERO, 1 - fade]])          // the page's shadow leaves with the page, the card's arrives
      if (k > 0) quad({ mode: 3, tex: page, x: 0, y: off, z: 0, hx: 720, hy: 0, gx: soft + 60, gy: PH + soft + 400, rect: [0, bottom, rad, 0], soft, alpha: al * k * k });
  quad({ mode: 1, tex: page, x: 0, y: PH / 2, z: 0, hx: 720, hy: PH / 2, gx: 130, gy: 260, tx: 1440, ty: PH, haze, fade, rect: [0, 0, rad, landed] });
  const all = pcs.map(p => {
    const under = p.y > HERO; if (under && fade <= 0) return null;
    return { x: p.x, y: p.y, z: p.z, a: p.a, w: p.l.tw, h: p.l.th, tex: p.l.tex, tx: p.l.tw, ty: p.l.th, alpha: under ? fade : 1, haze: under ? haze : 1 };
  }).filter(Boolean);
  const T = tiles(t, cam).map(k => ({ x: k.x, y: k.y, z: k.z, a: k.a, w: k.size * 1.25, h: k.size * 1.25, tex: tileTex[k.tex], tx: k.size * 1.25, ty: k.size * 1.25, alpha: k.alpha, blur: k.blur, haze: 1, end: k.end }));
  const Q = all.concat(T).sort((a, b) => a.z - b.z);
  for (const p of Q) {
    if (p.blur) continue;                              // the two huge soft tiles hang far off the floor
    const soft = (7 + .5 * p.z) * 1.7, ca = Math.max(.35, Math.cos(p.a));
    quad({ mode: 2, tex: p.tex, x: p.x + .1 * p.z, y: p.y + 4 + .36 * p.z, z: 0, a: 0, hx: p.w / 2, hy: p.h * ca / 2, gx: soft + 60, gy: soft + 60, tx: p.w, ty: p.h * ca, soft, alpha: .26 * p.alpha * p.haze });
  }
  for (const p of Q) {
    const g = p.blur ? p.blur * 2.4 * cam.d / F : 40 + 120 * cam.d / F * (p.z > 60 ? 1 : .6);
    quad({ mode: 0, tex: p.tex, x: p.x, y: p.y, z: p.z, a: p.a, hx: p.w / 2, hy: p.h / 2, gx: g, gy: g * 1.5, tx: p.tx, ty: p.ty, alpha: p.alpha, haze: p.haze, blur: p.blur });
  }
}

// ------------------------------------------------------------------ end card type
function words(str, font, y, col, t0, step, t) {
  g2.font = font; g2.textBaseline = "alphabetic"; g2.letterSpacing = font === FONT1 ? "-2.4px" : "-1px";
  const w = g2.measureText(str).width; let x = (W - w) / 2;
  str.split(" ").forEach((s, i) => {
    const k = outC(t0 + i * step, t0 + i * step + .34, t);
    if (k > 0) {
      g2.save(); g2.globalAlpha = k; g2.fillStyle = col; const b = 12 * (1 - k); if (b > .15) g2.filter = `blur(${b}px)`;
      g2.fillText(s, x, y + 16 * (1 - k)); g2.restore();
    }
    x += g2.measureText(s + " ").width;
  });
}
function title(t) {
  if (t < 10.02) return;
  const k = ss(10.02, 10.3, t); g2.save(); g2.globalAlpha = k;
  g2.font = '600 21px Geist, "Segoe UI Variable Text Semibold", "Segoe UI Semibold"'; g2.letterSpacing = "-0.2px";
  const tw = g2.measureText(COPY.brand).width, w = tw + 74, x = (W - w) / 2, h = 46;
  g2.shadowColor = "rgba(26,33,51,.14)"; g2.shadowBlur = 22; g2.shadowOffsetY = 6; g2.fillStyle = "#fff";
  g2.beginPath(); g2.roundRect(x, 44, w, h, 23); g2.fill(); g2.shadowColor = "transparent";
  g2.imageSmoothingQuality = "high"; g2.drawImage(markImg, x + 18, 44 + 9, 28, 28 * markImg.height / markImg.width);
  g2.fillStyle = "#1b2a5c"; g2.textBaseline = "middle"; g2.fillText(COPY.brand, x + 54, 44 + h / 2 + 1); g2.restore();
  words(COPY.line1, FONT1, 169, "#15171c", 10.12, .06, t);
  words(COPY.line2, FONT2, 247, "#8b8b92", 10.36, .05, t);
}

// ------------------------------------------------------------------ public
const halton = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };
window.seek = function (t, n = 16, fps = 60) {
  gl.viewport(0, 0, W, HH);
  gl.bindFramebuffer(gl.FRAMEBUFFER, ACC.f); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
  for (let i = 0; i < n; i++) {
    const st = clamp(t + ((i + .5) / n - .5) * .7 / fps, 0, LEN);
    gl.bindFramebuffer(gl.FRAMEBUFFER, SCN.f);
    scene(st, n > 1 ? [halton(i + 1, 2) - .5, halton(i + 1, 3) - .5] : [0, 0], i * 2.399 / n * 7);
    gl.bindFramebuffer(gl.FRAMEBUFFER, ACC.f); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE);
    gl.useProgram(PC.p); gl.bindTexture(gl.TEXTURE_2D, SCN.t); gl.uniform1f(PC.u.uK, 1 / n); gl.uniform1f(PC.u.uN, 0); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    if (i % 4 === 3) gl.flush();
  }
  gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.disable(gl.BLEND); gl.useProgram(PC.p); gl.bindTexture(gl.TEXTURE_2D, ACC.t);
  gl.uniform1f(PC.u.uK, 1); gl.uniform1f(PC.u.uN, 1); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  g2.globalCompositeOperation = "copy"; g2.drawImage(cv, 0, 0); g2.globalCompositeOperation = "source-over";
  title(t);
};
window.ready = boot();
if (location.hash === "#play") ready.then(() => { const a = performance.now(); (function f() { seek(((performance.now() - a) / 1000) % (LEN + 1), 1); requestAnimationFrame(f); })(); });
