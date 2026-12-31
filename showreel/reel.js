"use strict";
// One bowl of noodles in 40 s. Every frame is a pure function of time: draw(t) -> seek(frame) with motion blur.
const W = 1920, H = 1080, CX = 960, CY = 540, TAU = Math.PI * 2;
const RED = "#C8203A", BLUE = "#1D3E9E", DEEP = "#14307F", NAVY = "#1B2A5C", INK = "#0E1738", CREAM = "#FFF6E6", PINK = "#F6AFC1", YELLOW = "#FFD95A", YOLK = "#FFB01F", GOLD = "#E9A23B";
const HOURS = Array.from({ length: 12 }, (_, i) => 4 + 3 * ((i + 1) / 12) ** .6);            // same list as score.py
const NEST = [.5, .4, .32, .26, .2, .17, .15].reduce((a, d) => (a.push(a[a.length - 1] + d), a), [29]);

// ---------- maths
const cl = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, mix = (a, b, k) => a + (b - a) * k;
const P = (t, a, b) => cl((t - a) / (b - a)), ss = (a, b, t) => { const x = P(t, a, b); return x * x * (3 - 2 * x); };
const eo = (x, n = 3) => 1 - (1 - cl(x)) ** n, ex = x => x >= 1 ? 1 : 1 - 2 ** (-10 * cl(x)), ei = (x, n = 3) => cl(x) ** n;
const eio = x => (x = cl(x)) < .5 ? 4 * x ** 3 : 1 - (2 - 2 * x) ** 3 / 2;
const back = (x, s = 1.9) => { x = cl(x) - 1; return 1 + (s + 1) * x ** 3 + s * x * x; };
const hs = (i, k = 0) => { const x = Math.sin(i * 127.1 + k * 311.7 + 1.3) * 43758.5453; return x - Math.floor(x); };
const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
const blend = (a, b, k) => { a = rgb(a); b = rgb(b); return `rgb(${a.map((v, i) => mix(v, b[i], k) | 0)})`; };

// ---------- GL plumbing
const cv = document.createElement("canvas"); cv.width = W; cv.height = H; document.body.append(cv);
const gl = cv.getContext("webgl2", { alpha: false, antialias: false, preserveDrawingBuffer: true, powerPreference: "high-performance" });
gl.getExtension("EXT_color_buffer_float"); gl.getExtension("EXT_float_blend");
const c2 = document.createElement("canvas"); c2.width = W; c2.height = H; const c = c2.getContext("2d");
const FS = `#version 300 es
precision highp float; in vec2 uv; out vec4 o; `;
const VS = `#version 300 es
out vec2 uv; void main(){ vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2); uv=p; gl_Position=vec4(p*2.-1.,0,1);} `;
function prog(vs, fs) {
  const p = gl.createProgram();
  for (const [k, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) {
    const h = gl.createShader(k); gl.shaderSource(h, s); gl.compileShader(h);
    if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(h)); gl.attachShader(p, h);
  }
  gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(p));
  const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i).name; u[n] = gl.getUniformLocation(p, n); }
  return { p, u };
}
const tex = () => { const x = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, x); for (const [k, v] of [[10241, 9729], [10240, 9729], [10242, 33071], [10243, 33071]]) gl.texParameteri(gl.TEXTURE_2D, k, v); return x; };
function target(f = gl.RGBA8, ty = gl.UNSIGNED_BYTE) {
  const x = tex(); gl.texImage2D(gl.TEXTURE_2D, 0, f, W, H, 0, gl.RGBA, ty, null);
  const b = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, b); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, x, 0); return { x, b };
}
const pool = Array.from({ length: 7 }, () => target()), ACC = target(gl.RGBA16F, gl.HALF_FLOAT), cTex = tex();
let echo = false, depth = 0; const bind = () => gl.bindFramebuffer(gl.FRAMEBUFFER, pool[depth].b);
const NOISE = `
float h2(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float ns(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
float fb(vec2 p){ float a=.5,s=0.; for(int i=0;i<4;i++){ s+=a*ns(p); p=mat2(1.6,1.2,-1.2,1.6)*p; a*=.5; } return s; }`;
const pLayer = prog(VS, FS + `uniform sampler2D T; uniform float A; void main(){ o=texture(T,uv)*A; }`);
const pBroth = prog(VS, FS + NOISE + `uniform sampler2D T; uniform float t; uniform vec2 C; uniform float spin;
void main(){ float m=texture(T,uv).a; if(m<=0.){ o=vec4(0); return; }
  vec2 p=(uv*vec2(16,9)-C)*.42; float r=length(p), a=spin/(1.+r*.9); p=mat2(cos(a),-sin(a),sin(a),cos(a))*p;
  vec2 q=vec2(fb(p+t*.25),fb(p+vec2(5.2,1.3)-t*.2)); float f=fb(p*1.3+2.6*q);
  vec3 k=mix(vec3(.78,.29,.05),vec3(.96,.55,.12),smoothstep(.25,.6,f)); k=mix(k,vec3(1.,.76,.36),smoothstep(.55,.8,f)); k=mix(k,vec3(.62,.16,.04),smoothstep(.55,.85,q.x)*.7);
  for(int L=0;L<2;L++){ vec2 g=p*(1.5+float(L)*1.7)+q*.8+float(L)*7.; vec2 id=floor(g); float rr=.12+.3*h2(id+3.); vec2 e=fract(g)-.5-(vec2(h2(id),h2(id+9.))-.5)*(.9-2.*rr)*1.; float d=length(e);
    float in_=smoothstep(rr,rr-.03,d)*step(.35,h2(id+17.)); float edge=in_*smoothstep(rr-.07,rr-.02,d); k=mix(k,vec3(1.,.82,.42),in_*.28); k=mix(k,vec3(1.,.93,.7),edge*.75);
    k=mix(k,vec3(1.,.98,.9),in_*smoothstep(rr*.28,rr*.1,length(e-vec2(-.35,.35)*rr))*.85); }
  o=vec4(k*m,m); }`);
const pCirc = prog(VS, FS + `uniform sampler2D T; uniform vec3 C; void main(){ float d=length(uv*vec2(1920,1080)-C.xy); float a=clamp(C.z-d+.5,0.,1.); o=vec4(texture(T,uv).rgb,1)*a; }`);
const pAcc = prog(VS, FS + `uniform sampler2D T; uniform float k; void main(){ vec3 v=texture(T,uv).rgb; o=vec4(v*v*k,k); }`);
const pPost = prog(VS, FS + `uniform sampler2D T; uniform vec4 S; uniform vec3 cam; uniform float seed;
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031+seed); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
void main(){ vec2 u=(uv-.5)/cam.z+.5+cam.xy; vec2 d=(u-.5)*vec2(1.7778,1); float r=length(d); vec2 n=d/max(r,1e-4);
  float w=exp(-pow((r-S.x)/S.y,2.))*S.z; vec2 k=n*w/vec2(1.7778,1);
  vec3 v=vec3(texture(T,u-k*1.12).r,texture(T,u-k).g,texture(T,u-k*.88).b); v=sqrt(v); v*=1.-.06*smoothstep(.55,1.1,r); o=vec4(v+(h(gl_FragCoord.xy)-.5)*.012,1); }`);
