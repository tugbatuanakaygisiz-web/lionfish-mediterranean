/* Temsili fotoğraflar: gövde sabit durur, yalnız yüzgeç uçları suda gibi çok hafif salınır.
   Yüzgeç = [kök x, kök y, uç x, uç y, yarı genişlik, gecikme]; balik = balığın dış çizgisi (yüzde olarak x,y noktaları; dışarıda kalan kaya ve su hiç oynamaz); sabit = kuyruğun gövdeye bağlandığı, hiç oynamayan yer [x, y, yarı en, yarı boy]; ust = gövdenin önünden geçen, ayrı katmanda oynayan yüzgeç. x ve y fotoğrafın en ve boyuna, genişlik enine oranla.
   Yalnız değiştirmeye izin veren CC BY fotoğraflar kullanılır; künyede değiştirildiği yazar. */
const INAT = "https://inaturalist-open-data.s3.amazonaws.com/photos/";
const BOS_YUZGEC = [0, 0, 1, 0, .001, 0]; // boyacı hep 5 yüzgeç bekler; eksik olan etkisiz bir satırla dolar
const TEMSILI = [
  { f: [INAT + "581833639/medium.jpg", "Julien Renoult", "CC BY 4.0", "5868033539"],
    balik: ["23.5,62 25,57 28.5,50 33,45 30,41 26,35.5 28,34.5 31,36 33,38 30,20.5 33,22 35,33 37.5,40 38,30 39.5,15 42,16 42,25 41,38 45,31 50,17 51.5,18 50.5,23 46,35 52,28 58,20.5 58.5,23 54,30 62.5,25.5 63,27.5 66,27 66,29 69.5,29 70,32 71.5,38 72,46 69,50.5 71.5,47.5 73.5,43 75.5,38.5 80,37 82,40 83.5,48 84,56 84.5,63 83,68.5 79,67.5 74,65 71.5,61 69,59.5 72,64 73,68.5 71,73 69,74.8 66,74.8 63,71 60.5,68 61.8,72 61,77 58.5,81 55,84 50,83.8 44,81 41,75 40.5,69 39,68.5 35,69.5 31,70 27,67 24,64"],
    sabit: [.700, .540, .040, .050],
    yuzgec: [[.45, .47, .47, .15, .20, 0], [.72, .55, .84, .54, .12, 1.6], [.47, .66, .53, .85, .10, 2.7], [.64, .60, .70, .74, .06, 3.6], [.41, .56, .66, .53, .065, 4.4]] },
  { f: [INAT + "581833666/medium.jpg", "Julien Renoult", "CC BY 4.0", "5868033539"],
    balik: ["31,60 33,57 35.5,52 39,49.5 41.5,46 45,37.5 47,34.5 48,36 50,33.5 52.3,31.5 52.3,35 51,38 54,36.5 58.2,34.3 57.8,37 55,40 58,39.5 61.8,38.5 61.2,41.5 58,43.5 61,43.5 65.5,43 64.5,46 63,46.6 71.8,46.6 71.8,48.5 72.6,51 72.8,54 71.5,56 74,50.5 77.5,47.5 80.5,48.5 83,51.5 84.5,56 85.5,60 86,66 85.3,71 82,76 78,78.5 75.5,77.5 72.5,73 70,69 70,72 71,76.5 69,79 67,80.6 64,79.5 61,76.5 59,76 56.5,77.8 53.5,77 52,77.5 48.5,76.5 45,73.5 42,68.8 38,68.8 35,67.5 32,65"],
    sabit: [.665, .605, .050, .050],
    yuzgec: [[.52, .48, .54, .32, .15, 0], [.72, .60, .86, .62, .12, 1.4], [.64, .66, .66, .80, .06, 2.4], [.50, .68, .53, .78, .08, 3.4], [.40, .58, .63, .60, .055, 4.3]] },
  { f: [INAT + "426926482/medium.jpg", "Eleftherios Katsillis", "CC BY 4.0", "4945918670"],
    balik: ["39,54 36,51.8 27.3,52.5 26.7,50.5 30,48.3 33,48 36,49.7 44,49.3 47,43 52,41 56,40.5 58,39.5 62,39.5 66,42 67,36.5 70,41 72,43.5 75,45 77,49 77.5,53 75,55 76,58 74.5,60 72,57 70.5,59.5 68.5,59 66,60 64,62 66,66 67,70 66.8,74 64,79.5 62.5,79 60,82.5 58,83 56,85 54,85.5 53,84 52,88.5 49,88.5 51.5,83.7 54.3,81 55.2,76 56,71 55,71 52,76 49,80 45.5,81.5 44,78.5 42,75.5 41.5,77 39,80 40,76.5 41.5,74.5 39.5,73.5 36,74.5 33,76 33.5,72 36,70 36.5,68 28,67 24.5,68 26,65 28,64.5 27.3,60 23,60.5 22.5,58.5 28,58 25,56 30,55.5 33,53.8",
      "28,57 25,56 21,52 17,49.5 13,51 10,56 9,62 9,69 12,73.5 17,74 22,73.5 26,69 28,65",
      "33.5,67 36.5,68 36,70 33.5,72 33,76 39.5,73.7 38,77 34,80.3 30,80 27.5,77 27,72 29,68",
      "25,56 26,51 38,50 39.5,54 33,54.5", "41,74 43.5,75.5 41.5,78 40,79.5", "54.8,70 56,70 55.8,78 54.3,81 53.9,79 54.4,74",
      "45,50 41,47 36,42.5 30,40 25.5,42 26,47 28,49",
      "31,29.8 33,32 40,40 46,47 44,48.5 38,41 31.3,33",
      "38,41.8 46,47 44.5,49.5",
      "31.4,27.3 34,29.5 40,36 48,44 46,46 39,38 33,30.5",
      "33.5,25 36,27.5 42,34 49,43 47,44.5 40.5,36 35,29",
      "36.6,23.2 40,26 43,31.5 50,41.5 48,43 41.5,33 38,26.5",
      "39.3,21.8 41.5,23.5 46,31 52.5,41 50,42.5 44,32 40,24",
      "42.3,20.5 45,24.5 48,30.5 54.5,41 52,42 46.5,32 43.5,24",
      "47.1,19.8 49.3,24 52,31 56.5,41 54,42 50,31 48.3,25.5",
      "53.5,18 55.3,22.5 56.5,22 57.5,25 58,31 59.3,41 56,41 56.3,35 54.7,27",
      "60.5,20 61.5,18.8 62.7,20 62.8,30 62.2,41 60,41 60.7,33 60,24",
      "64,19 66,14.5 68,15 68,18 66.5,21.8 65,22 64,28 64.5,26.5 66.5,27.5 66,32 62.8,41 61.5,41 62.5,32 63,24"],
    sabit: [.300, .615, .040, .035],
    yuzgec: [[.50, .42, .47, .20, .20, 0], [.28, .60, .10, .60, .11, 1.5], [.60, .55, .35, .72, .11, 2.6], [.62, .62, .55, .88, .09, 3.5]],
    ust: { balik: ["26.7,50.5 28,49.2 32,48.2 33.5,48.6 36,49.5 42,49.7 46,50.6 52,52.3 57,53.8 57,54.6 50,53.3 44,52.1 38,51.3 32,51 29,51.6 27.3,52.5"], yuzgec: [.58, .542, .27, .505, .06, 5] } },
  { f: [INAT + "595005863/medium.jpg", "nbasargin", "CC BY 4.0", "5908962389"],
    balik: ["0,0 92,0 88,15 92,17 96,21 97.5,27 97.5,28 100,25.5 100,36 90,37.7 91,39.5 94,45.5 90,46.8 100,43.5 100,62.7 82,64.5 88,69.5 97.8,74.5 91,76.7 86.5,75 87,81 86.5,85 91,86.5 94,88 88,89 83,87.5 78,85 80,87 74,85.5 71.5,84.5 76,90.5 83.5,94.5 79,95.5 72,91.5 67,84.5 69,92 73,97 69,97 63,91.5 60.5,88 62,92 64.5,96 60.5,94.5 56.5,89.5 57.5,93 54,90.5 52,87 48.5,83.5 47.3,78 47.5,71 44,68.5 37,71 36,76 34,72 29.5,73 21,82 20,77 22,73 15,71 11,75 12,70 14,60 15,55 19,58 20,50 27,47 19,38.5 12,37.5 8.3,34.5 13,31.5 2.5,16 0,13"],
    sabit: [.860, .270, .040, .050],
    yuzgec: [[.32, .40, .05, .12, .13, 0], [.52, .28, .46, .05, .18, 1.2], [.50, .55, .98, .42, .13, 2.3], [.50, .66, .75, .92, .15, 3.4]] },
  { f: [INAT + "238341167/medium.jpg", "shahar chaikin", "CC BY 4.0", "4014931645"],
    balik: ["39,47 41,45.5 47,42 72,43 75,45.5 81,41.5 82.5,50 76,53 72,59 73,67.5 66,64.5 60,65 48,66 44,63 33,66 32,59 35,53 30,45 36,50",
      "79.5,43 81.5,36 85.5,26 90,24 94,30 99,33 99,53 94,55 88,54 82,50.5",
      "82,50.5 87,54 87.5,60 84,63 81,67.5 76,66.5 72,65 68,62 73,56",
      "3.5,50 6,49.8 10,52.5 18,54 28,57 36,61.5 45,62 45,64 34,62 26,59.5 14,57.5 5.5,55.5 2.8,51",
      "4,62 7,62 10,64.5 16,62 20,63.8 32,65 44,64 44,66 34,68 20,70.8 11,70 6,67.7 3.2,63",
      "28,75.5 30,70 34,66.5 40,68 45,66 42,70.7 40,71.7 36,71.7 31,74.8",
      "47,66 57,63 60,64.5 66,65.5 62,69 70,69 71.8,73 71,77 70.8,80.5 68.5,83.3 64,83.5 60,82.5 54,77.5 48,70 48.5,73 46,74.5 43,73.5 42,71",
      "43,62 47,62 47,68 43,68", "63,65 70,65 70,69 63,69", "71,44.5 80,42 80,38 78,37",
      "44.5,74 43,75 40,83 40,92 43.5,90 47,77 48,83 51,89.5 53,90 52,85 51,81 50,76 47.5,73",
      "31,11 32.5,8 33.7,11 35,17 39,22 41,29 47,43 43,44 38,31 35,27 32.6,22 30.8,15",
      "33,26.8 36,27.5 40,35 44,44 42,46 37,35",
      "33,38 36,38 42,46 40,47.5 35,42",
      "43,20 45,21 46.5,27 48,37 50,42 47,42 45.5,30",
      "46.5,22 48,11 50.5,4 53.8,1.5 52,9 52.2,20 52,32 51,42 48,42 46.5,32",
      "57.5,13.5 58.7,16 57.5,25 55,38 56,42 52,42 54,33 56.3,24",
      "61,13 64.5,9.3 67,9 66,12 64,18 62.5,26 60.5,35 60,43 54,43 56.5,30 58.5,20",
      "66,16 66.8,22 65,27 62,35 60,42 62,30 64.5,19",
      "61,41 62,31 65.5,26.5 72,24.3 77,24.8 75.5,29 78.5,33 76.5,35 79,38.3 77,41 73.5,44.5 62,43"],
    sabit: [.800, .450, .040, .060],
    yuzgec: [[.45, .60, .04, .58, .10, 0], [.52, .42, .50, .05, .20, 1.3], [.82, .45, .97, .42, .13, 2.2], [.50, .65, .56, .90, .12, 3.3]] },
];
/* Hiç aslan balığı kaydı olmayan yerlerde balık değil, deniz dibi görünür (hepsi Yunanistan kıyılarında çekildi). */
// balik0–4.png ve imlec0–4.png: haritaya konan balıklar; TEMSILI'deki aynı sıradaki fotoğraftan kesildi, arka planı çıkarıldı.
const MANZARA = [
  { f: [INAT + "222258733/large.jpeg", "Sarah Faulwetter", "CC BY 4.0", "3892468945"], ne: "yumuşak mercanlar (Eunicella)" },
  { f: [INAT + "737551629/large.jpg", "Chris Taklis", "CC BY 4.0", "6552860735"], ne: "deniz çayırı (Posidonia oceanica)" },
  { f: [INAT + "509800606/large.jpg", "Chris Taklis", "CC BY 4.0", "5167145928"], ne: "taş mercan (Cladocora caespitosa)" },
  { f: [INAT + "465339436/large.jpg", "Falk Viczian Solarboot-Projekte gGmbH", "CC BY 4.0", "5063233190"], ne: "kumda deniz çayırı (Cymodocea nodosa)" },
  { f: [INAT + "328501507/large.jpeg", "Sarah Faulwetter", "CC BY 4.0", "4430641901"], ne: "yumuşak mercan (Eunicella)" },
  { f: [INAT + "684786284/large.jpg", "Vasileia Sef", "CC BY 4.0", "6907570799"], ne: "deniz çayırı (Posidonia oceanica)" },
  { f: [INAT + "297992638/large.jpeg", "Chris Taklis", "CC BY 4.0", "4153934614"], ne: "mercan akrabası sarı polipler (Parazoanthus axinellae)" },
  { f: [INAT + "454295433/large.jpg", "Falk Viczian Solarboot-Projekte gGmbH", "CC BY 4.0", "4993974369"], ne: "deniz çayırı (Cymodocea nodosa)" },
];
/* Aynı yer hep aynı fotoğrafı gösterir, komşu yerler farklı. */
const yereGore = (liste, la, lo) => liste[Math.abs(Math.round(la * 100) * 7 + Math.round(lo * 100) * 3) % liste.length];
const temsiliSec = (la, lo) => yereGore(TEMSILI, la, lo);

