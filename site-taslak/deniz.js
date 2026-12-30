// Açılış alanı: gerçek bir sualtı fotoğrafı (Nachosan, CC BY-SA 3.0, Wikimedia Commons) hafifçe dalgalanır;
// üstünde yavaş dolaşan aslan balıkları, kayalara düşen ışık ağı ve fareyi izleyen saydam kabarcıklar.
(function () {
  const tuval = document.getElementById('deniz');
  if (!tuval) return;
  const ctx = tuval.getContext('2d');
  const sakin = matchMedia('(prefers-reduced-motion: reduce)').matches;
  function tohum(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  function tuvalYap(w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }

  const foto = new Image(); foto.src = 'gorsel/kayalik.jpg';
  let W = 0, H = 0, oran = 1, ortu, isikMaske;
  const KUCUK = 7; let kw = 0, kh = 0, kDesen, kctx, kVeri;
  let paralaksX = 0, paralaksY = 0, hedefPX = 0, hedefPY = 0;

  function kur() {
    const z = window.__z || 1;
    W = tuval.clientWidth; H = tuval.clientHeight;
    if (!W || !H) return;
    oran = Math.min(2, (devicePixelRatio || 1) * z);
    tuval.width = Math.round(W * oran); tuval.height = Math.round(H * oran);
    // yazı okunsun diye koyulaştıran örtü
    ortu = tuvalYap(tuval.width, tuval.height); const x = ortu.getContext('2d');
    let g = x.createLinearGradient(0, 0, 0, ortu.height);
    g.addColorStop(0, 'rgba(6,34,52,.42)'); g.addColorStop(.55, 'rgba(6,34,52,.18)'); g.addColorStop(1, 'rgba(4,20,30,.45)');
    x.fillStyle = g; x.fillRect(0, 0, ortu.width, ortu.height);
    g = x.createRadialGradient(ortu.width * .5, ortu.height * .45, 0, ortu.width * .5, ortu.height * .45, ortu.width * .4);
    g.addColorStop(0, 'rgba(5,25,40,.32)'); g.addColorStop(1, 'rgba(5,25,40,0)');
    x.fillStyle = g; x.fillRect(0, 0, ortu.width, ortu.height);
    // ışık ağı: kayaların üst yüzlerine ve yüzeye yakın suya
    kw = Math.ceil(W / KUCUK); kh = Math.ceil(H / KUCUK);
    isikMaske = tuvalYap(kw, kh); const m = isikMaske.getContext('2d');
    g = m.createLinearGradient(0, 0, 0, kh);
    g.addColorStop(0, 'rgba(0,0,0,.55)'); g.addColorStop(.22, 'rgba(0,0,0,0)'); g.addColorStop(.58, 'rgba(0,0,0,0)');
    g.addColorStop(.72, 'rgba(0,0,0,1)'); g.addColorStop(1, 'rgba(0,0,0,.35)');
    m.fillStyle = g; m.fillRect(0, 0, kw, kh);
    kDesen = tuvalYap(kw, kh); kctx = kDesen.getContext('2d'); kVeri = kctx.createImageData(kw, kh);
    balikYerlestir(); karYap();
    if (sakin) ciz(0, 0);
  }

  function kostik(t) {
    const d = kVeri.data;
    for (let j = 0; j < kh; j++) for (let i = 0; i < kw; i++) {
      const x = i * .34, y = j * .34;
      const v = Math.sin(x + t * .5 + 1.8 * Math.sin(y * .8 + t * .35))
              + Math.sin(y * 1.1 - t * .42 + 1.6 * Math.sin(x * .7 - t * .3))
              + Math.sin((x + y) * .6 + t * .38) + .6 * Math.sin(x * 1.7 - y * .9 + t * .6);
      let a = 1 - Math.abs(v) * 1.1; a = a > 0 ? a * a * a : 0;
      const k = (j * kw + i) * 4; d[k] = 225; d[k + 1] = 248; d[k + 2] = 255; d[k + 3] = a * 255;
    }
    kctx.globalCompositeOperation = 'copy'; kctx.putImageData(kVeri, 0, 0);
    kctx.globalCompositeOperation = 'destination-in'; kctx.drawImage(isikMaske, 0, 0);
  }

  // Fotoğraf: kaplayacak biçimde, yavaş yaklaşıp uzaklaşan, şerit şerit dalgalanan
  function fotoCiz(t) {
    if (!foto.complete || !foto.naturalWidth) { ctx.fillStyle = '#1d6f8c'; ctx.fillRect(0, 0, W, H); return; }
    const fw = foto.naturalWidth, fh = foto.naturalHeight;
    const yakin = 1.08 + .04 * Math.sin(t * .045);                 // ~2,5 dakikada bir nefes alır gibi
    const olcek = Math.max(W / fw, H / fh) * yakin;
    const dw = fw * olcek, dh = fh * olcek;
    const ox = (W - dw) * (.5 + .03 * Math.sin(t * .031)) + paralaksX;
    const oy = (H - dh) * .56 + paralaksY;                       // kayalık şerit görünsün
    const serit = 4, n = Math.ceil(H / serit);
    for (let i = 0; i < n; i++) {
      const y = i * serit, u = y / H;
      const guc = sakin ? 0 : (1.6 * (1 - u) + .6);              // yüzeye yakın daha çok dalgalanır
      const kay = Math.sin(y * .045 + t * 1.1) * guc + Math.sin(y * .013 - t * .6) * guc * .7;
      const sy = (y - oy) / olcek;
      ctx.drawImage(foto, 0, sy, fw, serit / olcek + 1, ox + kay, y, dw, serit + .6);
    }
  }

  // --- balıklar: derinlikte dolaşan, dönerken boyu daralan, fareden hafif ürken ---
  const resimler = [
    { src: '../simulasyon/balik0.png', sola: true },
    { src: '../simulasyon/balik4.png', sola: true },
    { src: '../simulasyon/balik1.png', sola: true },
    { src: '../simulasyon/balik2.png', sola: false }
  ].map(b => { const i = new Image(); i.src = b.src; return { img: i, sola: b.sola }; });
  let baliklar = [];
  const rb = tohum(3);
  const sinir = (v, a, b) => Math.max(a, Math.min(b, v));
  const yAralik = d => (.68 + rb() * .17) * (1 - d) + (.5 + rb() * .14) * d;   // yakın: aşağıda, uzak: yukarıda
  function boyu(b) { return (.24 - .11 * b.d) * H; }
  function hedefSec(b) {
    let yon = rb() < .78 ? b.yuz : -b.yuz;                    // çoğunlukla aynı yöne devam
    const mesafe = (.14 + rb() * .26) * W;
    let hx = b.x + yon * mesafe;
    if (hx < .05 * W || hx > .95 * W) { yon = -yon; hx = b.x + yon * mesafe; }
    b.hx = sinir(hx, .04 * W, .96 * W);
    b.hd = sinir(b.d + (rb() - .5) * .45, 0, 1);
    b.hy = yAralik(b.hd) * H;
    b.hiz = 10 - 5 * b.d + rb() * 4;
    b.yuz = b.hx > b.x ? 1 : -1;
  }
  function balikYerlestir() {
    if (baliklar.length) { baliklar.forEach(b => { b.x = Math.min(b.x, W); b.y = Math.min(b.y, H); hedefSec(b); }); return; }
    const ilk = [[0, .08, .22], [1, .3, .78], [2, .85, .12], [3, .95, .88]];
    baliklar = ilk.map(([ri, d, ux]) => {
      const yuz = rb() < .5 ? 1 : -1;
      const b = { r: resimler[ri], d, x: ux * W, y: yAralik(d) * H, vx: 0, vy: 0, yuz, aci: yuz > 0 ? 0 : Math.PI,
                  mod: 'bekle', sure: 1 + rb() * 4, faz: rb() * 6, urk: 0, sakinlik: 0 };
      hedefSec(b); b.yuz = yuz; b.aci = yuz > 0 ? 0 : Math.PI; return b;
    });
  }
  let fare = null;
  function balikGuncelle(b, dt) {
    b.sure -= dt; b.urk = Math.max(0, b.urk - dt); b.sakinlik = Math.max(0, b.sakinlik - dt);
    // dönüş: üç boyutlu gibi, yan dönerken daralır
    const hedefAci = b.yuz > 0 ? 0 : Math.PI;
    b.aci += sinir(hedefAci - b.aci, -dt * 2.1, dt * 2.1);
    const yanlik = Math.abs(Math.cos(b.aci));                 // 1: tam yandan, 0: kafa ya da kuyruk bize dönük
    // fare üstünden geçerse hafif ürker
    if (fare && b.sakinlik <= 0) {
      const g = boyu(b), dx = b.x - fare.x, dy = b.y - fare.y, uz = Math.hypot(dx, dy);
      if (uz < g * .6) {
        b.vx += dx / (uz || 1) * 23; b.vy += dy / (uz || 1) * 14;
        b.urk = 1.4; b.sakinlik = 2.5;
        if (b.mod === 'bekle') b.sure = Math.max(b.sure, 1.5);
      }
    }
    if (b.urk > 0) { b.vx *= Math.pow(.35, dt); b.vy *= Math.pow(.35, dt); }
    else if (b.mod === 'bekle') {
      b.vx *= Math.pow(.25, dt); b.vy *= Math.pow(.25, dt);
      if (b.sure <= 0) { b.mod = 'yuz'; hedefSec(b); b.sure = 0; }
    } else {
      const dx = b.hx - b.x, dy = b.hy - b.y, uz = Math.hypot(dx, dy);
      const yavas = Math.min(1, uz / 70) * Math.pow(yanlik, 2);  // dönerken neredeyse durur
      const ix = dx / (uz || 1) * b.hiz * yavas, iy = dy / (uz || 1) * b.hiz * .5 * yavas;
      const k = 1 - Math.pow(.4, dt);
      b.vx += (ix - b.vx) * k; b.vy += (iy - b.vy) * k;
      b.d += sinir(b.hd - b.d, -dt * .02, dt * .02);            // yaklaşıp uzaklaşır
      if (uz < 10 || b.sure < -40) { b.mod = 'bekle'; b.sure = 4 + rb() * 7; }
    }
    b.x += b.vx * dt; b.y += b.vy * dt;
  }
  function balikCiz(b, t) {
    const img = b.r.img; if (!img.complete || !img.naturalWidth) return;
    const gen = boyu(b), boy = gen * img.naturalHeight / img.naturalWidth;
    const c = Math.cos(b.aci), yanlik = Math.abs(c);
    const salinim = Math.sin(t * .9 + b.faz) * (4 - 2 * b.d);
    const egim = sinir(b.vy / 30, -.12, .12) + Math.sin(t * 1.3 + b.faz) * .016;
    const yuzgec = 1 + Math.sin(t * 2.2 + b.faz) * .007 + b.urk * .05;   // ürkünce yüzgeçler açılır
    let sx = c; if (Math.abs(sx) < .1) sx = .1 * Math.sign(sx || 1);
    ctx.save();
    ctx.translate(b.x, b.y + salinim);
    ctx.rotate(egim * (c >= 0 ? 1 : -1));
    // dönerken hafif perspektif eğikliği
    ctx.transform(1, Math.sin(b.aci * 2) * .12, 0, 1, 0, 0);
    ctx.scale(sx * (b.r.sola ? -1 : 1), yuzgec);
    const parlak = .72 + .28 * yanlik - .18 * b.d;
    const bulanik = (b.d * 1.6).toFixed(2);
    ctx.globalAlpha = .97 - .42 * b.d;
    ctx.filter = `blur(${bulanik}px) saturate(${(.9 - .4 * b.d).toFixed(2)}) brightness(${parlak.toFixed(2)})`;
    ctx.drawImage(img, -gen / 2, -boy / 2, gen, boy);
    ctx.restore();
  }

  // --- askıdaki tanecikler ---
  let kar = [];
  function karYap() {
    const r = tohum(11); kar = [];
    const n = Math.round(W * H / 16000);
    for (let i = 0; i < n; i++) kar.push({ x: r() * W, y: r() * H, r: .4 + r() * 1, a: .1 + r() * .22, v: 2 + r() * 5, f: r() * 6 });
  }

  // --- fare: saydam kabarcıklar ve çok hafif derinlik kayması ---
  let kabarcik = [], sonKabarcik = 0;
  const alan = tuval.parentElement;
  function konum(e) { const k = tuval.getBoundingClientRect(); return { x: (e.clientX - k.left) / k.width * W, y: (e.clientY - k.top) / k.height * H }; }
  alan.addEventListener('pointerleave', () => { fare = null; hedefPX = hedefPY = 0; });
  alan.addEventListener('pointermove', e => {
    const p = konum(e); fare = p;
    hedefPX = (p.x / W - .5) * -10; hedefPY = (p.y / H - .5) * -6;
    if (sakin) return;
    const simdi = performance.now();
    if (simdi - sonKabarcik < 110 || kabarcik.length > 40) return;
    sonKabarcik = simdi;
    const n = Math.random() < .35 ? 2 : 1;
    for (let i = 0; i < n; i++) kabarcik.push({ x: p.x + (Math.random() - .5) * 10, y: p.y + (Math.random() - .5) * 6, r: 1.4 + Math.random() * 2.8, o: 0, L: 1.8 + Math.random() * 1.6, f: Math.random() * 6 });
  });

  function ciz(t, dt) {
    if (!W) return;
    paralaksX += (hedefPX - paralaksX) * Math.min(1, dt * 1.5); paralaksY += (hedefPY - paralaksY) * Math.min(1, dt * 1.5);
    ctx.setTransform(oran, 0, 0, oran, 0, 0);
    ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1; ctx.filter = 'none';
    fotoCiz(t);

    if (!sakin) baliklar.forEach(b => balikGuncelle(b, dt));
    baliklar.sort((a, b) => b.d - a.d);
    for (const b of baliklar) if (b.d >= .5) balikCiz(b, t);
    ctx.filter = 'none'; ctx.globalAlpha = 1;

    // ışık ağı
    kostik(t);
    ctx.globalCompositeOperation = 'screen'; ctx.globalAlpha = .2; ctx.imageSmoothingEnabled = true;
    ctx.drawImage(kDesen, 0, 0, W, H);
    ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;

    for (const b of baliklar) if (b.d < .5) balikCiz(b, t);
    ctx.filter = 'none';

    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(ortu, 0, 0); ctx.setTransform(oran, 0, 0, oran, 0, 0);

    ctx.fillStyle = '#e6f4f8';
    for (const p of kar) {
      if (!sakin) { p.y += p.v * dt * .35; p.x += Math.sin(t * .3 + p.f) * dt * 2; if (p.y > H) { p.y = -2; p.x = Math.random() * W; } }
      ctx.globalAlpha = p.a; ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, 6.283); ctx.fill();
    }

    ctx.lineWidth = .8;
    kabarcik = kabarcik.filter(k => (k.o += dt) < k.L);
    for (const k of kabarcik) {
      k.y -= (14 + k.r * 7) * dt; k.x += Math.sin(k.o * 5 + k.f) * dt * 6;
      const a = Math.min(1, k.o / .25) * (1 - k.o / k.L) * .24;
      ctx.globalAlpha = a; ctx.strokeStyle = '#f2fbff';
      ctx.beginPath(); ctx.arc(k.x, k.y, k.r, 0, 6.283); ctx.stroke();
      ctx.globalAlpha = a * .6; ctx.fillStyle = '#ffffff';
      ctx.beginPath(); ctx.arc(k.x - k.r * .35, k.y - k.r * .35, k.r * .28, 0, 6.283); ctx.fill();
    }
    ctx.globalAlpha = 1;
  }

  let onceki = 0, gorunur = true, calisiyor = false;
  function dongu(ms) {
    if (!gorunur || sakin) { calisiyor = false; return; }
    const t = ms / 1000, dt = Math.min(.05, onceki ? t - onceki : 0); onceki = t;
    ciz(t, dt);
    requestAnimationFrame(dongu);
  }
  function baslat() { if (!calisiyor && !sakin) { calisiyor = true; onceki = 0; requestAnimationFrame(dongu); } }
  new IntersectionObserver(es => { gorunur = es[0].isIntersecting; if (gorunur) baslat(); }).observe(tuval);
  new ResizeObserver(() => { kur(); }).observe(tuval);
  [foto, ...resimler.map(r => r.img)].forEach(i => i.addEventListener('load', () => { if (sakin) ciz(0, 0); }));
  kur(); baslat();
})();