// particles: one cloud that collapses, explodes and becomes the bowl
const pPart = prog(`#version 300 es
layout(location=0) in vec2 aT; layout(location=1) in vec3 aC; layout(location=2) in vec4 aS;
uniform float mode,t; uniform vec3 B; out vec4 col; const float PI=6.2831853;
void main(){ vec3 p; float sz=1., al=1.; vec3 k=aC;
  if(mode<.5){ float u=clamp(t/2.,0.,1.); float r0=180.+1500.*pow(aS.x,.7), life=pow(1.-u,.55+.9*aS.y); float r=r0*life; float a=aS.z*PI+ (2.2*t+ 5.5*u*u*u)*(420./(r+260.))*1.5;
    float tl=1.12-.35*u; vec3 q=vec3(cos(a)*r,(aS.w-.5)*r*.28*(1.-u),sin(a)*r); float w=.5+.25*t; q.xy=mat2(cos(.35),-sin(.35),sin(.35),cos(.35))*q.xy; p=vec3(q.x,q.y*cos(tl)-q.z*sin(tl)*.55,q.z*cos(tl)); al=smoothstep(0.,.35,t+aS.x*.3); sz=.8+.9*aS.y; k=mix(k,vec3(1.,.72,.25),.35+.4*u); }
  else { float c=aS.x*2.-1., s=sqrt(1.-c*c), f=aS.y*PI; vec3 d=vec3(cos(f)*s,c,sin(f)*s); float R=(1.-exp(-3.4*t))*(260.+900.*pow(aS.z,.6))+60.*t; float w=.9*t; vec3 e=d*R; e.xz=mat2(cos(w),-sin(w),sin(w),cos(w))*e.xz; e.z=e.z*.55+150.; al=smoothstep(-560.,-330.,e.z);
    float q=clamp((t-.75-.55*aS.w)/.95,0.,1.); q=q*q*(3.-2.*q); q=q*q*(3.-2.*q); vec2 g=aT*B.z; float tw=(1.-q)*2.4; g=mat2(cos(tw),-sin(tw),sin(tw),cos(tw))*g; p=mix(e,vec3(g,0.),q)+vec3(0.,0.,-260.*sin(q*3.14159)*aS.z); p.xy+=B.xy*q; al=mix(al,1.,q); sz=mix(1.+.9*aS.y,1.,q); k=mix(mix(k,vec3(1.,.78,.35),.8*exp(-1.5*t)),k,q); }
  float z=1500./(1500.+p.z); vec2 s=p.xy*z; gl_Position=vec4(s/vec2(960.,540.),0,1); if(p.z<-1300.) gl_Position=vec4(9.); gl_PointSize=max(1.5,sz*z*(mode<.5?4.:max(4.,6.5*B.z*1.05))); col=vec4(k,al); }`,
  `#version 300 es
precision highp float; in vec4 col; out vec4 o; uniform float A; void main(){ float d=length(gl_PointCoord-.5); float a=smoothstep(.5,.36,d)*col.a*A; o=vec4(col.rgb*a,a); }`);
let partVAO, partN = 0; const nullVAO = gl.createVertexArray();

function full(p, texture) { gl.useProgram(p.p); gl.bindVertexArray(nullVAO); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, texture); gl.drawArrays(gl.TRIANGLES, 0, 3); }
function flush(broth) {                        // hand the 2D canvas to the GPU; its shape can be filled with moving broth
  gl.bindTexture(gl.TEXTURE_2D, cTex); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, c2);
  bind(); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
  if (broth) { gl.useProgram(pBroth.p); gl.uniform1f(pBroth.u.t, broth.t); gl.uniform2f(pBroth.u.C, 8, 4.5); gl.uniform1f(pBroth.u.spin, broth.spin || 0); full(pBroth, cTex); }
  else { gl.useProgram(pLayer.p); gl.uniform1f(pLayer.u.A, 1); full(pLayer, cTex); }
  c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.clearRect(0, 0, W, H);
}
function particles(mode, t, bx, by, s, A = 1) {
  bind(); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.useProgram(pPart.p); const u = pPart.u;
  gl.uniform1f(u.mode, mode); gl.uniform1f(u.t, t); gl.uniform3f(u.B, bx - CX, CY - by, s); gl.uniform1f(u.A, A); gl.bindVertexArray(partVAO); gl.drawArrays(gl.POINTS, 0, partN); gl.bindVertexArray(null);
}
function portal(r, x, y, fn) {                 // another scene seen through a growing circle
  if (r <= 0) return; flush(); depth++; bind(); fn(); flush(); const src = pool[depth].x; depth--; bind();
  gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.useProgram(pCirc.p); gl.uniform3f(pCirc.u.C, x, H - y, r); full(pCirc, src);
}

// ---------- 2D helpers
const bg = k => { c.fillStyle = k; c.fillRect(0, 0, W, H); };
const font = s => `condensed 700 ${s}px Bahnschrift`;
const circ = (x, y, r) => { c.beginPath(); c.arc(x, y, Math.max(0, r), 0, TAU); };
const disc = (x, y, r, k) => { c.fillStyle = k; circ(x, y, r); c.fill(); };
const CAP = .70, wc = {};
const width = (s, z) => { const k = s; if (!(k in wc)) { c.save(); c.font = font(200); wc[k] = c.measureText(s).width / 200; c.restore(); } return wc[k] * z; };
function type(s, x, y, z, k, al = "left") { c.font = font(z); c.fillStyle = k; c.textAlign = al; c.textBaseline = "alphabetic"; c.fillText(s, x, y + z * CAP / 2); }     // y = optical middle
function letters(s, x, y, z, k, al, fn) {      // each letter gets its own motion
  const w = width(s, z); let px = al === "center" ? x - w / 2 : al === "right" ? x - w : x; c.font = font(z); c.fillStyle = k; c.textAlign = "center"; c.textBaseline = "alphabetic";
  for (let i = 0; i < s.length; i++) {
    const a = width(s.slice(0, i), z), b = width(s.slice(0, i + 1), z), m = fn(i, s.length); if (m.a === 0) continue;
    c.save(); c.globalAlpha *= m.a ?? 1; c.translate(px + (a + b) / 2 + (m.x || 0), y + (m.y || 0)); c.rotate(m.r || 0); c.scale(m.sx ?? m.s ?? 1, m.sy ?? m.s ?? 1); c.fillText(s[i], 0, z * CAP / 2); c.restore();
  }
}
function masked(s, x, y, z, k, al, t, t0, st = .03, out = 1e9, du = .5) {        // letters rise out of a hidden line, and leave upwards
  c.save(); c.beginPath(); c.rect(0, y - z * .43, W, z * .86); c.clip();
  letters(s, x, y, z, k, al, i => { const e = ex((t - t0 - i * st) / du), o = ei((t - out - i * st * .5) / .22, 2); return { y: (1 - e) * z * .95 - o * z * .95, a: e <= 0 || o >= 1 ? 0 : 1 }; }); c.restore();
}
const pic = (im, x, y, w, r = 0) => { const h = w * im.height / im.width; c.save(); c.translate(x, y); if (r) c.rotate(r); c.drawImage(im, -w / 2, -h / 2, w, h); c.restore(); };

