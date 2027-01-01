// Outfits, worked out on the graphics chip: takes a drawing and gives back the same drawing in the outfit's colours (js/kept/outfits.js says which colours, and where).
(function (g) {
  const VS = 'attribute vec2 a; varying vec2 uv; void main(){ uv = a; gl_Position = vec4(a.x*2. - 1., 1. - a.y*2., 0., 1.); }';
  const FS = `precision highp float; varying vec2 uv; uniform sampler2D pic, mask; uniform vec2 H[3], S[3], V[3]; uniform vec4 T[3]; uniform vec2 M[3]; uniform int n;
vec3 hsv(vec3 c){ float v = max(c.r, max(c.g, c.b)), d = v - min(c.r, min(c.g, c.b)), h = 0.; if (d > 1e-5) { if (v == c.r) h = 60.*(c.g - c.b)/d; else if (v == c.g) h = 120. + 60.*(c.b - c.r)/d; else h = 240. + 60.*(c.r - c.g)/d; } if (h < 0.) h += 360.; return vec3(h, v > 0. ? d/v : 0., v); }
vec3 rgb(vec3 c){ vec3 p = abs(fract(vec3(c.x/360.) + vec3(1., 2./3., 1./3.))*6. - 3.); return c.z*mix(vec3(1.), clamp(p - 1., 0., 1.), c.y); }
float in_(vec2 r, float e, float x){ return smoothstep(r.x - e, r.x + e, x)*(1. - smoothstep(r.y - e, r.y + e, x)); }
void main(){ vec4 p = texture2D(pic, uv); vec3 q = hsv(p.rgb), c = p.rgb, k = texture2D(mask, uv).rgb;
  for (int i = 0; i < 3; i++) { if (i >= n) break; float h = q.x < H[i].x - 6. ? q.x + 360. : q.x, m = in_(H[i], 3., h)*in_(S[i], .04, q.y)*in_(V[i], .03, q.z)*(i == 0 ? k.r : i == 1 ? k.g : k.b);
    float s = clamp(M[i].x >= 0. ? M[i].x*(.6 + .4*q.y) : q.y*T[i].y, 0., 1.), v = clamp(q.z*T[i].z + T[i].w*q.z*(1. - q.z)*4., 0., 1.); c = mix(c, rgb(vec3(T[i].x, s, v)), m); }
  gl_FragColor = vec4(c*p.a, p.a); }`;
  let gl = null, cv = null, U = {}, dead = false, pt, mt;
  function begin() {
    if (gl || dead) return gl; cv = document.createElement('canvas'); cv.width = cv.height = 4; gl = cv.getContext('webgl', { premultipliedAlpha: true, antialias: false, depth: false }); if (!gl) { dead = true; return null; }
    const mk = (t, code) => { const s = gl.createShader(t); gl.shaderSource(s, code); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s)); return s; }, pr = gl.createProgram(); gl.attachShader(pr, mk(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, mk(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr); if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(pr)); gl.useProgram(pr);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW); const at = gl.getAttribLocation(pr, 'a'); gl.enableVertexAttribArray(at); gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0);
    for (const n of ['pic', 'mask', 'H', 'S', 'V', 'T', 'M', 'n']) U[n] = gl.getUniformLocation(pr, n); gl.uniform1i(U.pic, 0); gl.uniform1i(U.mask, 1);
    const tex = (unit) => { const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, t); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); return t; }; pt = tex(0); mt = tex(1);
    cv.addEventListener('webglcontextlost', (e) => { e.preventDefault(); gl = null; dead = true; }); return gl;
  }
  // Where each dye may work: one colour channel for each dye, a quarter of the size of the drawing.
  function where(list, w, h) {
    const c = document.createElement('canvas'), x = c.getContext('2d'), ON = ['#f00', '#0f0', '#00f'], OFF = ['#0ff', '#f0f', '#ff0']; c.width = Math.ceil(w / 4); c.height = Math.ceil(h / 4); x.fillStyle = '#000'; x.fillRect(0, 0, c.width, c.height); x.scale(c.width / w, c.height / h);
    const poly = (P) => { x.beginPath(); P.forEach(([a, b], i) => x[i ? 'lineTo' : 'moveTo'](a, b)); x.closePath(); x.fill(); };
    list.forEach((d, i) => { if (!d) return; x.globalCompositeOperation = 'lighter'; x.fillStyle = ON[i]; if (d.only) d.only.forEach(poly); else x.fillRect(0, 0, w, h); if (d.not) { x.globalCompositeOperation = 'multiply'; x.fillStyle = OFF[i]; d.not.forEach(poly); } }); return c;
  }
  // who: a hero with an outfit. n: which drawing. im: the drawing, loaded. Gives a canvas, or null if this phone cannot do it. Three dyes go on at a time; an outfit with more of them goes round again.
  function make(who, n, im) {
    const o = (g.OUTFITS || {})[who]; if (!o || !o.pics[n]) return null; let c = im;
    for (let i = 0; i < o.dyes.length && c; i += 3) c = o.pics[n].slice(i, i + 3).some(Boolean) || !i ? round(o.dyes.slice(i, i + 3), o.pics[n].slice(i, i + 3), c) : c; return c;
  }
  function round(D, P, im) {
    const w = im.naturalWidth, h = im.naturalHeight; if (!w) return null;
    try {
      if (!begin()) return null; if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; } gl.viewport(0, 0, w, h); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
      gl.activeTexture(gl.TEXTURE0); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im); gl.activeTexture(gl.TEXTURE1); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, where(P, w, h));
      const all = (f, k) => { const v = []; for (let i = 0; i < 3; i++) v.push(...(D[i] ? f(D[i], P[i] || {}) : Array(k).fill(0))); return v; }, low = (r) => [r[0] <= 0 ? -1 : r[0], r[1]];
      gl.uniform2fv(U.H, all((d, own) => own.h || d.h, 2)); gl.uniform2fv(U.S, all((d, own) => low(own.s || d.s), 2)); gl.uniform2fv(U.V, all((d, own) => low(own.v || d.v), 2)); gl.uniform4fv(U.T, all((d) => { const own = P[D.indexOf(d)] || {}; return [d.to.hue, d.to.sat === undefined ? 1 : d.to.sat, (d.to.val === undefined ? 1 : d.to.val) * (own.val || 1), own.lift === undefined ? d.to.lift || 0 : own.lift]; }, 4)); gl.uniform2fv(U.M, all((d) => [d.to.base === undefined ? -1 : d.to.base, 0], 2)); gl.uniform1i(U.n, D.length);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); const c = document.createElement('canvas'); c.width = w; c.height = h; c.getContext('2d').drawImage(cv, 0, 0); c.naturalWidth = w; c.naturalHeight = h; c.complete = true; return c;
    } catch (e) { dead = true; gl = null; if (!/tainted|insecure|cross-origin/i.test(e.message)) console.error(e); return null; }
  }
  g.Dye = { make, get dead() { return dead; } };
})(window);
