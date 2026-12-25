// Living paintings: a flat painting whose hair and coat sway, who breathes and blinks. Each painting has a small map:
// red = hair, green = coat, blue = how much a part rises with a breath. Where the browser cannot do this, the painting holds still.
// Only used when the page is opened with #painted, until the new look is approved.
(function (g) {
  if (!/painted/.test(location.hash + location.search)) return;
  document.documentElement.classList.add('painted'); const S = g.Scene, calm = matchMedia('(prefers-reduced-motion: reduce)').matches, TAU = 6.2832, rnd = (i) => ((Math.sin(i * 127.1 + 3.7) * 43758.5453) % 1 + 1) % 1, seg = (p, a, b) => Math.max(0, Math.min(1, (p - a) / (b - a))), out = (t) => 1 - (1 - t) ** 3, ease = (t) => t * t * (3 - 2 * t);
  // eyes: across, down, half width, half height (all in pixels of the painting), tilt. jars: across, down, size of glow (parts of the height).
  const ART = {
    stand: { w: 804, h: 1511, amp: 1, eyes: [[398, 135, 17, 7, 0.16], [449, 146, 15, 6.5, 0.16]], jars: [[460, 632, 0.075], [189, 737, 0.045], [150, 845, 0.05], [139, 975, 0.05], [361, 877, 0.045], [347, 973, 0.045], [565, 772, 0.048], [620, 905, 0.052], [670, 1036, 0.048]] },
    face: { w: 1205, h: 1599, amp: 1.5, eyes: [[584, 268, 40, 17, 0.1], [716, 294, 34, 16, 0.08]], jars: [[667, 1465, 0.13]] },
    jar: { w: 1600, h: 899, amp: 1.7, eyes: [[651, 194, 27, 12, 0.12], [748, 206, 22, 11, 0.06]], jars: [] },
  };
  const src = (n) => S.load('nim2/' + n), VS = '#version 300 es\nin vec2 a;uniform vec4 view;out vec2 u;void main(){u=view.xy+vec2(a.x*.5+.5,.5-a.y*.5)*view.zw;gl_Position=vec4(a,0.,1.);}';
  const FS = `#version 300 es
precision highp float; in vec2 u; out vec4 o; uniform sampler2D pic, map; uniform float t, wind, breath, amp, asp; uniform vec4 lit, eye[2]; uniform vec2 lid[2];
vec2 mv(vec2 p){ vec3 m = texture(map, p).rgb; vec2 d = vec2(0.);
  d.x += m.r * (sin(t*1.25 + p.y*6. + p.x*2.)*.0052 + sin(t*2.3 + p.y*14. - p.x*8.)*.0022 + sin(t*.7)*.002) * wind; d.y += m.r * sin(t*1.7 + p.x*10.)*.0022*wind;
  d.x += m.g * (sin(t*1.05 + p.y*4. + p.x*3.)*.0066 + sin(t*2.1 + p.y*10.)*.0018) * wind; d.y += m.g * sin(t*1.4 + p.x*9.)*.0024*wind;
  d.y -= m.b * (.5 + .5*sin(t*1.5))*.0036*breath; d.x += m.b * sin(t*.62)*.0024*breath; return d * amp * vec2(1./asp, 1.); }
void main(){ vec2 p = u - mv(u - mv(u)); float ink = 0.;
  for (int i = 0; i < 2; i++) { vec4 e = eye[i]; float k = lid[i].y; if (k <= 0.) continue; vec2 q = (p - e.xy)*vec2(asp, 1.); float c = cos(lid[i].x), s = sin(lid[i].x); q = vec2(q.x*c + q.y*s, -q.x*s + q.y*c)/e.zw; float h = sqrt(max(0., 1. - q.x*q.x*.62)), L = (-1. + 1.86*k)*h; if (abs(q.x) < 1.2) ink = max(ink, smoothstep(.2, .04, abs(q.y - L + .05))*smoothstep(.15, .6, k)*smoothstep(1.2, .85, abs(q.x))); if (abs(q.x) < 1.25 && q.y > -1.42*h && q.y < L) { q.y = -1.42*h + (q.y + 1.42*h)*(.42*h)/(L + 1.42*h); vec2 r = q*e.zw; p = e.xy + vec2(r.x*c - r.y*s, r.x*s + r.y*c)*vec2(1./asp, 1.); } }
  vec4 c = (p.x < 0. || p.y < 0. || p.x > 1. || p.y > 1.) ? vec4(0.) : texture(pic, p, -.6); vec2 l = (u - lit.xy)*vec2(asp, 1.); c.rgb *= 1. - .82*ink; c.rgb *= 1. + lit.w*exp(-dot(l, l)/(lit.z*lit.z))*vec3(1.1, .72, .3); o = c; }`;
  let gl = null, glc = null, U = {}, dead = false; const tex = {};
  function begin() {
    if (gl || dead) return gl; glc = document.createElement('canvas'); glc.width = glc.height = 16; gl = glc.getContext('webgl2', { premultipliedAlpha: true, antialias: false }); if (!gl) { dead = true; return null; }
    const mk = (type, code) => { const s = gl.createShader(type); gl.shaderSource(s, code); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s)); return s; }, pr = gl.createProgram(); gl.attachShader(pr, mk(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, mk(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr); gl.useProgram(pr);
    const b = gl.createBuffer(), at = gl.getAttribLocation(pr, 'a'); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(at); gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0); for (const n of ['view', 't', 'wind', 'breath', 'amp', 'asp', 'lit', 'eye', 'lid', 'pic', 'map']) U[n] = gl.getUniformLocation(pr, n); gl.uniform1i(U.pic, 0); gl.uniform1i(U.map, 1);
    glc.addEventListener('webglcontextlost', (e) => { e.preventDefault(); dead = true; gl = null; }); return gl;
  }
  function textures(n) { if (tex[n]) return tex[n]; const a = src(n), b = src(n + '-map'); if (!a.naturalWidth || !b.naturalWidth) return null; const up = (im, mip) => { const q = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, q); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, mip); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im); if (mip) gl.generateMipmap(gl.TEXTURE_2D); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, mip ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); return q; }; return (tex[n] = [up(a, true), up(b, false)]); }
  const blink = (t, seed) => { const c = (t + seed * 1.7) % 4.3, d = (t + seed) % 11.9, f = (v) => (v < 0.07 ? v / 0.07 : v < 0.1 ? 1 : v < 0.24 ? 1 - (v - 0.1) / 0.14 : 0); return Math.max(f(c), f(d)); };
  // Paint `n` on x at (dx, dy, dw, dh). view = the part of the painting to show (across, down, wide, tall, all 0 to 1).
  function paint(x, n, t, dx, dy, dw, dh, o = {}) {
    const A = ART[n], v = o.view || [0, 0, 1, 1], M = x.getTransform(), K = Math.hypot(M.a, M.b), w = Math.max(1, Math.round(dw * K)), h = Math.max(1, Math.round(dh * K));
    try {
      if (!calm && begin()) { const T = textures(n); if (T) {
        if (glc.width < w || glc.height < h) { glc.width = Math.max(glc.width, w); glc.height = Math.max(glc.height, h); } gl.viewport(0, 0, w, h); gl.clearColor(0, 0, 0, 0); gl.enable(gl.SCISSOR_TEST); gl.scissor(0, 0, w, h); gl.clear(gl.COLOR_BUFFER_BIT); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, T[1]); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, T[0]);
        gl.uniform4fv(U.view, v); gl.uniform1f(U.t, t); gl.uniform1f(U.wind, o.wind == null ? 1 : o.wind); gl.uniform1f(U.breath, o.breath == null ? 1 : o.breath); gl.uniform1f(U.amp, A.amp); gl.uniform1f(U.asp, A.w / A.h); gl.uniform4fv(U.lit, o.lit || [0, 0, 1, 0]); const k = o.blink || 0; gl.uniform4fv(U.eye, A.eyes.flatMap((e) => [e[0] / A.w, e[1] / A.h, e[2] / A.h, e[3] / A.h])); gl.uniform2fv(U.lid, A.eyes.flatMap((e) => [e[4], k])); gl.drawArrays(gl.TRIANGLES, 0, 3);
        x.drawImage(glc, 0, glc.height - h, w, h, dx, dy, dw, dh); return true; } }
    } catch (e) { dead = true; gl = null; } // a page opened straight from disk may not hand pictures to the graphics chip
    const im = src(n); if (im.naturalWidth) { const u0 = Math.max(0, v[0]), v0 = Math.max(0, v[1]), u1 = Math.min(1, v[0] + v[2]), v1 = Math.min(1, v[1] + v[3]); x.drawImage(im, u0 * im.naturalWidth, v0 * im.naturalHeight, (u1 - u0) * im.naturalWidth, (v1 - v0) * im.naturalHeight, dx + (u0 - v[0]) / v[2] * dw, dy + (v0 - v[1]) / v[3] * dh, (u1 - u0) / v[2] * dw, (v1 - v0) / v[3] * dh); return true; } return false;
  }
  const dots = {}; function dot(c) { if (dots[c]) return dots[c]; const s = document.createElement('canvas'), x = s.getContext('2d'); s.width = s.height = 128; const q = x.createRadialGradient(64, 64, 0, 64, 64, 64); for (const [p, a] of [[0, 1], [0.12, 0.75], [0.3, 0.3], [0.6, 0.08], [1, 0]]) q.addColorStop(p, 'rgba(' + c + ',' + a + ')'); x.fillStyle = q; x.fillRect(0, 0, 128, 128); return (dots[c] = s); }
  const put = (x, c, px, py, r, a) => { x.globalAlpha = Math.max(0, Math.min(1, a)); x.drawImage(dot(c), px - r, py - r, r * 2, r * 2); x.globalAlpha = 1; };
  function fly(x, px, py, r, a, t, turn = 0) { // one firefly: a hot body, a halo, and two beating wings
    x.globalCompositeOperation = 'lighter'; put(x, '255,165,45', px, py, r * 6.5, 0.55 * a); put(x, '255,240,190', px, py, r * 2.1, a); const f = 0.35 + 0.65 * Math.abs(Math.sin(t * 34 + turn * 9)); x.save(); x.translate(px, py); x.rotate(turn); x.globalAlpha = 0.2 * a; x.fillStyle = '#ffdc96'; for (const s of [-1, 1]) for (const [ln, up, tilt] of [[1.05, 0.55, -0.5], [0.75, 0.15, -0.05]]) { x.beginPath(); x.ellipse(s * r * ln * 0.8, -r * up, r * ln, r * 0.34 * f, s * tilt, 0, TAU); x.fill(); } x.restore(); x.globalAlpha = 1; x.globalCompositeOperation = 'source-over';
  }

  // ---------- standing in a place ----------
  const P = 0.07, seedOf = () => Math.random() * 9, oldFigure = S.figure, oldFace = S.face, oldHas = S.has; Object.assign(S.FIGS.nim, { h: 1511 / 804, k: 1.2 });
  S.figure = function (name, unit) {
    if (name !== 'nim') return oldFigure(name, unit); const el = oldFigure(name, unit), im = el.querySelector('img'), c = document.createElement('canvas'), x = c.getContext('2d'), k = 103 * S.FIGS.nim.k, seed = seedOf(), eH = 48 * unit * 1.22, H = eH * k / 100, W = H * 804 / 1511, D = Math.min(2.5, Math.max(1.5, g.devicePixelRatio || 1)); el.classList.add('living');
    c.width = Math.round((W + 2 * P * H) * D); c.height = Math.round(H * (1 + 2 * P) * D); c.style.cssText = im.style.cssText.replace(/height:[^;]+/, 'height:' + H * (1 + 2 * P) + 'px').replace(/bottom:[^;]+/, 'bottom:' + (-0.03 * eH - P * H) + 'px'); im.remove(); el.append(c); let last = 0, seen = false;
    const act = { strike: 1, cast: 1, hurt: 1, guard: 1, happy: 1 }; el.act = (pose, ms) => { if (calm || !act[pose]) return; const m = S.MOVES[pose]; if (m) c.animate(m, { duration: Math.max(260, ms || 700), easing: 'ease-out', iterations: pose === 'happy' && !ms ? 3 : 1 }); gust = performance.now() + (pose === 'hurt' || pose === 'strike' ? 900 : 500); }; let gust = 0, blow = 1;
    const step = (now) => {
      if (!c.isConnected) { if (seen || now > 6e8) return; return requestAnimationFrame(step); } if (now - last < (calm ? 1e9 : 30) && last) { if (calm) return; return requestAnimationFrame(step); } if (last && document.querySelector('.cutin')) return requestAnimationFrame(step);
      const t = now / 1000 + seed, h = H * D, w = W * D, p = P * H * D; blow += ((now < gust ? 2.6 : 1) - blow) * 0.12; x.clearRect(0, 0, c.width, c.height); const bugs = Array.from({ length: 6 }, (_, i) => { const a = t * (0.32 + rnd(i) * 0.3) + i * 1.9, z = Math.sin(a * 0.8 + i); return [p + w * (0.5 + 0.5 * Math.sin(a)), p + h * (0.52 + 0.3 * Math.sin(a * 0.73 + i * 2.1) + 0.04 * Math.sin(t * 2 + i)), h * (0.0042 + 0.0022 * z), z, 0.55 + 0.45 * Math.sin(t * (2 + rnd(i + 4)) + i * 2)]; });
      for (const b of bugs) if (b[3] < 0) fly(x, b[0], b[1], b[2], 0.7 * b[4], t, 0);
      const drawn = paint(x, 'stand', t, 0, 0, c.width, c.height, { view: [-p / w, -p / h, c.width / w, c.height / h], blink: blink(t, seed), wind: blow }); if (drawn) { if (!last) seen = true; last = now; }
      x.globalCompositeOperation = 'lighter'; ART.stand.jars.forEach(([jx, jy, r], i) => { const f = 0.62 + 0.22 * Math.sin(t * 2.1 + i * 1.7) + 0.16 * Math.sin(t * 5.3 + i * 4); put(x, '255,176,60', p + jx / 804 * w, p + jy / 1511 * h, r * h * (i ? 1 : 1.15), (i ? 0.34 : 0.5) * f); }); x.globalCompositeOperation = 'source-over';
      for (const b of bugs) if (b[3] >= 0) fly(x, b[0], b[1], b[2], b[4], t, 0); requestAnimationFrame(step);
    }; requestAnimationFrame(step); return el;
  };
  S.face = function (name, css) { const el = oldFace(name, css); if (name !== 'nim') return el; const im = el.querySelector('img'), W = css / 0.44; im.src = src('face').src; im.style.cssText = 'position:absolute;max-width:none;width:' + W + 'px;left:' + (css / 2 - 0.535 * W) + 'px;top:' + (css / 2 - 0.2 * W * 1599 / 1205) + 'px'; return el; };

  // ---------- cut-ins ----------
  // A view of a painting that fills the screen: its centre (across, down) and how wide a slice of it to show.
  const shot = (n, cx, cy, wide, W, H) => { const A = ART[n], vw = wide, vh = wide * (A.w / A.h) * (H / W); return [cx - vw / 2, cy - vh / 2, vw, vh]; };
  const where = (v, a, b, W, H) => [(a - v[0]) / v[2] * W, (b - v[1]) / v[3] * H];
  function lens(x, W, H, t, a) { for (let i = 0; i < 9; i++) { const px = (rnd(i) * W * 1.2 + t * (14 + rnd(i + 3) * 26)) % (W * 1.2) - W * 0.1, py = H * (0.15 + rnd(i + 9) * 0.85) - Math.sin(t * 0.8 + i) * H * 0.08, r = H * (0.03 + rnd(i + 5) * 0.09); x.globalCompositeOperation = 'lighter'; put(x, '255,180,70', px, py, r * 1.6, 0.3 * a * (0.6 + 0.4 * Math.sin(t * 2 + i * 2))); } x.globalCompositeOperation = 'source-over'; } // fireflies too near to be sharp
  function streaks(x, W, H, a, seed) { x.globalCompositeOperation = 'lighter'; for (let i = 0; i < 26; i++) { const y = rnd(i + seed) * H, l = W * (0.3 + rnd(i + seed + 40) * 0.7), px = (rnd(i + seed + 80) - 0.3) * W; const q = x.createLinearGradient(px, 0, px + l, 0); q.addColorStop(0, 'rgba(255,190,100,0)'); q.addColorStop(0.6, 'rgba(255,205,130,' + 0.35 * a + ')'); q.addColorStop(1, 'rgba(255,230,180,0)'); x.fillStyle = q; x.fillRect(px, y, l, 1 + rnd(i + seed + 20) * 3); } x.globalCompositeOperation = 'source-over'; }
  function swarm(x, W, H, ox, oy, e, t, n, wide) { // fireflies pouring out of (ox, oy) toward the viewer
    for (let i = 0; i < n; i++) { const born = rnd(i + 300) * 0.35, u = (e - born) / (1 - born); if (u <= 0) continue; const a = wide ? rnd(i) * TAU : (rnd(i) - 0.5) * 2.1, v = (0.25 + rnd(i + 50) * 0.95) * W * (wide ? 0.75 : 0.8), k = out(u), px = ox + Math.cos(a) * v * k + Math.sin(t * 5 + i) * W * 0.012, py = oy + Math.sin(a) * v * k * 0.75 + Math.cos(t * 4 + i * 2) * H * 0.03, r = H * (0.006 + rnd(i + 90) * 0.012) * (0.5 + k * 1.7); fly(x, px, py, r, Math.min(1, u * 9) * (1 - seg(u, 0.75, 1) * 0.7), t + i, Math.sin(t * 2 + i) * 0.5); } }
  const CUT = {
    jar(x, W, H, p, t) {
      if (p < 0.3) { const u = p / 0.3, v = shot('face', 0.545, 0.2 - 0.004 * u, 0.66 - 0.13 * ease(u), W, H); paint(x, 'face', t, 0, 0, W, H, { view: v, wind: 1.5, blink: seg(p, 0.05, 0.08) * (1 - seg(p, 0.09, 0.13)), lit: [0.72, 0.36, 0.2, 0.25 + 0.55 * u + 0.1 * Math.sin(t * 13)] }); lens(x, W, H, t, 0.5 + 0.5 * u); const f = seg(p, 0.27, 0.3); if (f) { x.fillStyle = 'rgba(255,240,205,' + 0.75 * f + ')'; x.fillRect(0, 0, W, H); } return; }
      const go = out(seg(p, 0.3, 0.46)), hit = seg(p, 0.46, 1), kick = p >= 0.46 ? (1 - out(seg(hit, 0, 0.4))) * 0.07 : 0, wide = 0.985 - 0.1 * (1 - go) - kick - 0.05 * out(hit), v = shot('jar', 0.5 + 0.012 * out(hit), 0.5, wide, W, H), slide = (1 - go) ** 2 * W * 0.55; v[1] = Math.max(0, Math.min(1 - v[3], v[1])); v[0] = Math.max(0, Math.min(1 - v[2], v[0]));
      x.fillStyle = '#04081a'; x.fillRect(0, 0, W, H); if (go < 0.9) for (let i = 5; i > 0; i--) { x.globalAlpha = 0.15; x.drawImage(src('jar'), v[0] * 1600, v[1] * 899, v[2] * 1600, v[3] * 899, -slide - i * W * 0.05 * (1 - go), 0, W, H); } x.globalAlpha = 1; paint(x, 'jar', t, -slide, 0, W, H, { view: v, wind: 2.4 + 2 * (1 - hit), breath: 0.5, lit: [0.74, 0.58, 0.5, p < 0.46 ? 0.05 : 0.4 * (1 - hit) ** 2] });
      const [jx, jy] = where(v, 0.735, 0.585, W, H), dark = 1 - seg(p, 0.455, 0.56); if (dark > 0) { const q = x.createLinearGradient(jx + W * 0.045 - slide, 0, jx + W * 0.1 - slide, 0); q.addColorStop(0, 'rgba(4,8,24,0)'); q.addColorStop(1, 'rgba(4,8,24,' + dark + ')'); x.fillStyle = q; x.fillRect(jx - slide, 0, W, H); } // the swarm is still in the jar
      if (go < 1) streaks(x, W, H, 1 - go, Math.floor(t * 24) % 7); x.globalCompositeOperation = 'lighter'; put(x, '255,190,80', jx - slide, jy, W * (0.13 + 0.03 * Math.sin(t * 17)), 0.32); x.globalCompositeOperation = 'source-over'; if (p >= 0.46) swarm(x, W, H, jx, jy, hit, t, 60, false);
    },
    burst(x, W, H, p, t) {
      const night = () => { let q = x.createLinearGradient(0, 0, 0, H); q.addColorStop(0, '#050817'); q.addColorStop(1, '#1b1016'); x.fillStyle = q; x.fillRect(0, 0, W, H); };
      if (p < 0.2) { const u = p / 0.2; paint(x, 'face', t, 0, 0, W, H, { view: shot('face', 0.54, 0.178, 0.4 - 0.06 * ease(u), W, H), wind: 2, lit: [0.55, 0.42, 0.3, 0.2 + 0.8 * u] }); lens(x, W, H, t, 0.4 + 0.6 * u); return; }
      const J = ART.stand.jars; night();
      if (p < 0.42) { const u = seg(p, 0.2, 0.42), v = shot('stand', 0.5, 0.66 - 0.26 * ease(u), 1.28 - 0.1 * u, W, H); paint(x, 'stand', t, 0, 0, W, H, { view: v, wind: 2.6, lit: [0.5, 0.6, 0.4, 0.5 * u] }); x.globalCompositeOperation = 'lighter'; [3, 7, 2, 6, 8, 5, 4, 1, 0].forEach((j, i) => { const on = seg(u, i * 0.085, i * 0.085 + 0.08), [px, py] = where(v, J[j][0] / 804, J[j][1] / 1511, W, H), pop = on * (1 + 1.4 * (1 - seg(u, i * 0.085 + 0.05, i * 0.085 + 0.3))); if (on) { put(x, '255,170,50', px, py, W * 0.1 * pop, 0.85); put(x, '255,245,210', px, py, W * 0.032 * pop, 0.95); } }); x.globalCompositeOperation = 'source-over'; lens(x, W, H, t, 1); return; }
      const hit = seg(p, 0.42, 1), v = shot('stand', 0.5, 0.205 - 0.02 * out(hit), 1.3 - 0.2 * (1 - out(seg(hit, 0, 0.35))) - 0.08 * hit, W, H), cx = W * 0.5, cy = H * 0.62; x.globalCompositeOperation = 'lighter'; put(x, '255,150,40', cx, cy, W * 0.75, 0.75 * (1 - hit * 0.4));
      for (let i = 0; i < 40; i++) { const a = rnd(i) * TAU + t * 0.12 * (i % 2 ? 1 : -1), w = 0.012 + rnd(i + 8) * 0.04, q = x.createRadialGradient(cx, cy, W * 0.05, cx, cy, W * 0.8); q.addColorStop(0, 'rgba(255,205,110,.17)'); q.addColorStop(1, 'rgba(255,140,40,0)'); x.fillStyle = q; x.beginPath(); x.moveTo(cx, cy); x.lineTo(cx + Math.cos(a - w) * W, cy + Math.sin(a - w) * W); x.lineTo(cx + Math.cos(a + w) * W, cy + Math.sin(a + w) * W); x.fill(); } x.globalCompositeOperation = 'source-over';
      swarm(x, W, H, cx, cy, hit * 0.9, t, 45, true); paint(x, 'stand', t, 0, 0, W, H, { view: v, wind: 3.4, lit: [0.5, 0.3, 0.5, 0.75 * (1 - hit) + 0.2] }); swarm(x, W, H, cx, H * 1.02, hit, t + 3, 60, true);
    },
    needle(x, W, H, p, t) { // stands in until the painting of the steal arrives
      if (p < 0.34) { const u = p / 0.34; paint(x, 'face', t, 0, 0, W, H, { view: shot('face', 0.545, 0.2, 0.6 - 0.12 * ease(u), W, H), wind: 1.4, blink: seg(p, 0.12, 0.15) * (1 - seg(p, 0.16, 0.2)), lit: [0.7, 0.4, 0.2, 0.3] }); lens(x, W, H, t, 0.5); return; }
      const go = out(seg(p, 0.34, 0.47)), hit = seg(p, 0.47, 1), v = shot('stand', 0.36 - 0.05 * go, 0.2, 1.02 - 0.12 * out(hit), W, H), sl = (1 - go) ** 2 * W * 0.6; let q = x.createLinearGradient(0, 0, W, 0); q.addColorStop(0, '#1c1220'); q.addColorStop(1, '#050817'); x.fillStyle = q; x.fillRect(0, 0, W, H); x.globalCompositeOperation = 'lighter'; put(x, '255,150,60', W * 0.2, H * 0.5, W * 0.5, 0.35); x.globalCompositeOperation = 'source-over'; if (go < 1) streaks(x, W, H, 1 - go, Math.floor(t * 24) % 7); paint(x, 'stand', t, sl, 0, W, H, { view: v, wind: 2.4, lit: [0.1, 0.18, 0.12, 0.7 * (1 - hit)] });
      const [px, py] = where(v, 80 / 804, 278 / 1511, W, H), s = Math.sin(Math.min(1, hit * 2.2) * Math.PI), r = W * 0.16 * s; if (p > 0.47 && s > 0) { x.globalCompositeOperation = 'lighter'; put(x, '255,220,140', px, py, r * 1.3, 0.8); x.fillStyle = 'rgba(255,250,225,.95)'; for (const a of [0, Math.PI / 2]) { x.save(); x.translate(px, py); x.rotate(a + hit * 0.5); x.beginPath(); x.moveTo(-r, 0); x.quadraticCurveTo(0, -r * 0.05, r, 0); x.quadraticCurveTo(0, r * 0.05, -r, 0); x.fill(); x.restore(); } x.globalCompositeOperation = 'source-over'; }
    },
  };
  const uses = ['nim2/stand', 'nim2/face', 'nim2/jar', 'nim2/stand-map', 'nim2/face-map', 'nim2/jar-map']; uses.forEach((n) => S.load(n));
  g.Living = {
    ART, paint, cut: (n, x, W, H, p, t) => CUT[n](x, W, H, p, t),
    shots: { needle: { paint: 'needle', uses, hit: 0.47, at: [0.2, 0.42], glow: '255,205,120', sparks: 0.8, ms: 2000 }, jar: { paint: 'jar', uses, hit: 0.46, at: [0.75, 0.58], glow: '255,190,80', sparks: 1.1, ms: 2500 }, burst: { paint: 'burst', uses, hit: 0.42, at: [0.5, 0.62], glow: '255,190,100', sparks: 2, ms: 3200 } },
    cards: { 'nim|needle': ['nim2/stand', 0.385, 0.13, 146, 1], 'nim|jar': ['nim2/jar', 0.57, 0.42, 222, 0], 'nim|burst': ['nim2/stand', 0.5, 0.16, 150, 0] },
  };
})(window);