// ---------- pictures
const I = {}, small = {}, BOWLS = ["bakmi-spesial", "bakmi-putih", "mie-pedas-kuah", "pangsit-pedas", "bakmi-wijen", "nasi-telur-kecap", "mie-kuah-rempah", "nasi-sapi-bara", "mie-goreng-cabai", "nasi-ayam-bara", "nasi-sapi-jamur", "nasi-ikan-mentega", "produk"];
const load = async (n, w) => { const i = new Image(); i.src = `../art/hasil/${n}.svg`; await i.decode(); const h = Math.round(w * i.height / i.width), o = new OffscreenCanvas(w, h); o.getContext("2d").drawImage(i, 0, 0, w, h); I[n] = await createImageBitmap(o); };   // art/ draws them, we only rasterise
let GLYPH = [], ringTex = []; const WIDE = 1130;             // drawn width of the final bowl
window.ready = (async () => {
  await Promise.all([...BOWLS.map(n => load(n, 1200)), load("tanda", 540), load("tanda-krem", 270), load("maskot", 760)]);
  for (const n of BOWLS) small[n] = await createImageBitmap(I[n], { resizeWidth: 150, resizeHeight: Math.round(150 * I[n].height / I[n].width), resizeQuality: "high" });
  await document.fonts.load('italic 80px "Instrument Serif"');
  const o = new OffscreenCanvas(W, H).getContext("2d", { willReadFrequently: true });      // "60" as a field of bowls
  o.font = font(800); o.textAlign = "center"; o.fillText("60", CX, CY + 800 * CAP / 2 + 10); let d = o.getImageData(0, 0, W, H).data;
  for (let j = 0, y = 200; y < 900; y += 33, j++) for (let x = 300 + (j % 2) * 18.5 | 0; x < 1620; x += 37) if (d[(y * W + x) * 4 + 3] > 120) GLYPH.push([x, y]);
  const cut = new OffscreenCanvas(226, 213).getContext("2d", { willReadFrequently: true }); cut.imageSmoothingQuality = "high"; cut.drawImage(I["bakmi-spesial"], 0, 0, 226, 213); d = cut.getImageData(0, 0, 226, 213).data; const v = [];
  for (let y = 0; y < 213; y++) for (let x = 0; x < 226; x++) { const q = (y * 226 + x) * 4; if (d[q + 3] > 128) { const n = v.length; v.push((x - 112.5) / 226 * WIDE, (106 - y) / 226 * WIDE, d[q] / 255, d[q + 1] / 255, d[q + 2] / 255, hs(n, 1), hs(n, 2), hs(n, 3), hs(n, 4)); } }
  partN = v.length / 9; partVAO = gl.createVertexArray(); gl.bindVertexArray(partVAO); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(v), gl.STATIC_DRAW);
  [[0, 2, 0], [1, 3, 8], [2, 4, 20]].forEach(([l, n, f]) => { gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, n, gl.FLOAT, false, 36, f); }); gl.bindVertexArray(null);
  for (const k of [CREAM, PINK, YOLK]) {        // one turn of the word tunnel
    const q = new OffscreenCanvas(1800, 1800).getContext("2d"), s = "HANGAT SETIAP HARI • ".repeat(2); q.translate(900, 900); q.font = font(190); q.fillStyle = k; q.textAlign = "center";
    const tot = q.measureText(s).width; let a = 0; for (const ch of s) { const w = q.measureText(ch).width / tot * TAU; q.save(); q.rotate(a + w / 2); q.scale(TAU * 720 / tot, 1); q.fillText(ch, 0, -720); q.restore(); a += w; } ringTex.push(await createImageBitmap(q.canvas));
  }
  return { gpu: (e => e ? gl.getParameter(e.UNMASKED_RENDERER_WEBGL) : "?")(gl.getExtension("WEBGL_debug_renderer_info")), particles: partN, bowls: GLYPH.length };
})();

// ---------- 1. one drop (0-4)
function drop(x, y, r, tail) {
  c.save(); c.translate(x, y); const g = c.createLinearGradient(-r, -r, r, r); g.addColorStop(0, "#FFD27A"); g.addColorStop(.5, "#F39A24"); g.addColorStop(1, "#C5530F");
  c.fillStyle = g; c.beginPath(); c.moveTo(0, -r - tail); c.bezierCurveTo(r * .22, -r * .9 - tail * .35, r, -r * .55, r, r * .1); c.arc(0, r * .1, r, 0, Math.PI); c.bezierCurveTo(-r, -r * .55, -r * .22, -r * .9 - tail * .35, 0, -r - tail); c.fill();
  c.fillStyle = "rgba(255,250,235,.9)"; c.beginPath(); c.ellipse(-r * .42, -r * .02, r * .13, r * .3, .5, 0, TAU); c.fill(); c.restore();
}
const DROPS = [[0, 0, 2, 1], [-620, 260, 2.5, .5], [540, -330, 2.75, .5], [330, 420, 3, .5], [-480, -380, 3.25, .5], [760, 180, 3.5, .5], [-300, 450, 3.62, .5], [250, -470, 3.72, .5]];
function ripple(t, cy, el) {
  const se = Math.sin(el), ce = Math.cos(el), on = DROPS.filter(d => t > d[2]); c.lineWidth = 2.6; c.lineJoin = "round";
  for (let i = 74; i >= 1; i--) {
    const r = i * 17.2; let hi = 0; c.beginPath();
    for (let k = 0; k <= 110; k++) {
      const a = k / 110 * TAU, x = Math.cos(a) * r, z = Math.sin(a) * r; let h = 0;
      for (const d of on) { const T = t - d[2], q = Math.hypot(x - d[0], z - d[1]), f = q - 640 * T; h += d[3] * 85 * Math.sin(f * .043) * Math.exp(-(((f + 90) / 190) ** 2) - T * .5); if (d[3] === 1 && T < .7) h += 330 * Math.exp(-((q / 34) ** 2)) * Math.sin(Math.PI * T / .7); }
      if (Math.abs(h) > hi) hi = Math.abs(h); const s = 1500 / Math.max(300, 1500 - z * ce - 2.4 * h * se); const X = CX + x * s, Y = cy + (z * se - h * ce) * s; k ? c.lineTo(X, Y) : c.moveTo(X, Y);
    }
    c.strokeStyle = blend("#7A4A22", "#FFC868", cl(hi / 46 + .1)); c.globalAlpha = 1 - .55 * (i / 74); c.stroke();
  }
  c.globalAlpha = 1;
}
function s1(t) {
  bg(INK); const f = P(t, .85, 2), d = f * f;
  if (t < 2) {
    c.lineWidth = 3; c.lineCap = "round";
    for (let i = 0; i < 90; i++) { const L = 20 + 900 * f * hs(i, 2), v = .5 + hs(i, 3), y = ((hs(i, 1) * 2600 - d * 3000 * v) % 2600 + 2600) % 2600 - 700; c.strokeStyle = i % 5 ? "#33457F" : GOLD; c.globalAlpha = f * (.25 + .6 * hs(i, 4)); c.beginPath(); c.moveTo(hs(i) * W, y); c.lineTo(hs(i) * W, y + L); c.stroke(); }
    c.globalAlpha = 1; const up = -d * 2600;
    const go = (i, st) => { const e = eo((t + .25 - st - i * .05) / .7, 4); return { y: (1 - e) * 260 + up * (1 + i * .05), a: cl(e * 1.6) }; };
    letters("SATU", CX - 160, CY, 300, CREAM, "right", i => go(3 - i, 0)); letters("TETES", CX + 160, CY, 300, CREAM, "left", i => go(i, 0));
    ripple(t, mix(2300, 660, ss(1.45, 2, t)), .2);
    const s = 1 - f; if (f <= 0) { c.strokeStyle = "#E58A22"; c.lineWidth = 10 * (1 - P(t, .55, .85)) + 1; c.beginPath(); c.moveTo(CX, -10); c.lineTo(CX, CY - 120); c.stroke(); }
    const wob = Math.sin(t * 22) * 6 * Math.exp(-Math.abs(t - .85) * 5); drop(CX, CY + 60 * d + (f > 0 ? 0 : -20 * (1 - ss(0, .85, t))), 92 + wob, 60 + 150 * P(t, 0, .85) * (f > 0 ? Math.exp(-f * 6) : 1) + 90 * f);
  } else {
    ripple(t, mix(660, CY, ss(2, 3.8, t)), mix(.2, Math.PI / 2, eio(P(t, 2.1, 3.9))));
    for (let i = 0; i < 26; i++) { const T = t - 2, a = hs(i, 6) * TAU, v = 160 + 420 * hs(i, 7), y = 660 + Math.sin(a) * v * T * .3 - (780 + 500 * hs(i, 8)) * T + 1500 * T * T; if (y < 660 + Math.sin(a) * v * T * .3) disc(CX + Math.cos(a) * v * T, y, 5 + 13 * hs(i, 9), i % 3 ? "#F39A24" : "#FFD27A"); }
    if (t > 2.45 && !echo) { const a = ss(2.65, 2.95, t) * (1 - ss(3.75, 3.95, t)); c.save(); c.translate(CX, CY); c.scale(1, .42); const g = c.createRadialGradient(0, 0, 200, 0, 0, 900); g.addColorStop(0, `rgba(14,23,56,${.93 * a})`); g.addColorStop(.6, `rgba(14,23,56,${.8 * a})`); g.addColorStop(1, "rgba(14,23,56,0)"); c.fillStyle = g; c.fillRect(-1000, -1000, 2000, 2000); c.restore();
      masked("DARI SINI", CX, CY - 105, 210, CREAM, "center", t, 2.75, .02, 3.74); masked("CERITANYA MULAI", CX, CY + 105, 210, YOLK, "center", t, 2.92, .02, 3.77); }
  }
}

