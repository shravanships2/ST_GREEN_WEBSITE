
  /* ---------------- the steel test ----------------
     What the finger draws on one plate is cut into both. Then time runs: rain falls, the light of the days goes by, the scratch in the
     Pre-GI plate rusts and runs down, the one in the ZAM plate closes. The plates are pictures of the two steels; the scratch, the rust
     and the healing are worked out on the graphics chip. With nobody touching it, it shows itself in a loop. */
  (function () {
    var sec = el('try'), box = el('tryPlates'), cv = el('tryCv'), rc = el('tryRain'), tip = el('tryTip'), names = el('tryNames'); if (!sec) return;
    var gl = null; try { gl = cv.getContext('webgl', { alpha: true, antialias: false, premultipliedAlpha: true }); } catch (e) {}
    if (!gl || !window.IntersectionObserver) { sec.hidden = true; return; }
    var VS = 'attribute vec2 p;varying vec2 v;void main(){v=vec2(p.x*.5+.5,.5-p.y*.5);gl_Position=vec4(p,0.,1.);}';
    var FS = '#ifdef GL_FRAGMENT_PRECISION_HIGH\nprecision highp float;\n#else\nprecision mediump float;\n#endif\n' +
      'varying vec2 v;uniform sampler2D P,R,D,A;uniform float age,zam,wet,lit,wipe,rad,pr;uniform vec2 px,size;' +
      'void main(){float asp=size.x/size.y;vec3 c=texture2D(P,v).rgb;float on=1.-smoothstep(-.02,.02,wipe-v.x);' +
      'vec2 e=px*1.1;float d0=texture2D(D,v).r;float dx=texture2D(D,v+vec2(e.x,0.)).r-texture2D(D,v-vec2(e.x,0.)).r;float dy=texture2D(D,v+vec2(0.,e.y)).r-texture2D(D,v-vec2(0.,e.y)).r;' +
      'float n=texture2D(R,v*vec2(1.7,1.7/asp)).g,m=texture2D(R,v*vec2(.55,.55/asp)+.37).g;' +
      'float heal=zam*smoothstep(.16,.92,age+(n-.42)*.5),k=on*(1.-heal),s=dx*.45+dy*.89;' +
      'float gr=.45+1.05*texture2D(R,v*vec2(7.,7./asp)+.43).g;c=mix(c,c*.60+vec3(.035),d0*k*.85);c+=vec3(1.,.985,.95)*clamp(-s*gr,0.,1.)*.60*k;c*=1.-clamp(s*gr,0.,1.)*.60*k;' +      // the cut: its lower lip catches the light, its upper lip lies in shadow
      'float fl=zam*on*d0*smoothstep(.08,.42,age)*(1.-smoothstep(.70,1.05,age+(n-.4)*.3));c=mix(c,vec3(.78,.81,.82)*(.88+.3*n),fl*.55);c*=1.-zam*on*d0*heal*.035;' +      // the skin that closes over it
      'if(zam<.5){vec4 a=texture2D(A,v);float t=age*1.1,has=step(.02,a.g);' +
      'float n2=texture2D(R,v*vec2(3.3,3.3/asp)+.19).g,m2=texture2D(R,v*vec2(1.15,1.15/asp)+.61).g;' +       // rust: blooms here and there along the cut, ragged, never an even band
      'float far=t-(1.-a.g)+(m2-.42)*1.9+(n2-.40)*.42-.30;' +
      'float st=smoothstep(-.62,.12,far+(m-.4)*.5)*has;c=mix(c,c*vec3(.95,.70,.46),st*.66*on);' +
      'float dr=smoothstep(0.,.14,t-(1.-a.b))*smoothstep(.02,.10,a.b)*a.a;c=mix(c,c*vec3(.86,.47,.22)*(.72+.7*n2),clamp(dr*1.1,0.,1.)*.88*on);' +
      'float r=max(smoothstep(0.,.20,far)*has,smoothstep(.10,.34,t+(n2-.4)*.4)*smoothstep(.2,.6,d0));' +
      'vec3 tx=texture2D(R,v*vec2(3.3,3.3/asp)+.19).rgb;float old=smoothstep(.10,.80,far);' +                 // young rust is orange, old rust is brown
      'vec3 ru=mix(vec3(.560,.305,.135),vec3(.300,.160,.090),old)*(.50+1.15*tx.r);ru*=1.-.42*d0;' +
      'c*=1.-.20*smoothstep(-.16,.02,far)*has*(1.-r)*on;c=mix(c,ru,clamp(r,0.,1.)*.96*on);}' +
      'c*=mix(vec3(1.),vec3(.66,.71,.76),wet);c*=lit;c+=vec3(1.,.96,.86)*exp(-pow((v.x-wipe)/.045,2.))*.42*step(.002,wipe)*step(wipe,.998);' +
      'vec2 q=abs((v-.5)*size)-(size*.5-rad);float sd=length(max(q,0.))+min(max(q.x,q.y),0.)-rad;float al=1.-smoothstep(-1.,.4,sd);' +
      'float ed=smoothstep(-3.2*pr,-.8*pr,sd),up=(q.x>0.&&q.y>0.?q.y/max(length(q),.001):step(q.x,q.y))*sign(.5-v.y);c=mix(c,c*(1.+.20*up)+.02*max(up,0.),ed*.85);gl_FragColor=vec4(clamp(c,0.,1.)*al,al);}';
    function sh(t, s) { var o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); return o; }
    var pr, U = {}, tx = {}, MW = 512, MH = 640, AW = 256, AH = 320, ready = 0, near = false, on = false;
    function tex(name, unit, wrap) { var t = tx[name] = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, t); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, wrap || gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, wrap || gl.CLAMP_TO_EDGE); return t; }
    function setup() {
      pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr); gl.useProgram(pr);
      var b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW); var l = gl.getAttribLocation(pr, 'p'); gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, 2, gl.FLOAT, false, 0, 0);
      ['P', 'R', 'D', 'A', 'age', 'zam', 'wet', 'lit', 'wipe', 'rad', 'pr', 'px', 'size'].forEach(function (n) { U[n] = gl.getUniformLocation(pr, n); });
      gl.uniform1i(U.P, 0); gl.uniform1i(U.R, 2); gl.uniform1i(U.D, 3); gl.uniform1i(U.A, 4); gl.uniform2f(U.px, 1 / MW, 1 / MH);
      tex('pregi', 0); tex('zam', 0); tex('rust', 2, gl.REPEAT); tex('depth', 3); tex('time', 4);
    }
    try { setup(); } catch (e) { sec.hidden = true; return; }
    cv.addEventListener('webglcontextlost', function (e) { e.preventDefault(); ready = 0; });
    cv.addEventListener('webglcontextrestored', function () { setup(); fetchAll(); });
    function pic(src, name, unit) { var im = new Image(); im.decoding = 'async'; im.onload = function () { try { gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, tx[name]); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, im); } catch (e) { sec.hidden = true; return; } if (++ready === 3) { sec.classList.add('is-ready'); draw(); wake(); } }; im.src = src; }
    function fetchAll() { pic('img/steel-pregi.webp', 'pregi', 0); pic('img/steel-zam.webp', 'zam', 0); pic('img/rust.webp', 'rust', 2); }

    // the cut: drawn on a small canvas that the plates read as depth; pts keeps its path for the rust that runs down from it
    var mk = document.createElement('canvas'), mc = mk.getContext('2d', { willReadFrequently: true }), pts = [], dirty = true; mk.width = MW; mk.height = MH;
    function clear() { mc.globalCompositeOperation = 'source-over'; mc.globalAlpha = 1; mc.fillStyle = '#000'; mc.fillRect(0, 0, MW, MH); pts = []; dirty = true; cut = null; }
    var cut = null;
    function line(a, b, w, k, dx, dy) { mc.globalAlpha = k; mc.lineWidth = w; mc.beginPath(); mc.moveTo(a[0] + dx, a[1] + dy); mc.lineTo(b[0] + dx, b[1] + dy); mc.stroke(); }
    function to(u, v) {                           // carry the cut on to this place on the plate
      var p = [clamp(u, 0.02, 0.98) * MW, clamp(v, 0.02, 0.98) * MH]; if (!cut) { cut = { p: p, w: 0.7, s: Math.random() * 9, l: 0 }; pts.push(p); return; }
      var q = cut.p, d = Math.hypot(p[0] - q[0], p[1] - q[1]); if (d < 2) return;
      mc.globalCompositeOperation = 'lighten'; mc.lineCap = 'round'; mc.strokeStyle = '#fff';
      var n = Math.ceil(d / 3), a = q, nx = -(p[1] - q[1]) / d, ny = (p[0] - q[0]) / d;
      for (var i = 1; i <= n; i++) {
        var b = [lerp(q[0], p[0], i / n), lerp(q[1], p[1], i / n)]; cut.l += d / n;
        var w = lerp(cut.w, 2.7 - Math.min(1.1, d / 45), 0.12); cut.w = w; w *= (0.8 + 0.4 * Math.random()) * fat;
        line(a, b, w * 2, 0.26, 0, 0); line(a, b, w * 1.25, 0.72, 0, 0); line(a, b, w * 0.6, 1, 0, 0);
        if (Math.sin(cut.l * 0.021 + cut.s) > -0.2) line(a, b, fat, 0.5, nx * 5.5 * fat, ny * 5.5 * fat);      // finer lines beside the main one, as a nail or a key leaves them
        if (Math.sin(cut.l * 0.015 + cut.s * 2) > 0.25) line(a, b, 0.9 * fat, 0.38, -nx * 7.5 * fat, -ny * 7.5 * fat);
        a = b;
      }
      cut.p = p; pts.push(p); dirty = true;
    }
    function times() {                            // when the rust reaches every place: soon beside the cut, later further off; and the runs below it
      var im = mc.getImageData(0, 0, MW, MH).data, N = AW * AH, d = new Float32Array(N), o = new Uint8Array(N * 4), x, y, i, k;
      for (y = 0; y < AH; y++) for (x = 0; x < AW; x++) { i = (y * 2 * MW + x * 2) * 4; k = Math.max(im[i], im[i + 4], im[i + MW * 4], im[i + MW * 4 + 4]); d[y * AW + x] = k > 150 ? 0 : k > 90 ? 3.5 : 999; }
      for (y = 1; y < AH; y++) for (x = 1; x < AW - 1; x++) { i = y * AW + x; d[i] = Math.min(d[i], d[i - 1] + 1, d[i - AW] + 1, d[i - AW - 1] + 1.41, d[i - AW + 1] + 1.41); }
      for (y = AH - 2; y >= 0; y--) for (x = AW - 2; x > 0; x--) { i = y * AW + x; d[i] = Math.min(d[i], d[i + 1] + 1, d[i + AW] + 1, d[i + AW + 1] + 1.41, d[i + AW - 1] + 1.41); }
      for (i = 0; i < N; i++) if (d[i] < 26) o[i * 4 + 1] = 255 * (1 - (0.04 + 0.94 * Math.pow(d[i] / 26, 0.75)));
      var len = 0, next = 6 + Math.random() * 12;
      for (k = 1; k < pts.length; k++) {
        var a = pts[k - 1], b = pts[k], s = Math.hypot(b[0] - a[0], b[1] - a[1]) / 2; len += s;
        while (len > next) {
          var u = 1 - (len - next) / Math.max(s, 1e-3), X = lerp(a[0], b[0], u) / 2, Y = lerp(a[1], b[1], u) / 2, L = (22 + 95 * Math.pow(Math.random(), 1.6)) * AH / 320, w = 1.1 + 2.9 * Math.random() * Math.min(1, L / 60), f = 0.10 + 0.22 * Math.random(), ph = Math.random() * 6;
          for (y = 0; y < L && Y + y < AH; y++) {
            var cx = X + 0.9 * Math.sin(y * 0.05 + ph), r = w * (1 - 0.45 * y / L), v = 1 - (f + 0.62 * y / L);
            for (x = Math.max(0, Math.floor(cx - r - 1)); x <= Math.min(AW - 1, cx + r + 1); x++) {
              var e = soft(r + 1.2, r * 0.35, Math.abs(x - cx)), j = (Math.floor(Y + y) * AW + x) * 4, al = e * (0.95 - 0.55 * y / L); if (al * 255 > o[j + 3]) { o[j + 3] = al * 255; o[j + 2] = Math.max(o[j + 2], v * 255); }
            }
          }
          next += 7 + 34 * Math.random();
        }
      }
      gl.activeTexture(gl.TEXTURE4); gl.bindTexture(gl.TEXTURE_2D, tx.time); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, AW, AH, 0, gl.RGBA, gl.UNSIGNED_BYTE, o);
    }

    // drawing
    var W = 0, H = 0, D = 1, gap = 0, pw = 0, fat = 1, age = 0, wipe = 0, wet = 0, lit = 1, rain = null, rg = rc.getContext('2d');
    function size() {
      var w = box.clientWidth, h = box.clientHeight; if (!w) return; D = Math.min(window.devicePixelRatio || 1, 2); W = Math.round(w * D); H = Math.round(h * D); gap = Math.round(parseFloat(getComputedStyle(box).getPropertyValue('--gap')) * D) || 0; pw = Math.floor((W - gap) / 2); fat = clamp(400 * D / pw, 1, 2);      // on a small plate a scratch of the same size would be a hair
      if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; rc.width = Math.round(W / D); rc.height = Math.round(H / D); } draw();
    }
    function draw() {
      if (ready < 3 || !W) return;
      if (dirty) { dirty = false; gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, tx.depth); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, mk); }
      gl.clearColor(0, 0, 0, 0); gl.viewport(0, 0, W, H); gl.clear(gl.COLOR_BUFFER_BIT); gl.uniform1f(U.age, age); gl.uniform1f(U.wet, wet); gl.uniform1f(U.lit, lit); gl.uniform1f(U.wipe, wipe); gl.uniform1f(U.rad, 14 * D); gl.uniform1f(U.pr, D); gl.uniform2f(U.size, pw, H);
      for (var i = 0; i < 2; i++) { gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, i ? tx.zam : tx.pregi); gl.uniform1f(U.zam, i); gl.viewport(i * (pw + gap), 0, pw, H); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); }
    }
    function pour(t, k) {
      var w = rc.width, h = rc.height; rg.clearRect(0, 0, w, h); if (k < 0.01) return; if (!rain) rain = Rain();
      rg.save(); rg.beginPath(); [0, 1].forEach(function (i) { var x = i * (pw + gap) / D, q = pw / D; if (rg.roundRect) rg.roundRect(x, 0, q, h, 14); else rg.rect(x, 0, q, h); }); rg.clip(); rain.fall(rg, w, h, t, k, clamp(w / 900, 0.5, 0.9)); rg.restore();
    }

    // time. mode: rest (clean, waiting), hand (being scratched), wait (a moment for another stroke), run (years pass), done, wash (made new again)
    var mode = 'rest', T = 0, last = 0, raf = 0, clock = 0, mine = false, demo = null;
    function say(k) { names.classList.toggle('on', k === 2); }
    function go(m) { mode = m; T = 0; }
    function begin(user) { clear(); age = wipe = wet = 0; lit = 1; mine = user; say(0); }
    function tick(t) {
      raf = 0; if (!on || document.hidden || ready < 3) { last = 0; return; }
      var dt = last ? Math.min(0.05, (t - last) / 1000) : 0.016; last = t; T += dt; clock += dt;
      if (mode === 'rest' && T > (mine ? 5 : 1.1)) { begin(false); demo = path(); go('hand'); tip.classList.add('on'); }
      else if (mode === 'hand' && demo) {
        var u = Math.min(1, T / 0.85), k = Math.floor(soft(0, 1, u) * (demo.length - 1)); while (demo.i < k) to(demo[++demo.i][0], demo[demo.i][1]);
        var q = demo[demo.i]; tip.style.transform = 'translate(' + (q[0] * pw / D).toFixed(1) + 'px,' + (q[1] * H / D).toFixed(1) + 'px)';
        if (u >= 1) { demo = null; cut = null; tip.classList.remove('on'); go('wait'); }
      } else if (mode === 'wait' && T > (mine ? 0.75 : 0.45)) { times(); say(1); go('run'); }
      else if (mode === 'run') {
        age = soft(0, 1, T / 5.2) * 0.35 + 0.65 * Math.min(1, T / 5.2); wet = soft(0.25, 0.9, T) * (1 - soft(2.9, 3.7, T)); lit = 1 + 0.085 * Math.sin(T * 5.4) * soft(0, 0.6, T) * (1 - soft(4.4, 5.2, T));
        if (T >= 3.6) say(2); if (T >= 5.2) { age = 1; lit = 1; go('done'); }
      } else if (mode === 'done' && T > (mine ? 6.5 : 3)) go('wash');
      else if (mode === 'wash') { wipe = soft(0, 1, T / 0.9) * 1.1; if (T >= 0.9) { begin(false); go('rest'); T = 0.4; } }
      draw(); pour(clock, wet);
      raf = requestAnimationFrame(tick);
    }
    function wake() { if (!raf && on && ready >= 3) { if (REDUCE) { if (mode === 'rest') { begin(false); path().forEach(function (p) { to(p[0], p[1]); }); cut = null; times(); age = 1; say(2); go('done'); draw(); } return; } raf = requestAnimationFrame(tick); } }
    function path() {                             // the line it draws when it shows itself: never quite the same
      var o = [], a = [0.20 + 0.08 * Math.random(), 0.50 + 0.10 * Math.random()], b = [0.76 + 0.08 * Math.random(), 0.26 + 0.10 * Math.random()], h = 0.05 + 0.05 * Math.random(), s = Math.random() < 0.5 ? 1 : -1; if (Math.random() < 0.4) { var c = a[1]; a[1] = b[1]; b[1] = c; }
      for (var i = 0; i <= 44; i++) { var u = i / 44; o.push([lerp(a[0], b[0], u), lerp(a[1], b[1], u) + s * h * Math.sin(u * 3.14) + 0.006 * Math.sin(u * 21)]); } o.i = -1; return o;
    }
    function at(e) { var r = box.getBoundingClientRect(), x = (e.clientX - r.left) * D, i = x > pw + gap / 2 ? 1 : 0; return [(x - i * (pw + gap)) / pw, (e.clientY - r.top) * D / H]; }
    var held = null, from = null;
    function let_go(e) {
      if (held !== e.pointerId) return; held = null; if (from) { from = null; return; } cut = null;
      if (pts.length < 4) { begin(false); go('rest'); T = 0; } else if (REDUCE) { times(); age = 1; say(2); draw(); go('done'); } else go('wait');
    }
    box.addEventListener('pointerdown', function (e) { if (ready < 3 || held !== null || (e.button && e.button > 0)) return; held = e.pointerId; from = e; });
    box.addEventListener('pointermove', function (e) {
      if (held !== e.pointerId) return;
      if (from) {
        if (Math.hypot(e.clientX - from.clientX, e.clientY - from.clientY) < (e.pointerType === 'touch' ? 7 : 3)) return;
        try { box.setPointerCapture(held); } catch (x) {}
        if (mode !== 'wait' || !mine) begin(true); demo = null; tip.classList.remove('on'); cut = null; go('hand'); var a = at(from); from = null; to(a[0], a[1]); wake();
      }
      (e.getCoalescedEvents ? e.getCoalescedEvents() : [e]).concat(e).forEach(function (x) { var p = at(x); to(p[0], p[1]); }); if (REDUCE) draw();
    });
    ['pointerup', 'pointercancel', 'lostpointercapture'].forEach(function (ev) { box.addEventListener(ev, let_go); });
    new IntersectionObserver(function (es) { if (es.some(function (e) { return e.isIntersecting; }) && !near) { near = true; fetchAll(); size(); } }, { rootMargin: '90% 0px' }).observe(sec);
    new IntersectionObserver(function (es) { on = es[es.length - 1].isIntersecting; if (on) { size(); wake(); } }, { threshold: 0.35 }).observe(box);
    window.addEventListener('resize', size); document.addEventListener('visibilitychange', function () { if (!document.hidden) wake(); });
    clear();
    window.__try = { hold: function (a, w) { on = false; begin(false); path().forEach(function (p) { to(p[0], p[1]); }); times(); age = a; wet = w || 0; draw(); say(2); } };
  })();

