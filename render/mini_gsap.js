/* 로컬 미리보기 전용 GSAP 대역(실제 렌더는 HeyGen에서 진짜 GSAP 사용).
   지원: timeline({paused}), from/to/fromTo/set, stagger, ease, yoyo+repeat, onUpdate(객체 트윈),
   autoAlpha/opacity/x/y/xPercent/yPercent/scale/scaleX/scaleY/rotation, clipPath, backgroundSize, 그 밖의 CSS 숫자 */
(function () {
  const EASE = {
    none: p => p, linear: p => p,
    "power1.out": p => 1 - (1 - p) ** 2, "power2.out": p => 1 - (1 - p) ** 3, "power3.out": p => 1 - (1 - p) ** 4,
    "power4.out": p => 1 - (1 - p) ** 5, "power2.inOut": p => p < .5 ? 4 * p ** 3 : 1 - (-2 * p + 2) ** 3 / 2,
    "expo.out": p => p === 1 ? 1 : 1 - Math.pow(2, -10 * p), "sine.inOut": p => -(Math.cos(Math.PI * p) - 1) / 2,
    "power2.in": p => p ** 3,
  };
  function ease(name) {
    if (!name) return EASE["power1.out"];
    const m = /^back\.out\(?([\d.]*)\)?$/.exec(name);
    if (m) { const s = parseFloat(m[1] || "1.7"), c = s + 1; return p => 1 + c * (p - 1) ** 3 + s * (p - 1) ** 2; }
    return EASE[name] || EASE["power1.out"];
  }
  const TF = ["x", "y", "xPercent", "yPercent", "scale", "scaleX", "scaleY", "rotation"];
  const DEF = { x: 0, y: 0, xPercent: 0, yPercent: 0, scale: 1, scaleX: 1, scaleY: 1, rotation: 0, opacity: 1, autoAlpha: 1 };
  const META = ["duration", "ease", "stagger", "yoyo", "repeat", "onUpdate", "immediateRender", "transformOrigin"];
  function targets(t) {
    if (typeof t === "string") return [...document.querySelectorAll(t)];
    if (t instanceof Element) return [t];
    if (Array.isArray(t)) return t;
    return [t];
  }
  function num(v) { const f = parseFloat(v); return isNaN(f) ? null : f; }
  function lerpStr(a, b, p) { // 숫자가 같은 자리에 있는 문자열 보간 (clipPath, backgroundSize)
    const na = String(a).match(/-?[\d.]+/g) || [], nb = String(b).match(/-?[\d.]+/g) || [];
    let i = 0; return String(b).replace(/-?[\d.]+/g, () => { const x = parseFloat(na[i] ?? nb[i]), y = parseFloat(nb[i]); i++; return (x + (y - x) * p).toFixed(3); });
  }
  class TL {
    constructor() { this.tw = []; this.base = new Map(); }
    _add(kind, tg, fromV, toV, pos) {
      const vars = toV || fromV;
      const els = targets(tg);
      const st = vars.stagger ? (typeof vars.stagger === "number" ? vars.stagger : vars.stagger.each || 0) : 0;
      els.forEach((el, i) => {
        const props = {};
        const src = kind === "from" ? fromV : toV;
        for (const k in src) if (!META.includes(k)) props[k] = { from: kind === "from" ? src[k] : (kind === "fromTo" ? fromV[k] : undefined), to: kind === "from" ? undefined : src[k] };
        if (src.transformOrigin && el.style) el.style.transformOrigin = src.transformOrigin;
        if (!this.base.has(el)) this.base.set(el, {});
        for (const k in props) this._baseVal(el, k);   // 처음 상태를 미리 기억
        this.tw.push({ el, kind, props, start: pos + i * st, dur: vars.duration ?? (kind === "set" ? 0 : 0.5), ease: ease(vars.ease),
          yoyo: !!vars.yoyo, repeat: vars.repeat || 0, onUpdate: vars.onUpdate, order: this.tw.length });
        if (!this.base.has(el)) this.base.set(el, {});
      });
      return this;
    }
    from(t, v, p) { return this._add("from", t, v, null, p); }
    to(t, v, p) { return this._add("to", t, null, v, p); }
    fromTo(t, a, b, p) { return this._add("fromTo", t, a, b, p); }
    set(t, v, p) { return this._add("set", t, null, Object.assign({}, v, { duration: 0 }), p); }
    duration() { return Math.max(0, ...this.tw.map(w => w.start + w.dur * (w.repeat + 1))); }
    _baseVal(el, k) {
      const b = this.base.get(el);
      if (k in b) return b[k];
      let v;
      if (!(el instanceof Element)) v = el[k];
      else if (k in DEF) v = k === "opacity" || k === "autoAlpha" ? (el.style.opacity !== "" ? parseFloat(el.style.opacity) : (el.style.visibility === "hidden" ? 0 : 1)) : DEF[k];
      else v = el.style[k] || getComputedStyle(el)[k];
      b[k] = v; return v;
    }
    seek(t) {
      const state = new Map(); // el -> {prop: value}
      const groups = new Map();
      for (const w of this.tw) for (const k in w.props) {
        const key = w.el; if (!groups.has(key)) groups.set(key, {});
        (groups.get(key)[k] = groups.get(key)[k] || []).push(w);
      }
      for (const [el, props] of groups) {
        const s = {};
        for (const k in props) {
          const list = props[k].slice().sort((a, b) => a.start - b.start || a.order - b.order);
          let w = null; for (const c of list) if (c.start <= t + 1e-9) w = c;
          let val;
          if (!w) { const f = list[0]; val = (f.kind === "from" || f.kind === "fromTo") ? f.props[k].from : this._baseVal(el, k); }
          else {
            // 이전 트윈이 남긴 값 = 이 트윈의 출발값
            const idx = list.indexOf(w);
            const prevEnd = idx > 0 ? (list[idx - 1].props[k].to ?? this._baseVal(el, k)) : this._baseVal(el, k);
            const a = w.kind === "from" || w.kind === "fromTo" ? w.props[k].from : prevEnd;
            const b = w.kind === "from" ? this._baseVal(el, k) : w.props[k].to;
            let p = w.dur > 0 ? (t - w.start) / w.dur : 1;
            if (w.repeat && w.dur > 0) { const cyc = Math.min(Math.floor(p), w.repeat); p = p - cyc; if (p > 1) p = 1; if (w.yoyo && cyc % 2 === 1) p = 1 - p; if ((t - w.start) / w.dur >= w.repeat + 1) p = w.yoyo && w.repeat % 2 === 1 ? 0 : 1; }
            p = Math.min(Math.max(p, 0), 1);
            const e = w.ease(p);
            const na = num(a), nb = num(b);
            const simple = /^-?[\d.]+(px)?$/.test(String(b).trim());
            val = (na !== null && nb !== null && simple) ? na + (nb - na) * e : (p >= 1 ? b : lerpStr(a, b, e));
            if (w.onUpdate && w.start <= t) w._last = w;
          }
          s[k] = val;
        }
        state.set(el, s);
      }
      for (const [el, s] of state) {
        if (!(el instanceof Element)) { Object.assign(el, s); continue; }
        const tf = [];
        if ("x" in s || "y" in s) tf.push(`translate(${s.x || 0}px,${s.y || 0}px)`);
        if ("xPercent" in s || "yPercent" in s) tf.push(`translate(${s.xPercent || 0}%,${s.yPercent || 0}%)`);
        if ("rotation" in s) tf.push(`rotate(${s.rotation}deg)`);
        if ("scale" in s) tf.push(`scale(${s.scale})`);
        if ("scaleX" in s || "scaleY" in s) tf.push(`scale(${s.scaleX ?? 1},${s.scaleY ?? 1})`);
        if (tf.length) el.style.transform = tf.join(" ");
        for (const k in s) {
          if (TF.includes(k)) continue;
          if (k === "autoAlpha") { el.style.opacity = s[k]; el.style.visibility = s[k] <= 0.001 ? "hidden" : "visible"; }
          else if (k === "opacity") el.style.opacity = s[k];
          else el.style[k] = typeof s[k] === "number" && !["opacity", "zIndex"].includes(k) ? s[k] + "px" : s[k];
        }
      }
      for (const w of this.tw) if (w.onUpdate && w.start <= t) w.onUpdate();
      // 클립 표시 (HyperFrames 런타임 역할)
      document.querySelectorAll(".clip[data-start]").forEach(el => {
        const s0 = parseFloat(el.dataset.start), d = parseFloat(el.dataset.duration);
        el.style.display = (t >= s0 - 1e-6 && t < s0 + d - 1e-6) ? "" : "none";
      });
      return this;
    }
  }
  window.gsap = { timeline: () => new TL() };
  window.HyperShader = { init: (o) => { (o.scenes || []).forEach(id => { const el = document.getElementById(id); if (el) el.style.opacity = 1; }); } };
})();