// ---------- 2. twelve hours (4-8)
const rows = (t, th, off) => { for (let i = 0; i < 40; i++) { const y = (i + .5) * 27, x = off(i); c.fillStyle = "#C88B38"; c.fillRect(x - 40, y - th / 2 - 1, W + 80, th + 2); c.fillStyle = NOOD[i % 3]; c.fillRect(x - 40, y - th / 2 + 2, W + 80, th - 5); } };
const NOOD = ["#F6DDAE", "#FBEBC8", "#F0C878"];
function s2(t) {
  bg(BLUE); const n = HOURS.filter(h => h <= t).length, last = n ? HOURS[n - 1] : 4, hit = Math.exp(-(t - last) * 9), ang = (n ? n - 1 + back((t - last) / .16, 2.4) : 0) * TAU / 12;
  const inn = ex((t - 4) / .7), out = P(t, 7, 7.45), S = mix(.55, 1, inn) * (1 + .035 * hit * (n > 0)) * (1 + 1.9 * ex(out)), tilt = (1 - inn) * -1.6 + ex(out) * .5;
  c.lineWidth = 3; c.strokeStyle = CREAM; for (let i = 0; i < 16; i++) { const r = 470 + i * 62 + (t - 4) * 46; c.globalAlpha = .1 + .22 * (i === ((t - last) * 40 | 0) ? 1 : 0); circ(CX, CY, r); c.stroke(); } c.globalAlpha = 1;
  const put = () => { c.setTransform(S * Math.cos(tilt), S * Math.sin(tilt), -S * Math.sin(tilt), S * Math.cos(tilt), CX, CY); };
  put(); disc(0, 0, 446, DEEP); flush();
  put(); if (ang > .001 && t < 7) { c.fillStyle = "#fff"; c.beginPath(); c.moveTo(0, 0); c.arc(0, 0, 430, -Math.PI / 2, -Math.PI / 2 + Math.min(ang, TAU)); c.fill(); }
  if (t >= 7) { c.setTransform(1, 0, 0, 1, 0, 0); c.fillStyle = "#fff"; circ(CX, CY, mix(430, 1250, ex(P(t, 7, 7.5)))); c.fill(); }
  flush({ t: t * 1.4, spin: (t - 4) * 1.1 + 5 * ei(P(t, 6, 8), 2) });
  put(); c.globalAlpha = 1 - P(t, 7.02, 7.22);
  if (c.globalAlpha > 0) {
    c.strokeStyle = CREAM; c.lineWidth = 10; circ(0, 0, 440); c.stroke();
    for (let i = 0; i < 60; i++) { c.save(); c.rotate(i / 60 * TAU); c.fillStyle = CREAM; const m = i % 5 ? 0 : 1; c.fillRect(-(m ? 5 : 2), -428, m ? 10 : 4, m ? 40 : 20); c.restore(); }
    for (let i = 1; i <= 12; i++) { const a = i / 12 * TAU, on = i <= n, p = i === n ? hit : 0; c.save(); c.translate(Math.sin(a) * 338, -Math.cos(a) * 338); c.rotate(-tilt); c.scale(1 + .7 * p, 1 + .7 * p); type(String(i), 0, 0, 84, on ? CREAM : "#8EA6EA", "center"); c.restore(); }
    c.save(); c.rotate(ang); c.fillStyle = CREAM; c.beginPath(); c.moveTo(-13, 0); c.lineTo(-5, -415); c.lineTo(5, -415); c.lineTo(13, 0); c.fill(); c.restore();
    disc(0, 0, 176, CREAM); c.save(); c.rotate(-tilt); c.scale(1 + .22 * hit * (n > 0), 1 + .22 * hit * (n > 0)); type(String(n), 0, 0, 260, BLUE, "center"); c.restore();
  }
  c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1;
  if (t > 7) {
    const e = ex(P(t, 7, 7.32)), s = mix(2.6, 1, e) * (1 + .03 * (t - 7)); c.save(); c.translate(CX, CY + 70); c.scale(s, s); c.globalAlpha = cl(e * 2.5); type("12 JAM", 0, 0, 640, CREAM, "center"); c.restore();
    masked("KUAH TETAP HANGAT", CX, 215, 150, CREAM, "center", t, 7.1, .008);
  }
  if (t > 7.66) rows(t, 28, i => (i % 2 ? 1 : -1) * (W + 90) * (1 - eo((t - 7.66 - .13 * hs(i, 5)) / .2, 2)));
}

// ---------- 3. noodles (8-12)
function strands(t, m, th, sc, pick) {
  const M = 84;
  for (let i = 0; i < 40; i++) {
    if (!pick(i)) continue; const y0 = (i + .5) * 27; let k = eio((m * 1.45 - .45 * (i / 40))); const q = (i * 7) % 40; let A = 0;
    for (let j = q; j < 40; j += 40) { const T = t - 8.3 - j / 12; if (T > 0) A += 34 * Math.exp(-T * 2.3); } A += 22 * ss(8.2, 9, t);
    const R = 14 + i * 10.6, w = 1 + (i % 4), sp = (i % 2 ? .9 : 1.25) * (t - 10), pts = new Path2D();
    for (let j = 0; j <= M; j++) {
      const u = j / M, x = -60 + u * 2040, y = y0 + A * Math.sin(Math.PI * u * w) * Math.sin(t * (5 + (i % 5) * .7) + i) + 16 * ss(8.1, 8.8, t) * Math.sin(u * 7 + t * 2.6 + i * .22);
      if (k <= 0) { j ? pts.lineTo(x, y) : pts.moveTo(x, y); continue; }
      const a = u * TAU * mix(.35, 1, k) + sp * k + i * .7 * k - 1.2 * (1 - k), rr = (R + 7 * Math.sin(3 * a + i * 1.7) * (R > 40 ? 1 : .3)) * sc; const X = mix(x, CX + Math.cos(a) * rr, k), Y = mix(y, CY + Math.sin(a) * rr, k); j ? pts.lineTo(X, Y) : pts.moveTo(X, Y);
    }
    const w0 = mix(th, 12.5 * sc, k); c.lineJoin = "round"; c.strokeStyle = "#C88B38"; c.lineWidth = w0 + 2; c.stroke(pts); c.strokeStyle = NOOD[i % 3]; c.lineWidth = Math.max(1, w0 - 4 * mix(1, sc, k)); c.stroke(pts);
  }
}
function s3(t) {
  bg(PINK); const cir = P(t, 11.45, 11.95); if (cir > 0) disc(CX, CY, 1250 * ei(cir, 2.2), CREAM);
  const th = mix(28, 13, eo((t - 8) / .45)), m = P(t, 10, 11.35), sc = mix(1, .4, eio(P(t, 11.35, 12)));
  const e = back(P(t, 8.35, 8.8), 1.4), o = ei(P(t, 10, 10.5), 2);
  strands(t, m, th, sc, i => i % 2 === 0);
  if (e > 0 && o < 1) { c.save(); c.translate(CX, CY + 10); c.rotate(o * .8); c.scale(e * (1 - o), e * (1 - o)); for (let k = 0; k < 3; k++) { type("MIE", 0, 0, 1130, k === 0 ? "#D9778F" : BLUE, "center"); if (!k) c.translate(-16, -16); else break; } c.restore(); }
  strands(t, m, th, sc, i => i % 2 === 1);
}

