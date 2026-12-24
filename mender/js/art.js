// Pictures: sprites come from the art pack when present, otherwise plain stand-ins. Icons are inline SVG.
(function (g) {
  const A = g.ART_DATA;
  let img = null;
  const ready = !A ? Promise.resolve() : new Promise((ok) => { img = new Image(); img.onload = img.onerror = () => ok(); img.src = A.sheet; });
  const TINT = { odo: '#7fa6c9', wren: '#d9785f', moth: '#8e4fa3', pell: '#c58a1e', castellan: '#b9413a' };

  function sprite(name, scale) {
    const c = document.createElement('canvas'), f = A && A.frames[name];
    c.className = 'px';
    if (f && img && img.naturalWidth) {
      c.width = f[2]; c.height = f[3];
      const x = c.getContext('2d'); x.imageSmoothingEnabled = false;
      x.drawImage(img, f[0], f[1], f[2], f[3], 0, 0, f[2], f[3]);
    } else {
      c.width = 16; c.height = 16; const x = c.getContext('2d');
      x.fillStyle = '#1a1512'; x.fillRect(3, 1, 10, 14); x.fillStyle = TINT[name] || '#888'; x.fillRect(4, 2, 8, 12);
      x.fillStyle = '#1a1512'; x.fillRect(5, 5, 2, 2); x.fillRect(9, 5, 2, 2);
    }
    c.style.width = c.width * scale + 'px'; c.style.height = c.height * scale + 'px';
    return c;
  }

  const P = {
    bash: 'M4 4h10l6 8-6 8H4l5-8z', wall: 'M12 2l9 3v7c0 5-4 8-9 10-5-2-9-5-9-10V5z',
    gate: 'M3 21V9a9 9 0 0118 0v12h-3V11h-3v10h-2V11h-2v10H9V11H6v10z',
    needle: 'M21 3L9 13l-6 8 8-6L21 3zM17 5a1 1 0 100 2 1 1 0 000-2z', drop: 'M12 2c4 6 7 9 7 13a7 7 0 01-14 0c0-4 3-7 7-13z',
    burst: 'M12 1l2.5 6.5L21 4l-3.5 6.5L23 12l-5.5 1.5L21 20l-6.5-3.5L12 23l-2.5-6.5L3 20l3.5-6.5L1 12l5.5-1.5L3 4l6.5 3.5z',
    flame: 'M12 2c1 5 7 7 7 13a7 7 0 01-14 0c0-3 2-4 3-7 1 1 2 2 2 3 1-3 2-5 2-9z',
    heart: 'M12 21C5 15 2 12 2 8a5 5 0 0110-2 5 5 0 0110 2c0 4-3 7-10 13z',
    sun: 'M12 7a5 5 0 100 10 5 5 0 000-10zM11 1h2v4h-2zM11 19h2v4h-2zM1 11h4v2H1zM19 11h4v2h-4zM4 5l1.5-1.5 3 3L7 8zM16 17.5l1.5-1.5 3 3-1.5 1.5zM4 19l3-3 1.5 1.5-3 3zM16 6.5l3-3L20.5 5l-3 3z',
    sword: 'M21 2l-9 7-5 6 2 2 6-5zM5 14l5 5-2 1-2-1-3 3-1-1 3-3-1-2z', sweep: 'M2 6c9-4 18 1 20 13-5-7-12-9-20-7l4-3z',
    up: 'M12 2l9 10h-6v10H9V12H3z', fray: 'M4 3h7l-2 5 4 3-4 4 2 6H4zM13 3h7v18h-7l-1-5 4-5-4-3z', summon: 'M12 3v6M12 3a4 4 0 014 4v5h4l-8 9-8-9h4V7a4 4 0 014-4z',
    stun: 'M13 1L4 14h6l-1 9 10-14h-7z', chest: 'M3 10V7a4 4 0 014-4h10a4 4 0 014 4v3h-7v3h-4v-3zM3 12h5v3h8v-3h5v9H3z',
    camp: 'M12 2c1 4 5 5 5 10a5 5 0 01-10 0c0-3 2-3 3-5l1 2c1-2 1-4 1-7zM3 19l18-3v3L3 22z', coin: 'M8 3h8v3H8zM9 7h6v10H9zM8 18h8v3H8z', ask: 'M7 8a5 5 0 119 3c-1 1-3 2-3 5h-3c0-4 3-5 3-7a1.5 1.5 0 00-3-1zM10 18h3v3h-3z',
    leaf: 'M20 3C9 3 4 8 4 14c0 2 .6 3.6 1.5 5L3 21.5 4.5 23l2.7-2.7C8.5 21 10 21 11 21c7 0 9-8 9-18zM8 17c2-5 5-8 9-10-3 4-5 7-7.5 11z', coat: 'M8 3l4 3 4-3 6 4-2 6-3-1v9H7v-9l-3 1-2-6zM11 9v9h2V9z', ring: 'M12 6l-3-4h6zM12 7a7.5 7.5 0 100 15 7.5 7.5 0 000-15zm0 3a4.5 4.5 0 110 9 4.5 4.5 0 010-9z',
    sunder: 'M12 2l9 3v7c0 5-4 8-9 10l1-6-3-2 3-4-2-3zM10 2.7L3 5v7c0 4 3 7 6 9l1-5-3-2 3-4-2-3z', horn: 'M3 9h5l9-6v18l-9-6H3zM19 8c2 1 2 7 0 8zM5 16h3l1 5H6z', oath: 'M11 1h2l1 13h4v3h-4v5h-4v-5H6v-3h4z',
    star: 'M12 2l3 7 7 .7-5.3 4.8L18.5 22 12 18l-6.5 4 1.8-7.5L2 9.7 9 9z', lock: 'M6 10V7a6 6 0 0112 0v3h2v12H4V10zM9 10h6V7a3 3 0 00-6 0z', book: 'M3 4c4-1 7 0 9 2 2-2 5-3 9-2v15c-4-1-7 0-9 2-2-2-5-3-9-2z', seal: 'M12 2l2.5 2 3-.5 1 3 2.5 2-1 3 1 3-2.5 2-1 3-3-.5L12 21l-2.5-2-3 .5-1-3L3 14.5l1-3-1-3 2.5-2 1-3 3 .5zM12 8a3.5 3.5 0 100 7 3.5 3.5 0 000-7z', bag: 'M8 8V6a4 4 0 018 0v2h4l1 14H3L4 8zM10 8h4V6a2 2 0 00-4 0z',
    skull: 'M12 2a9 9 0 00-9 9c0 3 2 5 4 6v4h10v-4c2-1 4-3 4-6a9 9 0 00-9-9zM8 9a2 2 0 110 5 2 2 0 010-5zm8 0a2 2 0 110 5 2 2 0 010-5z', crown: 'M2 6l5 5 5-8 5 8 5-5-2 14H4z',
    spikes: 'M2 21l4-15 4 15zM8 21l4-19 4 19zM14 21l4-15 4 15z',
  };
  const icon = (n, cls) => '<svg class="ic ' + (cls || '') + '" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" fill-rule="evenodd" d="' + P[n] + '"/></svg>';
  g.Art = { ready, sprite, icon, has: (n) => !!(A && A.frames[n]), tile(name, x, dx, dy) { const f = A.frames[name]; x.drawImage(img, f[0], f[1], f[2], f[3], dx, dy, 16, 16); }, TINT };
})(window);