const canli = (() => {
  const GENLIK = 0.0075, SURE = 8; // uçtaki en büyük kayma (fotoğraf enine oranla) ve bir salınımın saniyesi
  const KOSE = "attribute vec2 p;varying vec2 u;void main(){u=vec2(p.x,1.-p.y);gl_Position=vec4(p*2.-1.,0.,1.);}";
  const BOYA = `precision highp float;varying vec2 u;uniform sampler2D r,y,p;uniform float z,o;uniform vec4 a[5];uniform vec2 b[5];uniform vec4 s0,a6;uniform vec2 b6;
    vec2 it(vec2 q,vec4 a,vec2 b){
      vec2 c=vec2(a.x,a.y*o),e=vec2(a.z,a.w*o)-c;float l=length(e);e/=l;vec2 n=vec2(-e.y,e.x),d=q-c;
      float t=dot(d,e)/l,s=abs(dot(d,n))/b.x;
      float w=clamp(t,0.,1.);w*=w;w*=1.-smoothstep(1.05,1.45,t);w*=1.-smoothstep(.55,1.25,s);
      return (n+e*.2)*w*(sin(z-b.y-t*1.3)+.3*sin(z*1.7-b.y*2.-t*2.));
    }
    void main(){vec2 q=vec2(u.x,u.y*o),k=vec2(0.);
      for(int i=0;i<5;i++)k+=it(q,a[i],b[i]);
      k*=smoothstep(1.,2.2,length((q-vec2(s0.x,s0.y*o))/s0.zw));
      k*=${GENLIK};vec2 v=vec2(q.x-k.x,(q.y-k.y)/o);
      gl_FragColor=vec4(texture2D(y,u).rgb+texture2D(r,v).rgb-texture2D(y,v).rgb,1.);
      k=it(q,a6,b6)*${GENLIK};v=vec2(q.x-k.x,(q.y-k.y)/o);
      gl_FragColor.rgb+=texture2D(p,v).rgb-texture2D(r,v).rgb;}`;
  /* Balıksız arka plan: balığın yeri çevresindeki renklerle doldurulur (fotoğraf yarıya yarıya küçültülüp geri büyütülerek).
     Aynı yolla, gövdenin önündeki yüzgeç de altındaki gövdeden ayrılır (ust).
     Ekrana "arka plan + kaydırılmış (fotoğraf - arka plan)" çizilir; böylece arka plan yerinde kalır, yalnız balık oynar. */
  const yeniTuval = (w, h) => { const c = document.createElement("canvas"); c.width = w; c.height = h; return c; };
  function arkaPlan(im, balik) {
    const w = im.naturalWidth, h = im.naturalHeight, kat = [yeniTuval(w, h)];
    let c = kat[0].getContext("2d");
    c.drawImage(im, 0, 0);
    c.globalCompositeOperation = "destination-out"; c.lineWidth = w / 110; c.lineJoin = "round";
    for (const b of balik) {
      c.beginPath();
      for (const n of b.split(" ")) { const [x, y] = n.split(","); c.lineTo(x * w / 100, y * h / 100); }
      c.closePath(); c.fill(); c.stroke();
    }
    for (let t = kat[0]; Math.max(t.width, t.height) > 2; t = kat[kat.length - 1]) {
      const k = yeniTuval(Math.ceil(t.width / 2), Math.ceil(t.height / 2));
      k.getContext("2d").drawImage(t, 0, 0, k.width, k.height); kat.push(k);
    }
    let alt = kat.pop();
    for (let i = 0; i < 30; i++) alt.getContext("2d").drawImage(alt, 0, 0); // en küçük kat tam dolu olsun
    while (kat.length) {
      const ust = kat.pop(), k = yeniTuval(ust.width, ust.height);
      c = k.getContext("2d"); c.drawImage(alt, 0, 0, k.width, k.height); c.drawImage(ust, 0, 0); alt = k;
    }
    return alt;
  }
  let tuval, gl, yer, kare = 0, nobet = 0;
  function kur() {
    tuval = document.getElementById("canli");
    gl = tuval.getContext("webgl", { alpha: false });
    if (!gl) return false;
    const pr = gl.createProgram();
    for (const [tur, kod] of [[gl.VERTEX_SHADER, KOSE], [gl.FRAGMENT_SHADER, BOYA]]) {
      const s = gl.createShader(tur);
      gl.shaderSource(s, kod); gl.compileShader(s); gl.attachShader(pr, s);
    }
    gl.linkProgram(pr);
    if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) { gl = null; return false; }
    gl.useProgram(pr);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW);
    const p = gl.getAttribLocation(pr, "p");
    gl.enableVertexAttribArray(p); gl.vertexAttribPointer(p, 2, gl.FLOAT, false, 0, 0);
    for (const b of [gl.TEXTURE2, gl.TEXTURE1, gl.TEXTURE0]) {
      gl.activeTexture(b);
      gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
      for (const [ad, d] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, ad, d);
    }
    yer = Object.fromEntries(["z", "o", "a", "b", "s0", "a6", "b6"].map((x) => [x, gl.getUniformLocation(pr, x)]));
    gl.uniform1i(gl.getUniformLocation(pr, "y"), 1); gl.uniform1i(gl.getUniformLocation(pr, "p"), 2);
    return true;
  }
  function dur() { nobet++; cancelAnimationFrame(kare); document.getElementById("canli").hidden = true; }
  /* Olmazsa (WebGL yok, fotoğraf gelmedi) alttaki durağan fotoğraf görünmeye devam eder. */
  function basla(t, hazir) {
    dur();
    if (!gl && !kur()) return;
    const no = nobet, im = new Image();
    im.crossOrigin = "anonymous";
    im.onload = () => {
      if (no !== nobet) return;
      tuval.width = im.naturalWidth; tuval.height = im.naturalHeight;
      gl.viewport(0, 0, tuval.width, tuval.height);
      const alt = t.ust ? arkaPlan(im, t.ust.balik) : im; // ayrı katmandaki yüzgeç çıkarılmış fotoğraf
      for (const [b, g] of [[gl.TEXTURE2, im], [gl.TEXTURE1, arkaPlan(im, t.balik)], [gl.TEXTURE0, alt]]) {
        gl.activeTexture(b); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, g);
      }
      gl.uniform1f(yer.o, tuval.height / tuval.width);
      const y5 = [...t.yuzgec, BOS_YUZGEC].slice(0, 5);
      gl.uniform4fv(yer.a, y5.flatMap((y) => y.slice(0, 4)));
      const u6 = t.ust ? t.ust.yuzgec : BOS_YUZGEC;
      gl.uniform4fv(yer.a6, u6.slice(0, 4)); gl.uniform2fv(yer.b6, u6.slice(4));
      gl.uniform4fv(yer.s0, t.sabit);
      gl.uniform2fv(yer.b, y5.flatMap((y) => y.slice(4)));
      let once = -1e9;
      const ciz = (ms) => {
        if (no !== nobet) return;
        kare = requestAnimationFrame(ciz);
        if (ms - once < 32) return; // saniyede 30 kare yeter
        once = ms;
        gl.uniform1f(yer.z, (ms / 1000) * 2 * Math.PI / SURE);
        gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
        tuval.hidden = false;
      };
      kare = requestAnimationFrame(ciz);
      hazir();
    };
    im.src = t.f[0].replace("/medium.", "/large.");
  }
  return { basla, dur };
})();