// ---------- 4. the atom (12-16)
const OUT = "#15204A";
const FOOD = {
  egg() { c.fillStyle = "#fff"; c.beginPath(); c.ellipse(0, 0, 100, 122, 0, 0, TAU); c.fill(); c.stroke(); c.save(); c.beginPath(); c.ellipse(0, 0, 96, 118, 0, 0, TAU); c.clip(); c.fillStyle = "#EADCC4"; c.fillRect(-120, -130, 240, 260); c.fillStyle = "#fff"; c.beginPath(); c.ellipse(-14, -16, 98, 118, 0, 0, TAU); c.fill(); c.restore(); disc(0, 14, 60, "#F58A12"); disc(-3, 10, 52, YOLK); c.fillStyle = "#FFE9A8"; c.beginPath(); c.ellipse(-22, -10, 17, 10, -.6, 0, TAU); c.fill(); },
  meat() { disc(0, 0, 112, "#8B3F1C"); c.stroke(); disc(0, 0, 98, "#D9895A"); c.save(); c.lineCap = "round"; c.strokeStyle = "#FBE0BE"; c.lineWidth = 17; c.beginPath(); for (let i = 0; i <= 90; i++) { const a = i / 90 * 13.5 + .6, r = 12 + i * .87; i ? c.lineTo(Math.cos(a) * r, Math.sin(a) * r * .97) : c.moveTo(Math.cos(a) * r, Math.sin(a) * r); } c.stroke(); c.strokeStyle = "#A9552B"; c.lineWidth = 5; for (const r of [40, 66]) { c.beginPath(); c.arc(0, 0, r, 2.2, 3.3); c.stroke(); } c.restore(); },
  nori() { c.rotate(.16); c.fillStyle = "#1E3A2C"; c.beginPath(); c.roundRect(-88, -116, 176, 232, 12); c.fill(); c.stroke(); c.save(); c.beginPath(); c.roundRect(-84, -112, 168, 224, 10); c.clip(); for (let i = 0; i < 70; i++) { c.fillStyle = i % 3 ? "#2F5A42" : "#12271D"; c.fillRect(-88 + hs(i, 1) * 170, -116 + hs(i, 2) * 228, 8 + 26 * hs(i, 3), 4); } c.restore(); },
  negi() { for (const [x, y, q, r, h] of [[8, -62, .5, 50, 40], [-56, 22, -.35, 48, 62], [56, 42, .3, 54, 34]]) { c.save(); c.translate(x, y); c.rotate(q); c.fillStyle = "#2F9A45"; c.beginPath(); c.ellipse(0, h / 2, r, r * .55, 0, 0, Math.PI); c.lineTo(-r, -h / 2); c.ellipse(0, -h / 2, r, r * .55, 0, Math.PI, TAU); c.closePath(); c.fill(); c.stroke(); c.fillStyle = "#1F7A35"; for (const u of [-.55, -.1, .4]) c.fillRect(u * r, -h / 2 + r * .3, 5, h * .8); c.fillStyle = "#BDE88A"; c.beginPath(); c.ellipse(0, -h / 2, r - 3, r * .55 - 3, 0, 0, TAU); c.fill(); c.fillStyle = "#17502A"; c.beginPath(); c.ellipse(0, -h / 2 + 2, r * .62, r * .3, 0, 0, TAU); c.fill(); c.restore(); } },
  fungus() { for (const [x, y, r, s] of [[-36, 30, .4, 1], [40, 22, -.5, .95], [0, -46, 1.7, .9]]) { c.save(); c.translate(x, y); c.rotate(r); c.scale(s, s); c.fillStyle = "#3A2A33"; c.beginPath(); for (let i = 0; i <= 40; i++) { const a = i / 40 * TAU, q = 62 + 13 * Math.sin(a * 5) + 7 * Math.sin(a * 3 + 1); i ? c.lineTo(Math.cos(a) * q * 1.1, Math.sin(a) * q * .8) : c.moveTo(Math.cos(a) * q * 1.1, Math.sin(a) * q * .8); } c.closePath(); c.fill(); c.stroke(); c.strokeStyle = "#7B5C68"; c.lineWidth = 5; c.beginPath(); c.arc(-6, 6, 30, 3.4, 5.6); c.stroke(); c.strokeStyle = OUT; c.lineWidth = 7; c.restore(); } }
};
const food = (n, x, y, s, r) => { c.save(); c.translate(x, y); c.rotate(r); c.scale(s, s); c.strokeStyle = OUT; c.lineWidth = 7; c.lineJoin = "round"; FOOD[n](); c.restore(); };
const PARTS = [["egg", ["TELUR"], BLUE], ["meat", ["AYAM", "GULUNG"], YELLOW], ["nori", ["NORI"], PINK], ["negi", ["DAUN", "BAWANG"], RED], ["fungus", ["JAMUR", "KUPING"], YELLOW]];
function s4(t) {
  bg(CREAM); const inn = back(P(t, 12, 12.55), 1.3), col = ei(P(t, 15.5, 15.98), 2.4), foc = ss(12.9, 13.05, t) * (1 - ss(15.42, 15.55, t)), S = inn * (1 - col), dim = 1 - .82 * foc;
  c.globalAlpha = dim; const O = [-.42, .42, 1.571];
  for (const o of O) { c.save(); c.translate(CX, CY); c.rotate(o); c.strokeStyle = NAVY; c.lineWidth = 4; c.beginPath(); c.ellipse(0, 0, 690 * S * (o > 1 ? .7 : 1), 190 * S, 0, 0, TAU); c.stroke(); c.restore(); }
  const it = PARTS.map((p, i) => { const o = O[i % 3], a = i * 2.35 + t * 2.3 + 7 * col * col, x = Math.cos(a) * 690 * S * (o > 1 ? .7 : 1), y = Math.sin(a) * 190 * S; return { n: p[0], x: CX + x * Math.cos(o) - y * Math.sin(o), y: CY + x * Math.sin(o) + y * Math.cos(o), z: Math.sin(a), r: t * (i % 2 ? .8 : -.7) + i }; });
  const show = f => { for (const q of it.filter(f)) food(q.n, q.x, q.y, (1.05 + .3 * q.z) * (1 - .8 * col), q.r); };
  c.globalAlpha = dim; show(q => q.z < 0); c.globalAlpha = dim; if (col < 1) strands(t, 1, 13, .4 * (1 - col), () => true); show(q => q.z >= 0); c.globalAlpha = 1;
  const k = Math.floor((t - 13) / .5);
  if (k >= 0 && k < 5) {
    const T = t - 13 - k * .5, e = ex(T / .3), o = ei((T - .4) / .1, 2), [n, w, col2] = PARTS[k], L = k % 2 ? -1 : 1, x = CX - L * 470, z = Math.min(w.length > 1 ? 330 : 430, ...w.map(s => 850 / width(s, 1)));
    disc(x + L * 60 * (1 - e), CY, 390 * back(T / .24, 1.6) * (1 - o), col2); food(n, x, CY, (2.55 * back(T / .26, 2.1) + .15 * T) * (1 - o), (1 - e) * -1.6 * L + T * .22 * L);
    w.forEach((s, j) => masked(s, CX + L * 440, CY + (j - (w.length - 1) / 2) * z * .92, z, NAVY, "center", t, 13 + k * .5 - .03 + j * .02, .008, 13 + k * .5 + .39, .26));
  }
}

