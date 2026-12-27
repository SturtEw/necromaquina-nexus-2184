    // ---------- k41 (1.18.0/1.18.1): Renderizador WebGL experimental — etapa 1: imagens da passada principal em lote na GPU ----------
    // Camadas (de baixo para cima): canvas 2D do jogo (fundo + chão + sombras) → canvas WebGL (todas as imagens dos prédios,
    // muralhas, unidades, cenário pronto e brilhos, na ordem de profundidade) → canvas 2D de cima (linhas, formas, barras de vida,
    // seleção e o resto da passada). Desligado por padrão: Configurações › Gráficos › Renderizador, ou chave "gl" do teste A/B.
    var NMG = { on: false, ok: null, err: '', gl: null, cv: null, ov: null, octx: null, real: null, act: false, clip: 0,
      tex: new Map(), texN: 0, q: 0, curTex: null, curBl: -1, upF: 0, ups: 0, bad: 0, fb: 0, lq: 0, ld: 0, lfb: 0, quads: 0, draws: 0, sweepAt: 0, w: 0, h: 0 };
    NMG.on = true; try { NMG.on = localStorage.getItem('nm_webgl') !== '0'; } catch (e) { }   // 1.18.3: WebGL é o padrão
    function nmGlWant() { return (NMG.on || !!(window.NMAB && NMAB.gl)) && NMG.ok !== false; }
    function nmGlToggle(v) {
      NMG.on = !!v; try { localStorage.setItem('nm_webgl', v ? '1' : '0'); } catch (e) { }
      if (!v) nmGHide();
      try { renderGfxModal(); } catch (e) { }
      try { showToast(v ? '🧪 WebGL experimental ligado' : 'Canvas 2D (padrão) ligado', '#00E5FF'); } catch (e) { }
    }
    window.nmGlToggle = nmGlToggle;
    function nmGHide() { if (NMG.cv) NMG.cv.style.display = 'none'; if (NMG.ov) NMG.ov.style.display = 'none'; }
    const NMG_MAXQ = 16000, NMG_AS = 2048, NMG_SMALL = 256;
    // 1.18.2: atlas único na GPU para imagens até 256 px (brilhos, pontos, bitmaps avulsos) → menos lotes e texturas
    function nmGAtlasReset() {
      const gl = NMG.gl;
      if (!NMG.at) { NMG.at = { tex: gl.createTexture(), x: 2, y: 2, rowH: 0, n: 0, resets: 0 };
        gl.bindTexture(gl.TEXTURE_2D, NMG.at.tex);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      } else { NMG.at.resets++; NMG.tex.forEach((T, k) => { if (T.at) { NMG.tex.delete(k); NMG.texN--; } }); }
      gl.bindTexture(gl.TEXTURE_2D, NMG.at.tex);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, NMG_AS, NMG_AS, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);   // zera (bordas transparentes)
      Object.assign(NMG.at, { x: 2, y: 2, rowH: 0, n: 0 }); NMG.atFull = false;
    }
    function nmGAtlasAlloc(w, h) {
      const A = NMG.at;
      if (A.x + w + 2 > NMG_AS) { A.x = 2; A.y += A.rowH + 2; A.rowH = 0; }
      if (A.y + h + 2 > NMG_AS) return null;
      const r = [A.x, A.y]; A.x += w + 2; if (h > A.rowH) A.rowH = h; A.n++;
      return r;
    }
    function nmGInit() {
      if (NMG.ok !== null) return NMG.ok;
      try {
        const P = CanvasRenderingContext2D.prototype;
        const mk = () => { const c = document.createElement('canvas'); c.style.cssText = 'position:fixed;left:0;top:0;pointer-events:none;z-index:0;display:none'; return c; };
        const cv = mk(), ov = mk(); canvas.after(cv); cv.after(ov);
        const gl = cv.getContext('webgl2', { alpha: true, premultipliedAlpha: true, antialias: false, depth: false, stencil: false, preserveDrawingBuffer: false, powerPreference: 'high-performance' });
        if (!gl) throw new Error('sem WebGL 2');
        const sh = (t, src) => { const o = gl.createShader(t); gl.shaderSource(o, src); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); return o; };
        const pr = gl.createProgram();
        gl.attachShader(pr, sh(gl.VERTEX_SHADER, `#version 300 es
          layout(location=0) in vec2 p; layout(location=1) in vec2 t; layout(location=2) in float a; layout(location=3) in float ti;
          uniform vec2 res; out vec2 vt; out float va; flat out int vi;
          void main(){ vt=t; va=a; vi=int(ti+0.5); gl_Position=vec4(p.x/res.x*2.0-1.0, 1.0-p.y/res.y*2.0, 0.0, 1.0); }`));
        gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, `#version 300 es
          precision mediump float; in vec2 vt; in float va; flat in int vi; out vec4 o;
          uniform sampler2D t0, t1, t2, t3, t4, t5, t6, t7;
          void main(){
            vec4 c;
            if (vi < 4) { if (vi < 2) c = vi == 0 ? texture(t0, vt) : texture(t1, vt); else c = vi == 2 ? texture(t2, vt) : texture(t3, vt); }
            else { if (vi < 6) c = vi == 4 ? texture(t4, vt) : texture(t5, vt); else c = vi == 6 ? texture(t6, vt) : texture(t7, vt); }
            c *= abs(va);
            if (va < 0.0) c.a = 0.0;   // aditivo ('lighter') com a mesma mistura: cor soma, alfa não cobre
            o = c;
          }`));
        gl.linkProgram(pr); if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(pr));
        gl.useProgram(pr); NMG.uRes = gl.getUniformLocation(pr, 'res');
        for (let i = 0; i < 8; i++) gl.uniform1i(gl.getUniformLocation(pr, 't' + i), i);
        const vao = gl.createVertexArray(); gl.bindVertexArray(vao);
        NMG.vb = new Float32Array(NMG_MAXQ * 4 * 6);
        const vbo = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, vbo); gl.bufferData(gl.ARRAY_BUFFER, NMG.vb.byteLength, gl.DYNAMIC_DRAW);
        gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 24, 0);
        gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 2, gl.FLOAT, false, 24, 8);
        gl.enableVertexAttribArray(2); gl.vertexAttribPointer(2, 1, gl.FLOAT, false, 24, 16);
        gl.enableVertexAttribArray(3); gl.vertexAttribPointer(3, 1, gl.FLOAT, false, 24, 20);
        gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
        const ib = new Uint16Array(NMG_MAXQ * 6);
        for (let i = 0, v = 0; i < ib.length; i += 6, v += 4) { ib[i] = v; ib[i + 1] = v + 1; ib[i + 2] = v + 2; ib[i + 3] = v + 1; ib[i + 4] = v + 3; ib[i + 5] = v + 2; }
        gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, ib, gl.STATIC_DRAW);
        gl.enable(gl.BLEND); gl.disable(gl.DEPTH_TEST);
        gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
        cv.addEventListener('webglcontextlost', e => { e.preventDefault(); NMG.ok = false; NMG.err = 'contexto WebGL perdido'; nmGHide(); });
        NMG.maxTex = gl.getParameter(gl.MAX_TEXTURE_SIZE);
        const ext = gl.getExtension('WEBGL_debug_renderer_info'); NMG.gpu = ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : '';
        // camada 2D de cima: diz ser o canvas do jogo (os caches checam ctx.canvas === canvas) e acompanha a matriz atual
        const o = ov.getContext('2d'); Object.defineProperty(o, 'canvas', { value: canvas });
        const M = NMG.m = [1, 0, 0, 1, 0, 0], S = NMG.st = [];
        o.save = function () { S.push(M[0], M[1], M[2], M[3], M[4], M[5], NMG.clip); return P.save.call(this); };
        o.restore = function () { if (S.length >= 7) { NMG.clip = S.pop(); for (let i = 5; i >= 0; i--) M[i] = S.pop(); } return P.restore.call(this); };
        o.setTransform = function (a, b, c, d, e, f) {
          if (a && typeof a === 'object') { M[0] = a.a; M[1] = a.b; M[2] = a.c; M[3] = a.d; M[4] = a.e; M[5] = a.f; }
          else { M[0] = a; M[1] = b; M[2] = c; M[3] = d; M[4] = e; M[5] = f; }
          return P.setTransform.apply(this, arguments);
        };
        o.resetTransform = function () { M[0] = 1; M[1] = 0; M[2] = 0; M[3] = 1; M[4] = 0; M[5] = 0; return P.resetTransform.call(this); };
        o.transform = function (a, b, c, d, e, f) {
          const m0 = M[0], m1 = M[1], m2 = M[2], m3 = M[3];
          M[0] = m0 * a + m2 * b; M[1] = m1 * a + m3 * b; M[2] = m0 * c + m2 * d; M[3] = m1 * c + m3 * d; M[4] += m0 * e + m2 * f; M[5] += m1 * e + m3 * f;
          return P.transform.call(this, a, b, c, d, e, f);
        };
        o.translate = function (x, y) { M[4] += M[0] * x + M[2] * y; M[5] += M[1] * x + M[3] * y; return P.translate.call(this, x, y); };
        o.scale = function (x, y) { M[0] *= x; M[1] *= x; M[2] *= y; M[3] *= y; return P.scale.call(this, x, y); };
        o.rotate = function (r) {
          const c = Math.cos(r), s = Math.sin(r), m0 = M[0], m1 = M[1], m2 = M[2], m3 = M[3];
          M[0] = m0 * c + m2 * s; M[1] = m1 * c + m3 * s; M[2] = m2 * c - m0 * s; M[3] = m3 * c - m1 * s;
          return P.rotate.call(this, r);
        };
        o.clip = function () { NMG.clip = 1; return P.clip.apply(this, arguments); };
        o.drawImage = function (img, a1, a2, a3, a4, a5, a6, a7, a8) {
          if (NMG.act && nmGDraw(this, img, arguments.length, a1, a2, a3, a4, a5, a6, a7, a8)) return;
          if (NMG.act) NMG.fb++;
          return P.drawImage.apply(this, arguments);
        };
        // versão de cada canvas de origem: qualquer desenho nele pede novo envio da textura
        for (const m of ['drawImage', 'fill', 'stroke', 'fillRect', 'clearRect', 'strokeRect', 'fillText', 'strokeText', 'putImageData']) {
          const f = P[m]; P[m] = function () { const c = this.canvas; if (c) c.__nmv = (c.__nmv | 0) + 1; return f.apply(this, arguments); };
        }
        Object.assign(NMG, { gl, cv, ov, octx: o, ok: true });
      } catch (e) { NMG.ok = false; NMG.err = String(e && e.message || e).slice(0, 120); }
      return NMG.ok;
    }
    function nmGTex(img) {
      const gl = NMG.gl;
      const w = img.naturalWidth || img.width, h = img.naturalHeight || img.height;
      if (!w || !h || w > NMG.maxTex || h > NMG.maxTex) return null;
      if (typeof HTMLImageElement !== 'undefined' && img instanceof HTMLImageElement && !img.complete) return null;
      let T = NMG.tex.get(img);
      if (T && T.bad) return null;
      const ver = img.__nmv | 0;
      if (!T) {
        const small = w <= NMG_SMALL && h <= NMG_SMALL;
        T = { tex: small ? NMG.at.tex : gl.createTexture(), at: small, ox: 0, oy: 0, aw: w, ah: h, ver: -1, w: 0, h: 0, ups: 0, t0: NMZ.frames, used: 0 };
        NMG.tex.set(img, T); NMG.texN++;
      }
      if (T.at && (T.ver !== ver || T.w !== w || T.h !== h)) {
        if (T.ver !== -1 && (NMG.upA >= 24 || T.used === NMZ.frames)) return null;
        if (T.ver === -1 || T.w !== w || T.h !== h) {
          if (w > NMG_SMALL || h > NMG_SMALL) { NMG.tex.delete(img); NMG.texN--; return null; }   // cresceu: no próximo quadro vira textura própria
          const r = nmGAtlasAlloc(w, h); if (!r) { NMG.atFull = true; return null; }
          T.ox = r[0]; T.oy = r[1];
        }
        gl.bindTexture(gl.TEXTURE_2D, NMG.at.tex);
        try { gl.texSubImage2D(gl.TEXTURE_2D, 0, T.ox, T.oy, gl.RGBA, gl.UNSIGNED_BYTE, img); } catch (e) { T.bad = true; NMG.bad++; return null; }
        T.ver = ver; T.w = w; T.h = h; T.aw = T.ah = NMG_AS; T.ups++; NMG.ups++; NMG.upA++;
        if (T.ups > 40 && NMZ.frames - T.t0 < T.ups * 4) { T.bad = true; NMG.bad++; return null; }
      }
      if (!T.at && (T.ver !== ver || T.w !== w || T.h !== h)) {
        if (T.ver !== -1 && (NMG.upF >= 2 || T.used === NMZ.frames)) return null;   // limite de envios / já usada neste quadro: vai em 2D
        gl.bindTexture(gl.TEXTURE_2D, T.tex);
        try { gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img); } catch (e) { T.bad = true; NMG.bad++; return null; }
        if (T.ver === -1) { gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); }
        T.ver = ver; T.w = w; T.h = h; T.aw = w; T.ah = h; T.ups++; NMG.ups++; NMG.upF++;
        if (T.ups > 40 && NMZ.frames - T.t0 < T.ups * 4) { T.bad = true; NMG.bad++; return null; }   // muda quase todo quadro: fica no 2D
      }
      T.used = NMZ.frames;
      return T;
    }
    function nmGDraw(cx, img, n, a1, a2, a3, a4, a5, a6, a7, a8) {
      if (NMG.clip || !img) return false;
      const op = cx.globalCompositeOperation, bl = op === 'source-over' ? 0 : op === 'lighter' ? 1 : -1;
      if (bl < 0) return false;
      if (cx.filter !== 'none') return false;
      if (cx.shadowBlur > 0 && cx.shadowColor !== 'rgba(0, 0, 0, 0)') return false;
      const al = cx.globalAlpha; if (al <= 0) return true;
      const T = nmGTex(img); if (!T) return false;
      let sx = 0, sy = 0, sw = T.w, sh = T.h, dx, dy, dw, dh;
      if (n === 3) { dx = a1; dy = a2; dw = T.w; dh = T.h; }
      else if (n === 5) { dx = a1; dy = a2; dw = a3; dh = a4; }
      else if (n === 9) { sx = a1; sy = a2; sw = a3; sh = a4; dx = a5; dy = a6; dw = a7; dh = a8; }
      else return false;
      if (!(sw > 0 && sh > 0)) return false;
      if (NMG.q >= NMG_MAXQ) nmGSubmit();
      let ti = NMG.bt.indexOf(T.tex);
      if (ti < 0) { if (NMG.bt.length >= 8) nmGCut(); ti = NMG.bt.length; NMG.bt.push(T.tex); }
      const aa = bl === 1 ? -al : al;
      const M = NMG.m, u0 = (T.ox + sx) / T.aw, v0 = (T.oy + sy) / T.ah, u1 = (T.ox + sx + sw) / T.aw, v1 = (T.oy + sy + sh) / T.ah;
      const x1 = dx + dw, y1 = dy + dh, V = NMG.vb; let i = NMG.q * 24;
      V[i++] = M[0] * dx + M[2] * dy + M[4]; V[i++] = M[1] * dx + M[3] * dy + M[5]; V[i++] = u0; V[i++] = v0; V[i++] = aa; V[i++] = ti;
      V[i++] = M[0] * x1 + M[2] * dy + M[4]; V[i++] = M[1] * x1 + M[3] * dy + M[5]; V[i++] = u1; V[i++] = v0; V[i++] = aa; V[i++] = ti;
      V[i++] = M[0] * dx + M[2] * y1 + M[4]; V[i++] = M[1] * dx + M[3] * y1 + M[5]; V[i++] = u0; V[i++] = v1; V[i++] = aa; V[i++] = ti;
      V[i++] = M[0] * x1 + M[2] * y1 + M[4]; V[i++] = M[1] * x1 + M[3] * y1 + M[5]; V[i++] = u1; V[i++] = v1; V[i++] = aa; V[i++] = ti;
      NMG.q++;
      return true;
    }
    // 1.18.1: um único envio de vértices por quadro (antes: 1 por lote → o driver do celular parava a GPU a cada lote)
    const NMG_B = [];
    NMG.bt = [];
    function nmGCut() { if (NMG.q > NMG.bs && NMG.bt.length) NMG_B.push(NMG.bs, NMG.q - NMG.bs, NMG.bt.slice()); NMG.bs = NMG.q; NMG.bt.length = 0; }
    function nmGSubmit() {
      nmGCut();
      if (NMG.q) {
        const gl = NMG.gl;
        gl.bufferData(gl.ARRAY_BUFFER, NMG.vb.subarray(0, NMG.q * 24), gl.STREAM_DRAW);   // buffer novo do tamanho exato (sem esperar o anterior)
        for (let i = 0; i < NMG_B.length; i += 3) {
          const ts = NMG_B[i + 2];
          for (let u = 0; u < ts.length; u++) { gl.activeTexture(gl.TEXTURE0 + u); gl.bindTexture(gl.TEXTURE_2D, ts[u]); }
          gl.drawElements(gl.TRIANGLES, NMG_B[i + 1] * 6, gl.UNSIGNED_SHORT, NMG_B[i] * 12);
          NMG.draws++;
        }
        gl.activeTexture(gl.TEXTURE0);
        NMG.quads += NMG.q;
      }
      NMG_B.length = 0; NMG.q = 0; NMG.bs = 0; NMG.bt.length = 0; NMG.curTex = null; NMG.curBl = -1;
    }
    function nmGFlush() { nmGSubmit(); }
    // início da passada principal (lista por profundidade): troca o ctx para a camada de cima e liga o lote
    function nmGBegin() {
      if (!nmGlWant() || NMG.act) return false;
      if (!nmGInit()) return false;
      if (NMB.propsBaked) nmInvalidateBake();   // 1.18.3: no WebGL o cenário parado é desenhado ao vivo (não fica assado no chão)
      const gl = NMG.gl, W = canvas.width, H = canvas.height;
      if (NMG.w !== W || NMG.h !== H || NMG.cv.style.display === 'none') {
        NMG.w = W; NMG.h = H;
        for (const c of [NMG.cv, NMG.ov]) { c.width = W; c.height = H; c.style.width = canvas.style.width; c.style.height = canvas.style.height; c.style.display = 'block'; }
        const r = canvas.getBoundingClientRect(); for (const c of [NMG.cv, NMG.ov]) { c.style.left = r.left + 'px'; c.style.top = r.top + 'px'; }
      }
      if (!NMG.at || NMG.atFull) nmGAtlasReset();
      gl.viewport(0, 0, W, H); gl.uniform2f(NMG.uRes, W, H); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
      const o = NMG.octx, P = CanvasRenderingContext2D.prototype;
      P.setTransform.call(o, 1, 0, 0, 1, 0, 0); P.clearRect.call(o, 0, 0, W, H);
      NMG.st.length = 0; NMG.clip = 0;
      o.globalAlpha = 1; o.globalCompositeOperation = 'source-over'; o.filter = 'none'; o.shadowBlur = 0;
      o.imageSmoothingEnabled = ctx.imageSmoothingEnabled;
      o.setTransform(ctx.getTransform());
      NMG.real = ctx; ctx = o; NMG.act = true; NMG.upF = 0; NMG.fb = 0; NMG.quads = 0; NMG.draws = 0; NMG.curTex = null; NMG.curBl = -1; NMG.q = 0; NMG.bs = 0; NMG_B.length = 0; NMG.bt.length = 0; NMG.upA = 0;
      return true;
    }
    // fim da passada principal: envia o lote; o resto do quadro continua na camada de cima
    function nmGEnd() {
      if (!NMG.act) return;
      nmGSubmit(); NMG.act = false;
      NMG.lq = NMG.quads; NMG.ld = NMG.draws; NMG.lfb = NMG.fb;
      if (NMZ.frames - NMG.sweepAt > 300) {      // texturas sem uso há ~10 s: libera
        NMG.sweepAt = NMZ.frames;
        NMG.tex.forEach((T, k) => { if (NMZ.frames - T.used > 600) { if (!T.at) NMG.gl.deleteTexture(T.tex); NMG.tex.delete(k); NMG.texN--; } });
      }
    }
    function nmGFinish() { if (NMG.act) nmGEnd(); if (NMG.real && ctx === NMG.octx) ctx = NMG.real; }
    { const _r41 = render; render = function () {
        if (!nmGlWant() && NMG.cv && NMG.cv.style.display !== 'none') nmGHide();
        try { return _r41.apply(this, arguments); } finally { nmGFinish(); }
      }; }
    try { NMAB_L.push(['gl', '🧪 Renderizador WebGL experimental (liga)']); } catch (e) { }
    { const _pr41 = window.nmPerfReport; window.nmPerfReport = function () {
        const r = _pr41.apply(this, arguments);
        try {
          r.webgl = NMG.ok === false ? 'indisponível: ' + NMG.err : !nmGlWant() ? 'desligado' :
            `ligado • ${NMG.lq} imagens em ${NMG.ld} lotes/quadro • ${NMG.lfb} em 2D • ${NMG.texN} imagens (${NMG.at ? NMG.at.n : 0} no atlas, ${NMG.at ? NMG.at.resets : 0} reinícios) • ${NMG.ups} envios • ${NMG.bad} fora`;
        } catch (e) { }
        return r;
      }; }
    window.NMG = NMG;