// ---------- 5. eight bowls on one long whip-pan (16-20), 6. sixty (20-22)
const MENU = [["bakmi-spesial", ["KUAH", "SPESIAL"], CREAM, NAVY, 0, 0], ["mie-pedas-kuah", ["MIE", "PEDAS"], RED, CREAM, 1, 0], ["bakmi-putih", ["KALDU", "PUTIH"], YELLOW, NAVY, 1, 1], ["mie-kuah-rempah", ["MIE", "REMPAH"], BLUE, CREAM, 2, 1],
  ["pangsit-pedas", ["PANGSIT", "PEDAS"], PINK, NAVY, 2, 0], ["bakmi-wijen", ["KUAH", "WIJEN"], NAVY, CREAM, 3, 0], ["nasi-telur-kecap", ["NASI", "TELUR"], YELLOW, NAVY, 3, 1], ["produk", ["BAKMI", "UDANG"], BLUE, CREAM, 4, 1]];
const HD = 1.08;                               // the drawings leave room around the bowl for the nori
const side = k => k % 2 ? 1 : -1;
function cell(k, t) {
  const [im, w, b, f] = MENU[k], T = t - 16 - k * .5, e = back(P(T, -.1, .3), 1.5), x = CX - side(k) * 440, y = CY;
  c.fillStyle = b; c.fillRect(-1, -1, W + 2, H + 2); c.save(); c.beginPath(); c.rect(0, 0, W, H); c.clip(); c.translate(x, y); c.rotate(T * .5); c.fillStyle = blend(b, b === PINK ? RED : b === CREAM || b === YELLOW ? "#E08A2A" : "#000000", b === CREAM || b === PINK ? .16 : .2);
  for (let i = 0; i < 18; i++) { c.beginPath(); c.moveTo(0, 0); c.arc(0, 0, 1900, i / 18 * TAU, (i + .5) / 18 * TAU); c.fill(); } c.restore();
  disc(x + 14, y + 26, 392 * cl(e, 0, 1.1), "rgba(8,14,30,.28)"); pic(I[im], x, y, 830 * HD * (.35 + .65 * e), (1 - ex(P(T, -.1, .4))) * 2.2 * side(k) + T * .12);
  w.forEach((s, j) => { const z = Math.min(330, 800 / width(s, 1)); letters(s, CX + side(k) * 470, CY + (j - .5) * 270, z, f, "center", i => { const q = ex((T + .04 - i * .014 - j * .04) / .3); return { x: side(k) * 420 * (1 - q), a: cl(q * 3) }; }); });
}
function s5(t) {
  const k = cl(Math.floor((t - 16) / .5 + .3), 0, 7), at = q => [MENU[q][4], MENU[q][5]], tr = eio(P(t, 16 + k * .5 - .13, 16 + k * .5 + .15)); const a = at(Math.max(0, k - 1)), b = at(k), x = mix(a[0], b[0], k ? tr : 1), y = mix(a[1], b[1], k ? tr : 1);
  for (const q of k && tr < 1 ? [k - 1, k] : [k]) { c.save(); c.translate((at(q)[0] - x) * W, (at(q)[1] - y) * H); cell(q, t); c.restore(); }
  if (t < 16.12) disc(CX, CY, 0, RED);
}
function s6(t) {
  const back7 = [CX - 440, CY], p0 = GLYPH.reduce((a, g) => Math.hypot(g[0] - 640, g[1] - 540) < Math.hypot(a[0] - 640, a[1] - 540) ? g : a), S0 = 830 / 40, e = eio(P(t, 19.98, 20.75)), S = Math.exp(Math.log(S0) * (1 - e)), w = (S - 1) / (S0 - 1);
  const zi = ei(P(t, 21.45, 22.02), 3), Z = Math.exp(Math.log(9) * zi), hole = [1161, CY + 10];                                    // then dive through the hole of the 0
  bg(BLUE); const ox = mix(p0[0], back7[0], w), oy = mix(p0[1], back7[1], w);
  c.save(); c.translate(mix(hole[0], CX, zi), mix(hole[1], CY, zi)); c.scale(Z, Z); c.translate(-hole[0], -hole[1]);
  c.fillStyle = blend(BLUE, "#000000", .2); c.globalAlpha = 1; c.save(); c.translate(ox, oy); c.rotate(.25 + (t - 20) * .5); const q = 1 - ss(20, 20.5, t); if (q > 0) { c.globalAlpha = q; for (let i = 0; i < 18; i++) { c.beginPath(); c.moveTo(0, 0); c.arc(0, 0, 2400, i / 18 * TAU, (i + .5) / 18 * TAU); c.fill(); } } c.restore(); c.globalAlpha = 1;
  GLYPH.forEach((g, i) => {
    const x = ox + (g[0] - p0[0]) * S, y = oy + (g[1] - p0[1]) * S, d = 40 * S; if (x < -d || y < -d || x > W + d || y > H + d) return; const me = g === p0, r = Math.hypot(g[0] - p0[0], g[1] - p0[1]), pl = Math.exp(-((((t - 20.75) * 1500 - r) / 110) ** 2));
    const n = me ? "produk" : BOWLS[(i * 5) % 12]; pic(S * Z > 2.6 ? I[n] : small[n], x, y, d * .98 * HD * (1 + .55 * pl), (me ? .06 : hs(i) * .8 - .4) + (t - 20) * .12);
  });
  if (q > 0) { c.save(); c.translate(ox, oy); c.scale(S / S0, S / S0); c.globalAlpha = 1 - P(t, 20, 20.3); ["BAKMI", "UDANG"].forEach((s, j) => type(s, 910, (j - .5) * 270, Math.min(330, 800 / width(s, 1)), CREAM, "center")); c.restore(); }
  masked("LEBIH DARI", CX, 118, 150, CREAM, "center", t, 20.55, .02); masked("PILIHAN MENU", CX, 968, 150, YOLK, "center", t, 20.65, .02); c.restore();
  const r = ei(P(t, 21.72, 22.0), 2) * 1200; if (r > 0) portal(r, CX, CY, () => s7(t));
}

// ---------- 7. the word tunnel (22-25)
function s7(t) {
  bg("#111C45"); const T = t - 22, z0 = 300, n = 13, run = T * 640 + T * T * 60, first = Math.floor(run / z0);
  for (let j = n; j >= 0; j--) {
    const id = first + j, z = id * z0 - run + 150; if (z < 60) continue; const s = 900 / z, R = 520 * s; if (R > 2600) continue;
    c.save(); c.translate(CX + Math.sin(t * 1.3 + z * .0011) * 60 * (1 - .2 * s), CY + Math.cos(t * 1.1 + z * .0013) * 40 * (1 - .2 * s)); c.rotate((id % 2 ? 1 : -1) * (T * .75) + id); c.globalAlpha = cl((n * z0 - z) / 1500) * (1 - .8 * ss(620, 1150, R)); const w = 1800 / 720 * R; c.drawImage(ringTex[id % 3], -w / 2, -w / 2, w, w); c.restore();
  }
  const e = back(P(t, 22.35, 22.75), 2), beat = Math.exp(-((t * 2) % 1) * 5), r = 270 * e * (1 + .06 * beat) * (1 + .25 * P(t, 22.7, 24.6));
  if (r > 1) { disc(CX, CY, r + 16, CREAM); c.save(); circ(CX, CY, r); c.clip(); c.fillStyle = PINK; c.fill(); const im = I.maskot, w = r * 1.62; c.drawImage(im, CX - w / 2 + Math.sin(t * TAU) * 5, CY - r * .9 + Math.abs(Math.sin(t * TAU)) * 10, w, w * im.height / im.width); c.restore(); }
  if (t > 24.55) portal(1200 * ei(P(t, 24.55, 25), 2.6), CX, CY, () => s8(t));
}

// ---------- 8. eighteen shops (25-29)
const CITY = ["BANDUNG", "BANYUWANGI", "BOGOR", "BOJONEGORO", "CIREBON", "KUDUS", "PROBOLINGGO", "PURWOKERTO", "SEMARANG", "SERANG", "SURABAYA", "YOGYAKARTA"];
const SHOPS = []; for (let y = 0; y < 3; y++) for (let x = 0; x < 6; x++) SHOPS.push([x - 2.5, y - 1]);
const ORDER = SHOPS.map((s, i) => [Math.hypot(s[0] - .5, s[1] - .5) + hs(i) * .3, i]).sort((a, b) => a[0] - b[0]).reduce((a, q, k) => (a[q[1]] = k, a), []);
function s8(t) {
  bg(YELLOW); const T = t - 25, zo = eio(P(t, 25, 28)), sc = mix(2.5, 1.14, zo) * (1 + .012 * (t - 27)), yaw = .62 + .2 * zo + .02 * T, cx = mix(CX + 80, 1310, zo), cy = mix(CY + 40, 560, zo), sp = .56, cp = .83;
  const pr = (x, y, z) => { const a = x * Math.cos(yaw) - y * Math.sin(yaw), b = x * Math.sin(yaw) + y * Math.cos(yaw); return [cx + sc * a, cy + sc * (b * sp - z * cp)]; };
  const face = (o, u, v, w, h, fn) => { const A = pr(...o), B = pr(o[0] + u[0], o[1] + u[1], o[2] + u[2]), D = pr(o[0] + v[0], o[1] + v[1], o[2] + v[2]); c.save(); c.transform((B[0] - A[0]) / w, (B[1] - A[1]) / w, (D[0] - A[0]) / h, (D[1] - A[1]) / h, A[0], A[1]); fn(); c.restore(); };
  const box = (k, x, y, w, h) => { c.fillStyle = k; c.fillRect(x, y, w, h); };
  face([-900, -700, 0], [1800, 0, 0], [0, 1400, 0], 1800, 1400, () => { for (let i = 0; i <= 6; i++) box("#FFEBA6", 900 + (i - 3) * 185 - 20, 60, 40, 1280); for (let i = 0; i <= 3; i++) box("#FFEBA6", 200, 700 + (i - 1.5) * 185 - 20, 1400, 40); for (let i = 0; i < 46; i++) box("#E8BC3A", 210 + i * 30, 698 + 92.5, 16, 4); });
  const ord = SHOPS.map((s, i) => i).sort((a, b) => (SHOPS[a][0] * Math.sin(yaw) + SHOPS[a][1] * Math.cos(yaw)) - (SHOPS[b][0] * Math.sin(yaw) + SHOPS[b][1] * Math.cos(yaw)));
  let n = 0;
  for (const i of ord) {
    const q = T - ORDER[i] * .125 + .06; if (q > .06) n++; if (q <= 0) continue; const X = SHOPS[i][0] * 185, Y = SHOPS[i][1] * 185, fall = (1 - eo(q / .16, 2)) * 340, sq = q > .1 ? 1 - .32 * Math.exp(-(q - .1) * 9) * Math.cos((q - .1) * 26) : 1, a = 62, hh = 78 * sq, z0 = fall;
    const p = P(q, .1, .5); if (p > 0 && p < 1) { c.strokeStyle = CREAM; c.lineWidth = 9 * (1 - p) * sc; const o = pr(X, Y, 0); c.beginPath(); c.ellipse(o[0], o[1], sc * (70 + 90 * p), sc * (70 + 90 * p) * sp, 0, 0, TAU); c.stroke(); }
    face([X - a, Y - a, 0], [2 * a + 46, 0, 0], [0, 2 * a + 20, 0], 1, 1, () => box(`rgba(27,42,92,${.2 * cl(q / .12)})`, 0, 0, 1, 1));
    face([X + a, Y + a, z0 + hh], [0, -2 * a, 0], [0, 0, -hh], 124, 78, () => { box("#E8D3B0", 0, 0, 124, 78); for (let k = 0; k < 2; k++) { box("#6B4326", 14 + k * 52, 24, 44, 34); box("#FFE7A6", 17 + k * 52, 27, 38, 28); box("#6B4326", 35 + k * 52, 24, 3, 34); box("#6B4326", 14 + k * 52, 39, 44, 3); } box("#B9925E", 0, 70, 124, 8); });
    face([X - a, Y + a, z0 + hh], [2 * a, 0, 0], [0, 0, -hh], 124, 78, () => { box("#FFFDF7", 0, 0, 124, 78); box(NAVY, 36, 26, 52, 52); box("#FFE7A6", 40, 40, 20, 38); box("#FFE7A6", 64, 40, 20, 38); for (let k = 0; k < 5; k++) box(BLUE, 30 + k * 13, 20, 12, 22 + 2 * Math.sin(t * 6 + k + i)); box("#6B4326", 26, 17, 72, 4); disc(14, 38, 8, RED); disc(110, 38, 8, RED); box("#B9925E", 0, 74, 36, 4); box("#B9925E", 88, 74, 36, 4); });
    const b = 74, zr = z0 + hh; face([X + b, Y + b, zr + 13], [0, -2 * b, 0], [0, 0, -13], 1, 1, () => box("#8F6A2C", 0, 0, 1, 1)); face([X - b, Y + b, zr + 13], [2 * b, 0, 0], [0, 0, -13], 1, 1, () => box("#C79A47", 0, 0, 1, 1));
    face([X - b, Y - b, zr + 13], [2 * b, 0, 0], [0, 2 * b, 0], 148, 148, () => { box("#DDB565", 0, 0, 148, 148); for (let k = 1; k < 9; k++) box("#CDA251", k * 16.4, 0, 3, 148); });
    face([X + 46, Y + 40, zr + 75], [0, -10, 0], [0, 0, -62], 1, 1, () => box(DEEP, 0, 0, 1, 1)); face([X - 46, Y + 40, zr + 75], [92, 0, 0], [0, 0, -62], 92, 62, () => { box(BLUE, 0, 0, 92, 62); c.drawImage(I["tanda-krem"], 20, 4, 51, 54); });
  }
  const a = ex(P(t, 25.15, 25.6)); c.save(); c.globalAlpha = cl(a * 1.5); c.translate(-(1 - a) * 300, 0);
  const g = c.createLinearGradient(0, 0, 900, 0); g.addColorStop(0, "rgba(255,217,90,1)"); g.addColorStop(.55, "rgba(255,217,90,.93)"); g.addColorStop(1, "rgba(255,217,90,0)"); c.fillStyle = g; c.fillRect(0, 0, 900, H);
  const lt = 25 + (n - 1) * .125, hit = Math.exp(-Math.max(0, t - lt) * 11); c.save(); c.translate(120, 400); c.scale(1 + .06 * hit, 1 + .06 * hit); type(String(n), -8, 0, 620, BLUE); c.restore(); type("OUTLET", 120, 730, 196, NAVY); c.restore();
  const m = ex(P(t, 25.4, 25.9)); c.fillStyle = NAVY; c.fillRect(0, H - 104 * m, W, 110); c.save(); c.globalAlpha = 1; let x = 60 - T * 330; for (let r = 0; r < 2; r++) for (const s of CITY) { const w = width(s, 62); if (x < W + 50 && x + w > -50) type(s, x, H - 104 * m + 54, 62, CREAM); disc(x + w + 38, H - 104 * m + 54, 7, PINK); x += w + 76; } c.restore();
}

// ---------- 9. everything at once (29-31): worlds inside worlds, faster and faster
const ECHO = [[s5, 17.6, .33], [s1, 2.1], [s3, 9.0], [s7, 23.2], [s2, 5.3], [s6, 21.0]];
function s9(t) { echo = true; try { s9in(t); } finally { echo = false; } }
function s9in(t) {
  const L = [{ r: 1e4, f: () => s8(t) }]; ECHO.forEach(([f, at, slow = 1], i) => { const T = t - NEST[i]; if (T > 0) L.push({ r: 1200 * ei(T / .62, 2) + 40 * eo(T / .1), f: () => f(at + T * slow) }); });
  if (t > NEST[6]) L.push({ r: 1200 * ei((t - NEST[6]) / .3, 2), f: () => s10(t) });
  let s = 0; L.forEach((l, i) => { if (l.r > 1110) s = i; }); L[s].f();
  for (const l of L.slice(s + 1)) { portal(l.r, CX, CY, l.f); c.strokeStyle = CREAM; c.lineWidth = 12; circ(CX, CY, l.r); c.stroke(); }
}

// ---------- 10. collapse (31-33), silence (33-34)
function s10(t) {
  bg(INK); const T = t - 30.85, u = P(t, 30.85, 33);
  c.lineWidth = 3; for (let i = 0; i < 22; i++) { const k = ((i / 22 + T * (.35 + .75 * u)) % 1), r = 1500 * (1 - k) ** 1.7; c.globalAlpha = .5 * Math.sin(Math.PI * k); c.strokeStyle = i % 4 ? "#3A4F8F" : GOLD; c.save(); c.translate(CX, CY); c.rotate(-.35); c.beginPath(); c.ellipse(0, 0, r, r * mix(.45, .75, u), 0, 0, TAU); c.stroke(); c.restore(); }
  c.globalAlpha = 1; flush(); particles(0, T * 2 / 2.15, CX, CY, 1);
  const p = 1 + .25 * Math.sin(t * 60) * u; disc(CX, CY, mix(2, 62, ei(u, 2.5)) * p, "#F39A24"); disc(CX, CY, mix(1, 46, ei(u, 2.5)) * p, "#FFE3A0");
}
function hush(t) { bg(INK); const f = P(t, 33.35, 34); if (f > 0) drop(CX, mix(-60, CY, f * f), 26, 20 + 50 * f); }

// ---------- 11. the bowl (34-40)
function s11(t) {
  const T = t - 34, mv = eio(P(t, 35.75, 36.45)), bx = mix(CX, 1450, mv), by = mix(CY, 560, mv), s = mix(.94, .83, mv) * (1 + .02 * P(t, 36.4, 40));
  bg(INK); const rd = ei(P(t, 35.62, 36.0), 2.2); if (rd > 0) disc(CX, CY, 1250 * rd, YELLOW); c.lineWidth = 60 * (1 - P(T, 0, .8)); c.strokeStyle = CREAM; if (c.lineWidth > .5 && T < .8) { circ(CX, CY, 1500 * eo(T / .8)); c.stroke(); }
  const nv = back(P(t, 35.8, 36.5), 1.2); if (nv > 0) disc(1600, 640, 640 * nv, BLUE);
  const done = ss(36.05, 36.5, t); flush();
  if (T < 2.6) particles(1, T, bx, by, s, 1 - ss(36.4, 36.6, t));
  const w = WIDE * s, y = by + Math.sin((t - 36.5) * 1.5) * 7 * ss(36.5, 37.5, t);
  if (done > 0) { c.lineCap = "round"; for (let i = 0; i < 3; i++) { const o = ss(36.7, 37.4, t); if (o <= 0) break; c.beginPath(); for (let k = 0; k <= 24; k++) { const v = k / 24, Y = by - 455 * s - v * 150, X = bx - 130 + i * 130 + Math.sin(v * 6 - t * 3.2 + i) * 17 * (.4 + v); k ? c.lineTo(X, Y) : c.moveTo(X, Y); } c.strokeStyle = CREAM; c.globalAlpha = .75 * o; c.lineWidth = 11; c.setLineDash([120 * o, 400]); c.lineDashOffset = -((t - 36.7) * 26 % 40); c.stroke(); c.setLineDash([]); } c.globalAlpha = done; pic(I["bakmi-spesial"], bx, y, w, 0); c.globalAlpha = 1; }
  masked("HANGATNYA", 110, 352, 168, NAVY, "left", t, 36.05, .028); masked("SAMPAI SINI", 110, 508, 168, NAVY, "left", t, 36.25, .028);
  const e = ex(P(t, 37, 37.7)); if (e > 0) { c.globalAlpha = e; c.font = 'italic 68px "Instrument Serif"'; c.fillStyle = BLUE; c.textAlign = "left"; c.textBaseline = "alphabetic"; c.fillText("Semangkuk dulu, baru cerita.", 113, 688 + (1 - e) * 40); c.globalAlpha = 1; }
  const l = back(P(t, 37.95, 38.35), 1.7); if (l > 0) { c.save(); c.translate(166, 890); c.scale(l, l); c.rotate((1 - l) * -.8); pic(I.tanda, 0, 0, 100); c.restore(); const v = ex(P(t, 38.1, 38.7)); c.save(); c.beginPath(); c.rect(240, 820, 560 * v, 140); c.clip(); type("BAKMI CONTOH", 244, 896, 88, NAVY); c.restore(); }
}

// ---------- timeline
function draw(t) {
  if (t < 4) s1(t); else if (t < 8) s2(t); else if (t < 12) s3(t); else if (t < 16) s4(t); else if (t < 20) s5(t); else if (t < 22) s6(t); else if (t < 25) s7(t); else if (t < 29) s8(t); else if (t < 31.16) s9(t); else if (t < 33) s10(t); else if (t < 34) hush(t); else s11(t);
  flush();
}
const HITS = [[2, .25], [7, 1], [12, .4], [16, .5], [16.5, .3], [17, .3], [17.5, .3], [18, .3], [18.5, .3], [19, .3], [19.5, .3], [20, .5], [22, .7], [25, .5], [34, 1.6]];
window.seek = (t, n = 8, fps = 60, shutter = .6) => {
  gl.viewport(0, 0, W, H); gl.bindFramebuffer(gl.FRAMEBUFFER, ACC.b); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
  const f0 = t, near = Math.abs(((t + .25) % .5) - .25);                 // whip-pans and dives get extra blur samples
  if (n >= 8 && ((t > 16.3 && t < 20 && near < .17) || (t > 20 && t < 20.8) || (t > 21.6 && t < 22) || (t >= 7 && t < 7.3) || (t > 35.6 && t < 36.4))) n *= 2;
  for (let i = 0; i < n; i++) {
    depth = 0; draw(Math.min(39.9999, f0 + (i + .5) / n * shutter / fps));
    gl.bindFramebuffer(gl.FRAMEBUFFER, ACC.b); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.useProgram(pAcc.p); gl.uniform1f(pAcc.u.k, 1 / n); full(pAcc, pool[0].x);
  }
  let z = 1, sx = 0, sy = 0; for (const [h, a] of HITS) { const T = t - h; if (T >= 0 && T < 1) { const e = a * Math.exp(-T * 7); z += .03 * e; sx += .007 * e * Math.sin(T * 75); sy += .009 * e * Math.cos(T * 62); } }
  if (t > 31.5 && t < 33) { const e = ((t - 31.5) / 1.5) ** 2; z += .02 * e; sx += .004 * e * Math.sin(t * 90); sy += .005 * e * Math.cos(t * 77); }
  let S = [0, 1, 0]; if (t >= 34 && t < 34.9) { const T = t - 34; S = [T * 1.7, .1 + .1 * T, .07 * (1 - T / .9)]; } else if (t >= 7 && t < 7.6) { const T = t - 7; S = [T * 2, .12, .03 * (1 - T / .6)]; }
  gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.disable(gl.BLEND); gl.useProgram(pPost.p); gl.uniform4f(pPost.u.S, S[0], S[1], S[2], 0); gl.uniform3f(pPost.u.cam, sx, sy, z); gl.uniform1f(pPost.u.seed, (t * 7.13) % 1); full(pPost, ACC.x);
};
const px = new Uint8Array(W * H * 4);
window.grab = async url => { gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, px); const r = await fetch(url, { method: "POST", body: px }); if (!r.ok) throw Error(url); };   // rows are bottom-up
if (location.hash === "#play") ready.then(() => { const a = performance.now(); (function f() { seek(((performance.now() - a) / 1000) % 40, 1); requestAnimationFrame(f); })(); });
