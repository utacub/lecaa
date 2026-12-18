#!/usr/bin/env python3
"""LECAA 45.4: canvis per al lector ocular i l'encercament, portats de LECAA Cast 0.6.14 i 0.6.15.

Resposta des del principi (amb opció d'obligar a esperar), millores de la fixació, cel·la de descans activa,
indicador de temps amb capa semitransparent, marc i capa opcionals, pausa només a la mateixa cel·la,
pista auditiva desactivada per defecte i tecles més grans amb la mirada.

Ús: python3 eines/canvis_v45.4.py index.html   (després: python3 eines/afegeix_pwa.py .)
La primera part és el mateix codi que a LECAA Cast; la segona, el que és propi de LECAA en català.
"""
import sys, re, hashlib, base64
path = sys.argv[1]
s = open(path, encoding='utf-8').read()
assert 'dwellGrace' not in s, 'Els canvis ja estan aplicats'
def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n == count, f'{n} coincidències (se n\'esperaven {count}) per a: {old[:90]!r}'
    s = s.replace(old, new)

# ================= Part comuna amb LECAA Cast =================
"""LECAA CAST 0.6.14: answer from the start, dwell fixes and active rest cell. Usage: patch_0614.py index.html"""
rep('''  interval: 2.0, firstExtra: 1.0, cycles: 2, minPress: 0, lockout: 0.3, autoSelect: 2.5,
  key1: " ", key2: "Enter", clickAsSwitch: false, cueAudio: true,
};''', '''  interval: 2.0, firstExtra: 1.0, cycles: 2, minPress: 0, lockout: 0.3, autoSelect: 2.5,
  key1: " ", key2: "Enter", clickAsSwitch: false, cueAudio: true,
  // 0.6.14 gaze access: tolerance when the gaze leaves a cell, own dwell time for the control buttons (0 = same), rest cell.
  dwellGrace: 0.2, dwellCtl: 0, restCell: false, restPos: "br", restSize: "m",
};
const REST_POSITIONS = [["tl", "Arriba a la izquierda"], ["tr", "Arriba a la derecha"], ["l", "Centro a la izquierda"], ["r", "Centro a la derecha"], ["bl", "Abajo a la izquierda"], ["br", "Abajo a la derecha"]];
const REST_SIZES = [["s", "Pequeña"], ["m", "Mediana"], ["l", "Grande"]];
const gazeMode = m => m === "dwell" || m === "dwellswitch";''')
rep('''  keyDownAt: 0, lastPress: 0, dwellT: null, dwellEl: null,
  setConfig(c) { this.cfg = { ...ACCESS_DEFAULTS, ...c }; },''', '''  keyDownAt: 0, lastPress: 0, dwellT: null, dwellEl: null, dwellOut: 0, hoverEl: null, resting: false, onEarly: null, onRest: null,
  setConfig(c) { this.cfg = { ...ACCESS_DEFAULTS, ...c }; this.setRest(false); },''')
rep('''    for (const e of els) this.wire(e);
    this.level = null;''', '''    for (const e of els) this.wire(e);
    root.querySelectorAll("[data-rest]").forEach(e => this.wire(e)); // the rest cell is not a selectable element
    this.level = null;''')
rep('''      if (this.cfg.mode === "dwell") { ev.preventDefault(); return; } // dwell decides
      ev.preventDefault(); this.select(e);
    });
    e.addEventListener("pointerenter", () => {
      if (this.cfg.mode === "dwell" || this.cfg.mode === "dwellswitch") this.setFocus(e);
      if (this.cfg.mode === "dwell") this.startDwell(e);
    });
    e.addEventListener("pointerleave", () => { if (this.dwellEl === e) this.cancelDwell(); });
  },''', '''      if (this.cfg.mode === "dwell") { ev.preventDefault(); return; } // dwell decides
      ev.preventDefault();
      if (e.hasAttribute("data-rest")) { this.toggleRest(); return; }
      if (this.resting) return;
      this.select(e);
    });
    e.addEventListener("pointerenter", () => {
      this.hoverEl = e;
      if (this.resting && !e.hasAttribute("data-rest")) return;
      if (gazeMode(this.cfg.mode)) this.setFocus(e);
      if (this.cfg.mode === "dwell") this.startDwell(e);
    });
    e.addEventListener("pointerleave", () => { if (this.hoverEl === e) this.hoverEl = null; if (this.dwellEl === e) this.leaveDwell(); });
  },
  // When selection becomes possible again, an element that is already under the gaze starts its dwell.
  rearm() {
    const e = this.hoverEl, m = this.cfg.mode;
    if (!e || !gazeMode(m) || !e.isConnected || !this.root || !this.root.contains(e) || e.disabled || e.classList.contains("dim")) return;
    if (this.resting && !e.hasAttribute("data-rest")) return;
    this.setFocus(e); if (m === "dwell" && this.dwellEl !== e) this.startDwell(e);
  },
  // Short time without selections when a new screen appears, then rearm.
  settle(ms) {
    clearTimeout(this.lockTimer);
    if (!(ms > 0)) { this.locked = false; this.rearm(); return; }
    this.locked = true; this.lockTimer = setTimeout(() => { this.locked = false; this.rearm(); }, ms);
  },
  // ---- rest cell (gaze access): dwelling on it pauses gaze selection until it is dwelt on again ----
  setRest(on) {
    this.resting = !!on; this.cancelDwell();
    document.body.classList.toggle("gaze-resting", this.resting);
    document.querySelectorAll("[data-rest]").forEach(c => { c.classList.toggle("on", this.resting); c.setAttribute("aria-pressed", this.resting ? "true" : "false"); const l = c.querySelector(".rest-label"); if (l) l.textContent = this.resting ? "Continuar" : "Descanso"; });
    if (this.resting && this.focusedEl && !this.focusedEl.hasAttribute("data-rest")) { this.focusedEl.classList.remove("focused"); this.focusedEl = null; }
  },
  toggleRest() {
    this.setRest(!this.resting); Tone.play(this.resting ? "pause" : "resume");
    if (this.onRest) this.onRest(this.resting);
  },''')
rep('''    this.focusedEl = null; this.root = null; this.entries = []; this.suspended=false;this.pendingWhich=0;
  },
  resumePresentation() {
    if(!this.suspended)return;
    this.suspended=false;
    if(this.isScan())this.startScan(Math.max((this.cfg.interval||2)*1000,Feedback.gapMs()));
  },
  setFocus(e, isGroup) {
    if(this.suspended)return;''', '''    this.focusedEl = null; this.root = null; this.entries = []; this.suspended=false;this.pendingWhich=0;this.onEarly=null;
  },
  resumePresentation() {
    if(!this.suspended)return;
    this.suspended=false;
    if(this.isScan())this.startScan(Math.max((this.cfg.interval||2)*1000,Feedback.gapMs()));
    this.rearm();
  },
  setFocus(e, isGroup) {
    if(this.suspended&&!(e&&!isGroup&&e.hasAttribute("data-rest")))return;''')
rep('''  startDwell(e) {
    this.cancelDwell(); if (this.locked || this.suspended) return;
    this.dwellEl = e; const t0 = performance.now(), dur = this.cfg.dwell * 1000;
    const ring = h("span", { class: "dwell-ring" }); e.append(ring);
    const step = () => {
      if (this.dwellEl !== e) { ring.remove(); return; }
      const p = Math.min(1, (performance.now() - t0) / dur); ring.style.setProperty("--p", p);
      if (p >= 1) { ring.remove(); this.dwellEl = null; this.select(e); return; }
      this.dwellT = requestAnimationFrame(step);
    };
    this.dwellT = requestAnimationFrame(step);
  },
  cancelDwell() { if (this.dwellT) cancelAnimationFrame(this.dwellT); this.dwellT = null; if (this.dwellEl) this.dwellEl.querySelectorAll(".dwell-ring").forEach(r => r.remove()); this.dwellEl = null; },''', '''  startDwell(e) {
    const rest = e.hasAttribute("data-rest");
    if (this.dwellEl === e) { this.dwellOut = 0; return; } // the gaze came back within the tolerance
    this.cancelDwell(); if (!rest && (this.locked || this.suspended || this.resting)) return;
    this.dwellEl = e; this.dwellOut = 0;
    // Only the time spent inside the cell counts; the control buttons can have their own dwell time.
    const dur = ((e.classList.contains("ctl") && this.cfg.dwellCtl) || this.cfg.dwell) * 1000, grace = (this.cfg.dwellGrace || 0) * 1000;
    let acc = 0, last = performance.now();
    const ring = h("span", { class: "dwell-ring" }); e.append(ring);
    const step = () => {
      if (this.dwellEl !== e) { ring.remove(); return; }
      const now = performance.now();
      if (this.dwellOut) { if (now - this.dwellOut > grace) { this.cancelDwell(); return; } }
      else acc += now - last;
      last = now;
      const p = Math.min(1, acc / dur); ring.style.setProperty("--p", p);
      if (p >= 1) { ring.remove(); this.dwellEl = null; this.dwellT = null; if (rest) this.toggleRest(); else this.select(e); return; }
      this.dwellT = requestAnimationFrame(step);
    };
    this.dwellT = requestAnimationFrame(step);
  },
  // The gaze left the cell: keep the progress for the tolerance time (dwellGrace), then cancel.
  leaveDwell() { if (this.cfg.dwellGrace > 0) this.dwellOut = performance.now(); else this.cancelDwell(); },
  cancelDwell() { if (this.dwellT) cancelAnimationFrame(this.dwellT); this.dwellT = null; if (this.dwellEl) this.dwellEl.querySelectorAll(".dwell-ring").forEach(r => r.remove()); this.dwellEl = null; this.dwellOut = 0; },''')
rep('''    if (now - this.lastPress < this.cfg.lockout * 1000 || this.locked || this.suspended) return;
    this.lastPress = now;
    const m = this.cfg.mode;
    if (m === "dwellswitch") { if (this.focusedEl) this.select(this.focusedEl); return; }''', '''    if (now - this.lastPress < this.cfg.lockout * 1000) return;
    const m = this.cfg.mode;
    // Gaze to focus and switch to select: the switch also turns the rest cell on and off.
    if (m === "dwellswitch" && this.focusedEl && this.focusedEl.hasAttribute("data-rest")) { this.lastPress = now; this.toggleRest(); return; }
    if (this.resting) return;
    // While the task is being presented, a switch press goes to the task (answer the option being named, or skip the narration).
    if (this.suspended && this.onEarly && !this.locked) { this.lastPress = now; this.onEarly(which); return; }
    if (this.locked || this.suspended) return;
    this.lastPress = now;
    if (m === "dwellswitch") { if (this.focusedEl) this.select(this.focusedEl); return; }''')
rep('''  select(e) {
    if (this.locked || this.suspended || !e || e.disabled) return;
    this.stats.sels++;''', '''  select(e) {
    if (this.locked || this.suspended || this.resting || !e || e.disabled) return;
    this.stats.sels++;''')
rep('''function mountStage(nodes) {
  const app = $("#app"); app.replaceChildren();
  const { stage, main } = stageShell();
  main.append(...nodes);''', '''// Rest cell for gaze access (0.6.14). Position and size are chosen by the adult in the Access tab.
function restCell(p) {
  const a = p.access || {};
  if (!a.restCell || !gazeMode(a.mode)) return null;
  const pos = REST_POSITIONS.some(x => x[0] === a.restPos) ? a.restPos : "br", size = REST_SIZES.some(x => x[0] === a.restSize) ? a.restSize : "m";
  return h("button", { class: "rest-cell rest-" + pos + " rest-size-" + size, type: "button", "data-rest": "", "data-pos": pos, "data-size": size, "aria-pressed": "false", "aria-label": "Celda de descanso: pausa o reanuda la selección con la mirada" },
    h("span", { class: "rest-icon rest-icon-off", "aria-hidden": "true" }, icon("pause")), h("span", { class: "rest-icon rest-icon-on", "aria-hidden": "true" }, icon("play")), h("span", { class: "rest-label" }, "Descanso"));
}
function mountStage(nodes) {
  const app = $("#app"); app.replaceChildren();
  const { stage, main } = stageShell();
  main.append(...nodes);''')
CSS = '''
/* CAST 0.6.14: rest cell for gaze access. */
.rest-cell{--rest:7.5rem;--depth:color-mix(in srgb,var(--ink) 14%,transparent);position:absolute;z-index:6;width:var(--rest);height:var(--rest);display:grid;place-content:center;justify-items:center;gap:6px;padding:8px;border:1px solid var(--line);border-radius:18px;background:var(--surface,#fff);color:var(--ink);font-family:var(--font-learn,inherit);font-size:clamp(.85rem,calc(var(--rest)*.14),1.15rem);font-weight:400;line-height:1.1;cursor:pointer;box-shadow:inset 0 1px 0 #ffffff80,0 4px 0 var(--depth)}
.rest-cell.rest-size-s{--rest:5.5rem}.rest-cell.rest-size-l{--rest:10rem}
.rest-cell .rest-icon{color:var(--accent)}
.rest-cell .svg-icon,.rest-cell .svg-icon svg{display:block;width:calc(var(--rest)*.3);height:calc(var(--rest)*.3)}
.rest-cell .rest-icon-on{display:none}.rest-cell.on .rest-icon-on{display:block}.rest-cell.on .rest-icon-off{display:none}
.rest-cell.on{background:var(--mint,#e3efeb);border-color:var(--accent);box-shadow:inset 0 0 0 2px var(--accent),0 4px 0 var(--depth)}
.rest-cell.rest-tl{top:12px;left:12px}.rest-cell.rest-tr{top:12px;right:12px}
.rest-cell.rest-l{top:50%;left:12px;translate:0 -50%}.rest-cell.rest-r{top:50%;right:12px;translate:0 -50%}
.rest-cell.rest-bl{bottom:16px;left:12px}.rest-cell.rest-br{bottom:16px;right:12px}
/* The coloured bands keep the full width; only their content leaves room for the cell. */
.stage.has-rest{--rest-room:calc(7.5rem + 24px)}.stage.has-rest-size-s{--rest-room:calc(5.5rem + 24px)}.stage.has-rest-size-l{--rest-room:calc(10rem + 24px)}
.stage.has-rest-l .mentor,.stage.has-rest-tl .mentor,.stage.has-rest-bl .mentor,.stage.has-rest-l .task-band,.stage.has-rest-tl .task-band,.stage.has-rest-bl .task-band,.stage.has-rest-l .controls,.stage.has-rest-tl .controls,.stage.has-rest-bl .controls,.stage.has-rest-l:not(.task-banded) .stage-main,.stage.has-rest-tl:not(.task-banded) .stage-main,.stage.has-rest-bl:not(.task-banded) .stage-main{padding-left:var(--rest-room)!important}
.stage.has-rest-r .mentor,.stage.has-rest-tr .mentor,.stage.has-rest-br .mentor,.stage.has-rest-r .task-band,.stage.has-rest-tr .task-band,.stage.has-rest-br .task-band,.stage.has-rest-r .controls,.stage.has-rest-tr .controls,.stage.has-rest-br .controls,.stage.has-rest-r:not(.task-banded) .stage-main,.stage.has-rest-tr:not(.task-banded) .stage-main,.stage.has-rest-br:not(.task-banded) .stage-main{padding-right:var(--rest-room)!important}
body.gaze-resting .stage-main,body.gaze-resting .controls{opacity:.72}
'''
i = s.rindex('</style>', 0, s.index('<script>'))
s = s[:i] + CSS + s[i:]
rep("""  dwellGrace: 0.2, dwellCtl: 0, restCell: false, restPos: "br", restSize: "m",
};""", """  dwellGrace: 0.2, dwellCtl: 0, restCell: false, restPos: "br", restSize: "m", fillColor: "amber",
};
// Colours of the time indicator, taken from the palette of the application.
const FILL_COLORS = [["amber", "Ámbar", "#c47c06"], ["teal", "Verde azulado", "#17676b"], ["blue", "Azul", "#0a6c8f"], ["green", "Verde", "#24674e"], ["coral", "Coral", "#cd6048"], ["slate", "Gris", "#536a6d"]];
const fillColor = k => (FILL_COLORS.find(c => c[0] === k) || FILL_COLORS[0])[2];""")
rep("""  setConfig(c) { this.cfg = { ...ACCESS_DEFAULTS, ...c }; this.setRest(false); },""",
    """  setConfig(c) { this.cfg = { ...ACCESS_DEFAULTS, ...c }; this.setRest(false); document.documentElement.style.setProperty("--dwell-fill", fillColor(this.cfg.fillColor)); },
  // Time indicator while scanning: a layer grows from left to right over the focused element (or group) and is complete when the time ends.
  scanFill(entry, ms) {
    this.clearScanFill(); if (!entry || !(ms > 0)) return;
    const hosts = entry.group ? (entry.box ? [entry.box] : entry.group.map(x => x.box).filter(Boolean)) : [entry];
    for (const host of hosts) {
      const f = h("span", { class: "dwell-fill scan" }); host.classList.add("fill-host"); host.append(f);
      f.animate([{ clipPath: "inset(0 100% 0 0)" }, { clipPath: "inset(0 0 0 0)" }], { duration: ms, easing: "linear", fill: "forwards" });
    }
  },
  clearScanFill() { document.querySelectorAll(".dwell-fill.scan").forEach(f => { f.parentElement?.classList.remove("fill-host"); f.remove(); }); },""")
rep("""    this.focusedEl = null; this.root = null; this.entries = []; this.suspended=false;this.pendingWhich=0;this.onEarly=null;""",
    """    this.clearScanFill();
    this.focusedEl = null; this.root = null; this.entries = []; this.suspended=false;this.pendingWhich=0;this.onEarly=null;""")
rep("""    if(this.suspended&&!(e&&!isGroup&&e.hasAttribute("data-rest")))return;""",
    """    if(this.suspended&&!(e&&!isGroup&&e.hasAttribute("data-rest")))return;
    this.clearScanFill();""")
rep("""    const mode=this.cfg.mode;
    if(mode==="auto"||mode==="step1"){""", """    const mode=this.cfg.mode;
    if(mode==="auto"||mode==="step1"){
      this.scanFill(cur,(mode==="auto"?this.cfg.interval:this.cfg.autoSelect)*1000+extra);""")
rep("""    this.stats.sels++;
    this.cancelDwell(); clearTimeout(this.timer);""", """    this.stats.sels++;
    this.cancelDwell(); clearTimeout(this.timer); this.clearScanFill();""")
rep("""    const ring = h("span", { class: "dwell-ring" }); e.append(ring);
    const step = () => {
      if (this.dwellEl !== e) { ring.remove(); return; }
      const now = performance.now();""", """    const ring = h("span", { class: "dwell-fill" }); e.append(ring);
    const step = () => {
      if (this.dwellEl !== e) { ring.remove(); return; }
      const now = performance.now();""")
rep("""      const p = Math.min(1, acc / dur); ring.style.setProperty("--p", p);
      if (p >= 1) { ring.remove(); this.dwellEl = null; this.dwellT = null;""", """      const p = Math.min(1, acc / dur); ring.style.setProperty("--p", p); ring.style.clipPath = "inset(0 " + (100 - p * 100) + "% 0 0)";
      if (p >= 1) { ring.remove(); this.dwellEl = null; this.dwellT = null;""")
rep("""this.dwellEl.querySelectorAll(".dwell-ring").forEach(r => r.remove()); this.dwellEl = null; this.dwellOut = 0; },""",
    """this.dwellEl.querySelectorAll(".dwell-fill").forEach(r => r.remove()); this.dwellEl = null; this.dwellOut = 0; },""")
i = s.rindex('</style>', 0, s.index('<script>'))
s = s[:i] + """.dwell-fill{position:absolute;inset:0;border-radius:inherit;background:var(--dwell-fill,#c47c06);opacity:.38;clip-path:inset(0 100% 0 0);pointer-events:none;z-index:4}
.fill-host{position:relative}
""" + s[i:]
rep("""restSize: "m", fillColor: "amber",
};""", """restSize: "m", fillColor: "amber", frame: null, fill: null,
};""")
rep("""  clearScanFill() {""", """  showFrame() { return this.cfg.frame ?? this.cfg.mode !== "dwell"; },
  showFill() { return this.cfg.fill ?? this.cfg.mode === "dwell"; },
  clearScanFill() {""")
rep("""    this.clearScanFill(); if (!entry || !(ms > 0)) return;""", """    this.clearScanFill(); if (!entry || !(ms > 0) || !this.showFill()) return;""")
rep("""(e.box ? [e.box] : e.group.map(x => x.box).filter(Boolean)).forEach(b => b.classList.add("group-focused")); if (this.cfg.cueAudio""",
    """if (this.showFrame()) (e.box ? [e.box] : e.group.map(x => x.box).filter(Boolean)).forEach(b => b.classList.add("group-focused")); if (this.cfg.cueAudio""")
rep("""    this.focusedEl = e; e.classList.add("focused");""", """    this.focusedEl = e; if (this.showFrame()) e.classList.add("focused");""")
rep("""    const ring = h("span", { class: "dwell-fill" }); e.append(ring);""", """    const ring = h("span", { class: "dwell-fill", hidden: !this.showFill() }); e.append(ring);""")
rep("""v => { set("mode", v, "mode"); rerender(); })),
  ];""", """v => { set("mode", v, "mode"); a.frame = null; a.fill = null; rerender(); })),
  ];
  // Selection frame and time layer: each can be shown alone or both together; changing the access mode restores its default.
  const timed = m === "dwell" || m === "auto" || m === "step1";
  const frameOn = a.frame ?? m !== "dwell", fillOn = timed && (a.fill ?? m === "dwell");""")
rep(""".dwell-fill{position:absolute;""", """.dwell-fill[hidden]{display:none}
.dwell-fill{position:absolute;""")
"""LECAA CAST 0.6.15 (on top of 0.6.14): larger writing keys with gaze access; pause after selecting only for the same cell. Usage: patch_0615.py index.html"""
rep('''    this.locked = true;
    const wait = Math.max(150, this.cfg.postSelect * 1000);
    clearTimeout(this.lockTimer);
    this.lockTimer = setTimeout(() => { this.locked = false; }, this.cfg.mode === "direct" ? Math.min(wait, 400) : wait);''',
'''    const wait = Math.max(150, this.cfg.postSelect * 1000);
    clearTimeout(this.lockTimer);
    if (gazeMode(this.cfg.mode)) {
      // The other cells can be selected at once; if the gaze stays on this one, its dwell starts again when the pause ends.
      this.lockEl = e; this.lockElUntil = performance.now() + wait;
      clearTimeout(this.cellTimer);
      this.cellTimer = setTimeout(() => { if (this.cfg.mode === "dwell" && this.hoverEl === e && this.root && this.root.contains(e) && this.dwellEl !== e) this.startDwell(e); }, wait + 20);
    } else {
      this.locked = true;
      this.lockTimer = setTimeout(() => { this.locked = false; }, this.cfg.mode === "direct" ? Math.min(wait, 400) : wait);
    }''')
rep('''  select(e) {
    if (this.locked || this.suspended || this.resting || !e || e.disabled) return;''',
'''  cellLocked(e) { return this.lockEl === e && performance.now() < this.lockElUntil; },
  select(e) {
    if (this.locked || this.suspended || this.resting || !e || e.disabled || this.cellLocked(e)) return;''')
rep('''    this.cancelDwell(); if (!rest && (this.locked || this.suspended || this.resting)) return;''',
    '''    this.cancelDwell(); if (!rest && (this.locked || this.suspended || this.resting || this.cellLocked(e))) return;''')
rep('''    if (m === "dwellswitch") { if (this.focusedEl) this.select(this.focusedEl); return; }''',
    '''    if (m === "dwellswitch") { if (this.focusedEl && !this.cellLocked(this.focusedEl)) this.select(this.focusedEl); return; }''')
rep("""clickAsSwitch: false, cueAudio: true,""", """clickAsSwitch: false, cueAudio: false,""")
rep("""dwellGrace: 0.2, dwellCtl: 0, restCell: false,""", """dwellGrace: 0.2, dwellCtl: 0, restCell: null,""")
rep("""  if (!a.restCell || !gazeMode(a.mode)) return null;""", """  if (!(a.restCell ?? true) || !gazeMode(a.mode)) return null;""")
rep("""v => { set("mode", v, "mode"); a.frame = null; a.fill = null; rerender(); })),""", """v => { set("mode", v, "mode"); a.frame = null; a.fill = null; if (gazeMode(v)) a.restCell = null; rerender(); })),""")
a = s.index('.stage.has-rest-l .mentor,.stage.has-rest-tl .mentor')
b = s.index('body.gaze-resting .stage-main', a)
s = s[:a] + '''.stage.has-rest-l .task-band,.stage.has-rest-tl .mentor,.stage.has-rest-tl .task-band,.stage.has-rest-bl .controls,.stage.has-rest-bl.has-rest-size-l .task-band,.stage.has-rest-l:not(.task-banded) .stage-main,.stage.has-rest-tl:not(.task-banded) .stage-main,.stage.has-rest-bl:not(.task-banded) .stage-main{padding-left:var(--rest-room)!important}
.stage.has-rest-r .task-band,.stage.has-rest-tr .mentor,.stage.has-rest-tr .task-band,.stage.has-rest-br .controls,.stage.has-rest-br.has-rest-size-l .task-band,.stage.has-rest-r:not(.task-banded) .stage-main,.stage.has-rest-tr:not(.task-banded) .stage-main,.stage.has-rest-br:not(.task-banded) .stage-main{padding-right:var(--rest-room)!important}
/* CAST 0.6.15: larger writing keys with gaze access. */
.stage.gaze-access .writing-main .kbd:not(.fk-kbd){width:100%}
.stage.gaze-access .writing-main .kbd:not(.fk-kbd) .krow{flex-wrap:wrap;justify-content:center;gap:14px}
.stage.gaze-access .writing-main .kbd:not(.fk-kbd) .krow{--n:4}
.stage.gaze-access .writing-main .krow:has(>.key:nth-child(5)){--n:5}.stage.gaze-access .writing-main .krow:has(>.key:nth-child(6)){--n:6}.stage.gaze-access .writing-main .krow:has(>.key:nth-child(7)){--n:7}.stage.gaze-access .writing-main .krow:has(>.key:nth-child(8)){--n:8}
.stage.gaze-access .writing-main .kbd:not(.fk-kbd) .key{--gk:clamp(min(88px,11.5vh),min(calc((100cqw - (var(--n) - 1)*14px - 8px)/var(--n)),15vh),128px);width:var(--gk);min-width:var(--gk);height:var(--gk);font-size:calc(var(--gk)*.52);padding:0}
.stage.gaze-access .task-band:has(.fk-kbd){grid-template-columns:minmax(0,1fr);padding-left:clamp(14px,3vw,48px)}
.stage.gaze-access .task-band:has(.fk-kbd)>.task-identity{display:none}
@supports (width:1cqw){.stage.gaze-access .fk-kbd{--fk-key:min(88px,calc((100cqw - 90px)/10.75))}}
.stage.gaze-access .writing-main .fk-kbd .key{height:clamp(46px,8.6vh,80px);font-size:clamp(1.4rem,4.6vh,2.5rem)}
''' + s[b:]

# ================= Part pròpia de LECAA en català =================
# ---------- textos en català del codi comú ----------
rep('[["tl", "Arriba a la izquierda"], ["tr", "Arriba a la derecha"], ["l", "Centro a la izquierda"], ["r", "Centro a la derecha"], ["bl", "Abajo a la izquierda"], ["br", "Abajo a la derecha"]]',
    '[["tl", "A dalt a l\'esquerra"], ["tr", "A dalt a la dreta"], ["l", "Al mig a l\'esquerra"], ["r", "Al mig a la dreta"], ["bl", "A baix a l\'esquerra"], ["br", "A baix a la dreta"]]')
rep('[["s", "Pequeña"], ["m", "Mediana"], ["l", "Grande"]]', '[["s", "Petita"], ["m", "Mitjana"], ["l", "Gran"]]')
rep('[["amber", "Ámbar", "#c47c06"], ["teal", "Verde azulado", "#17676b"], ["blue", "Azul", "#0a6c8f"], ["green", "Verde", "#24674e"], ["coral", "Coral", "#cd6048"], ["slate", "Gris", "#536a6d"]]',
    '[["amber", "Ambre", "#c47c06"], ["teal", "Verd blavós", "#17676b"], ["blue", "Blau", "#0a6c8f"], ["green", "Verd", "#24674e"], ["coral", "Corall", "#cd6048"], ["slate", "Gris", "#536a6d"]]')
rep('this.resting ? "Continuar" : "Descanso"', 'this.resting ? "Continuar" : "Descans"')
rep('"Celda de descanso: pausa o reanuda la selección con la mirada"', '"Cel·la de descans: atura o reprèn la selecció amb la mirada"')
rep('h("span", { class: "rest-label" }, "Descanso")', 'h("span", { class: "rest-label" }, "Descans")')
s = s.replace('CAST 0.6.14', 'LECAA 45.4').replace('CAST 0.6.15', 'LECAA 45.4').replace('0.6.14', '45.4')

# ---------- cel·la de descans i classe d'accés amb la mirada a l'escenari ----------
rep(''' Access.locked=false;clearTimeout(Access.lockTimer);Access.stats={sels:0,cycles:0};
 TaskLayout.watch(stage);''', ''' Access.locked=false;clearTimeout(Access.lockTimer);Access.stats={sels:0,cycles:0};
 stage.classList.toggle('gaze-access',gazeMode(S.p.access.mode));
 Access.setRest(false);stage.querySelector(':scope>[data-rest]')?.remove();stage.classList.remove(...[...stage.classList].filter(c=>c.startsWith('has-rest')));
 const rest=restCell(S.p);if(rest){stage.append(rest);stage.classList.add('has-rest','has-rest-'+rest.dataset.pos,'has-rest-size-'+rest.dataset.size);}
 TaskLayout.watch(stage);''')

# ---------- tecles grans amb la mirada: la mida es calcula sobre l'amplada real del teclat reduït ----------
rep('.stage.gaze-access .writing-main .kbd:not(.fk-kbd){width:100%}', '.stage.gaze-access .writing-main .kbd:not(.fk-kbd){width:100%;container-type:inline-size}\n@media(orientation:portrait){.stage.gaze-access .writing-main .kbd:not(.fk-kbd){container-type:normal}}')

# ---------- opcions d'accés ----------
rep('''  if (m === "dwell") parts.push(field("Temps de fixació (segons)", num(a.dwell, 0.3, 5, 0.1, v => set("dwell", v, "temps de fixació")), "Quant de temps ha de mirar un element perquè se seleccioni."));''',
'''  if (m === "dwell") parts.push(field("Temps de fixació (segons)", num(a.dwell, 0.3, 5, 0.1, v => set("dwell", v, "temps de fixació")), "Quant de temps ha de mirar un element perquè se seleccioni."));
  if (m === "dwell") parts.push(field("Marge en sortir de la cel·la (segons)", num(a.dwellGrace ?? 0.2, 0, 1, 0.05, v => set("dwellGrace", v, "marge en sortir de la cel·la")), "Si la mirada surt un instant de la cel·la i hi torna dins d'aquest temps, la fixació continua on era. 0 = sense marge."));
  if (m === "dwell") parts.push(field("Temps de fixació als botons de control (segons)", num(a.dwellCtl || 0, 0, 5, 0.1, v => set("dwellCtl", v, "temps de fixació als botons de control")), "Per a «Repetir», «Pausa», «Ajuda» i «Acabar». 0 = el mateix temps que a les respostes."));
  if (m !== "direct") parts.push(chk("Mostrar el marc de selecció a l'element enfocat", frameOn, v => { set("frame", v, "marc de selecció"); if (!v && timed && !fillOn) set("fill", true, "capa de temps"); rerender(); }));
  if (timed) parts.push(chk("Mostrar el temps amb una capa semitransparent que creix d'esquerra a dreta", fillOn, v => { set("fill", v, "capa de temps"); if (!v && !frameOn) set("frame", true, "marc de selecció"); rerender(); }));
  if (m !== "direct") parts.push(h("p", { class: "muted", style: "font-size:13px;margin:0" }, "Es poden mostrar per separat o junts. Per defecte, l'encercament mostra només el marc i la mirada amb temps de fixació només la capa."));
  if (fillOn) {
    const swatch = h("span", { "aria-hidden": "true", style: "display:inline-block;width:72px;height:28px;border-radius:8px;border:1px solid var(--line);background:linear-gradient(90deg," + fillColor(a.fillColor) + "61 60%,#fff 60%)" });
    parts.push(field("Color de l'indicador de temps", h("span", { class: "row", style: "gap:10px;flex-wrap:nowrap" }, sel(a.fillColor || "amber", FILL_COLORS.map(c => [c[0], c[1]]), v => { set("fillColor", v, "color de l'indicador de temps"); rerender(); }), swatch), m === "dwell" ? "Mentre l'alumne mira una cel·la, una capa semitransparent creix d'esquerra a dreta i es completa quan s'acaba el temps de fixació." : "Mentre un element està enfocat, una capa semitransparent creix d'esquerra a dreta i es completa quan s'acaba el seu temps."));
  }
  if (gazeMode(m)) {
    parts.push(chk("Mostrar una cel·la de descans", a.restCell ?? true, v => { set("restCell", v, "cel·la de descans"); rerender(); }));
    parts.push(h("p", { class: "muted", style: "font-size:13px;margin:0" }, m === "dwell" ? "Quan l'alumne fixa la mirada a la cel·la de descans, la mirada deixa de seleccionar i pot mirar la pantalla amb calma. Per continuar, torna a fixar la mirada a la cel·la." : "Quan l'alumne mira la cel·la de descans i prem el commutador, la mirada deixa d'enfocar i el commutador deixa de seleccionar. Per continuar, torna a mirar la cel·la i prem."));
    if (a.restCell ?? true) {
      parts.push(field("Posició de la cel·la de descans", sel(a.restPos || "br", REST_POSITIONS, v => set("restPos", v, "posició de la cel·la de descans"))));
      parts.push(field("Mida de la cel·la de descans", sel(a.restSize || "m", REST_SIZES, v => set("restSize", v, "mida de la cel·la de descans"))));
    }
  }''')
rep('''    parts.push(chk("Pista auditiva en enfocar cada element", a.cueAudio, v => set("cueAudio", v, "pista auditiva")));
  }''', '''  }
  if (m !== "direct") {
    parts.push(chk("Pista auditiva en enfocar cada element", a.cueAudio, v => set("cueAudio", v, "pista auditiva")));
    parts.push(h("p", { class: "muted", style: "font-size:13px;margin:0" }, "Desactivada: no es diu res fins que l'alumne selecciona. Activada: en enfocar una opció o un botó, amb l'encercament o amb la mirada, se'n diu el nom."));
  }''')
rep('''"Temps en què no es pot tornar a seleccionar res."''',
    '''gazeMode(m) ? "Temps en què no es pot tornar a seleccionar la mateixa cel·la. Les altres cel·les es poden seleccionar de seguida." : "Temps en què no es pot tornar a seleccionar res."''')

# ---------- opcions de presentació ----------
rep('''chk('Dir el nom de les imatges abans de respondre',s.nameImages!==false,v=>set('nameImages',v,'dir imatges')),''',
    '''chk('Dir el nom de les imatges abans de respondre',s.nameImages!==false,v=>set('nameImages',v,'dir imatges')),h('div',{class:'stack'},chk('Obligar a escoltar tot l’enunciat i totes les opcions abans de respondre',s.waitPresentation===true,v=>set('waitPresentation',v,'esperar la presentació')),h('p',{class:'muted',style:'font-size:12px;margin:0'},'Desactivat: l’alumne pot respondre des del principi, amb qualsevol accés, i la locució s’interromp en respondre. Activat: no es pot seleccionar res fins que s’acaba la presentació.')),''')

# ---------- activitats d'opcions (runChoice): resposta des del principi ----------
EARLY = '''
    // 45.4: unless the adult asks to wait, any learner action during the presentation interrupts it and is carried out.
    const waitAll=p.pres.waitPresentation===true,shown=Date.now();
    let presenting=false,named=null,namedCount=0,early=null,restAt=0,restMs=0;
    function skip(){
      if(!presenting)return;
      presenting=false;presentationRun++;Voice.stop();LetterHighlights.clear();supportBusy=false;initialPresentation=false;named=null;
      early={heard:namedCount,after:Date.now()-shown};t0=Date.now();
      Access.onEarly=null;Access.resumePresentation();schedule();
    }
    // Switch press during the presentation: it selects the option being named; otherwise it skips the narration and scanning starts.
    function earlyPress(which){
      if(!presenting||done||S!==presentationSession||S.ended||S.paused)return;
      const t=named,m=p.access.mode;
      if(t&&!(m==='step2'&&which===1)){Access.stats.sels++;t._act();return;}
      skip();clearTimeout(Access.timer);Access.advance(m==='auto');
    }
    const restInfo=()=>({early:early||undefined,waitPresentation:waitAll||undefined,restMs:restMs+(restAt?Date.now()-restAt:0)||undefined});
    Access.onRest=on=>{if(done||S!==presentationSession)return;if(on)restAt=Date.now();else if(restAt){restMs+=Date.now()-restAt;restAt=0;}};'''
# Shared by runChoice and runBuild: same variable names in both.
rep('''    let supportBusy=false;
    const schedule = () => {''', '''    let supportBusy=false;''' + EARLY + '''
    const schedule = () => {''')
rep('''    let supportBusy=false;
    const schedule=()=>{''', '''    let supportBusy=false;''' + EARLY + '''
    const schedule=()=>{''')
rep('''        if(S.paused||supportBusy)return schedule();
        supportBusy=true;''', '''        if(S.paused||supportBusy||Access.resting)return schedule();
        supportBusy=true;''')
rep('''if(S.paused||supportBusy)return schedule();supportBusy=true;''', '''if(S.paused||supportBusy||Access.resting)return schedule();supportBusy=true;''')
rep('''    S.onListen=async()=>{if(done||supportBusy)return;''', '''    S.onListen=async()=>{skip();if(done||supportBusy)return;''', 2)
rep('''    S.onHelp=async()=>{if(done||supportBusy)return;''', '''    S.onHelp=async()=>{skip();if(done||supportBusy)return;''', 2)
rep('''        rt: Date.now() - t0, listens, sels: Access.stats.sels,''', '''        rt: Date.now() - t0, ...restInfo(), listens, sels: Access.stats.sels,''')
rep('''    async function choose(v, t) {
      if (done) return;''', '''    async function choose(v, t) {
      if (done) return;
      skip();''')
rep('''      if (done || S.paused || text === fullText) return false;
      fkSet(text, composing); schedule(); return true;''', '''      if (done || S.paused || text === fullText) return false;
      skip(); fkSet(text, composing); schedule(); return true;''', 2)
rep('''    function fkSwitch() {
      if (done) return;''', '''    function fkSwitch() {
      if (done) return;
      skip();''', 2)
rep('''span._act = () => { Voice.stop();''', '''span._act = () => { skip(); Voice.stop();''')
rep('''b._act = () => { Voice.say(it.stimulusWord.word, { rate: 0.7 }); listens++; };''', '''b._act = () => { skip(); Voice.say(it.stimulusWord.word, { rate: 0.7 }); listens++; };''')
rep('''    S.pauseTrial=()=>{clearTimeout(timer);presentationRun++;supportBusy=false;};
    S.resumeTrial=()=>{if(initialPresentation){Access.suspended=true;present();}else schedule();};
    bindStage(undefined,{suspend:true});
    async function present(){
      const version=++presentationRun;
      const current=()=>!done&&S===presentationSession&&!S.ended&&!S.paused&&version===presentationRun;
      Access.locked=true;supportBusy=true;''', '''    S.pauseTrial=()=>{clearTimeout(timer);presentationRun++;supportBusy=false;presenting=false;named=null;};
    S.resumeTrial=()=>{if(initialPresentation){Access.suspended=waitAll||Access.isScan();present();}else schedule();};
    // With scanning, the presentation itself is the scan until it ends or a switch press interrupts it.
    bindStage(undefined,{suspend:waitAll||Access.isScan()});
    async function present(){
      const version=++presentationRun;named=null;namedCount=0;
      const current=()=>!done&&S===presentationSession&&!S.ended&&!S.paused&&version===presentationRun;
      supportBusy=true;
      if(waitAll){presenting=false;Access.locked=true;}
      else{presenting=true;Access.onEarly=earlyPress;Access.settle(p.access.mode==='dwell'?Math.max(300,(p.access.postSelect||1)*1000):0);if(fkInput)fkInput.focus({preventScroll:true});}''')
rep('''            if(!current())return;tt.classList.add('hint');
            try{await Voice.say(tt.dataset.cue||tt.dataset.v);}finally{tt.classList.remove('hint');}''', '''            if(!current())return;tt.classList.add('hint');named=tt;namedCount++;
            try{await Voice.say(tt.dataset.cue||tt.dataset.v);}finally{tt.classList.remove('hint');if(named===tt)named=null;}''')
rep('''        initialPresentation=false;t0=Date.now();Access.resumePresentation();if(fkInput)fkInput.focus({preventScroll:true});schedule();
      }finally{if(version===presentationRun){supportBusy=false;Access.locked=false;}}''', '''        initialPresentation=false;presenting=false;Access.onEarly=null;t0=Date.now();if(waitAll)Access.settle(0);Access.resumePresentation();if(fkInput)fkInput.focus({preventScroll:true});schedule();
      }finally{if(version===presentationRun){supportBusy=false;if(waitAll)Access.settle(0);}}''')

# ---------- «Construeix la paraula» (runBuild) ----------
rep('''b._act = () => { if (full) { fkType(fullText + showG(g)); Access.restartAfter(); return; } typed.push(g);''', '''b._act = () => { skip(); if (full) { fkType(fullText + showG(g)); Access.restartAfter(); return; } typed.push(g);''')
rep('''      fn("⌫ Esborra", () => { if (full) fkType(fullText.slice(0, -1));''', '''      fn("⌫ Esborra", () => { skip(); if (full) fkType(fullText.slice(0, -1));''')
rep('''      fn("👂 El que he escrit", async () => {
        if(done||(supportBusy&&typedReadingToken===null))return;''', '''      fn("👂 El que he escrit", async () => {
        skip();
        if(done||(supportBusy&&typedReadingToken===null))return;''')
rep('''    async function check() {
      if (done) return;''', '''    async function check() {
      if (done) return;
      skip();''')
rep('''rt: Date.now() - t0, listens, sels: Access.stats.sels, cycles: Access.stats.cycles, helpRequested: S.helpReq || undefined, errored: errors > 0, typedFirst: firstErr });''',
    '''rt: Date.now() - t0, ...restInfo(), listens, sels: Access.stats.sels, cycles: Access.stats.cycles, helpRequested: S.helpReq || undefined, errored: errors > 0, typedFirst: firstErr });''')
rep('''    S.pauseTrial=()=>{clearTimeout(timer);presentationRun++;supportBusy=false;};
    S.resumeTrial=()=>{if(initialPresentation){Access.suspended=true;present();}else schedule();};
    bindStage(c => Voice.say(c, { volume: 0.7 }),{suspend:true});
    async function present(){
      const version=++presentationRun;supportBusy=true;
      try{await say();}finally{
        if(version===presentationRun){supportBusy=false;
          if(!done&&S===presentationSession&&!S.ended&&!S.paused){initialPresentation=false;t0=Date.now();Access.resumePresentation();''',
'''    S.pauseTrial=()=>{clearTimeout(timer);presentationRun++;supportBusy=false;presenting=false;};
    S.resumeTrial=()=>{if(initialPresentation){Access.suspended=waitAll||Access.isScan();present();}else schedule();};
    bindStage(c => Voice.say(c, { volume: 0.7 }),{suspend:waitAll||Access.isScan()});
    async function present(){
      const version=++presentationRun;supportBusy=true;
      if(waitAll)presenting=false;
      else{presenting=true;Access.onEarly=earlyPress;Access.settle(p.access.mode==='dwell'?Math.max(300,(p.access.postSelect||1)*1000):0);if(fkInput)fkInput.focus({preventScroll:true});}
      try{await say();}finally{
        if(version===presentationRun){supportBusy=false;
          if(!done&&S===presentationSession&&!S.ended&&!S.paused){initialPresentation=false;presenting=false;Access.onEarly=null;t0=Date.now();Access.resumePresentation();''')

# ---------- perfils anteriors: la pista auditiva passa a estar desactivada una sola vegada ----------
rep("""/* ===== Boot ===== */""", """/* LECAA 45.4: the focus cue is off unless the adult turns it on. */
const cueOffLoad=Store.load.bind(Store);
Store.load=function(){const result=cueOffLoad();if(this.data&&!this.data.cueDefault454){for(const p of Object.values(this.data.profiles||{})){if(!p.access?.cueAudio)continue;p.access.cueAudio=false;logChange(p,'LECAA 45.4: la pista auditiva en enfocar queda desactivada per defecte. Es pot activar a Accés.','auto');}this.data.cueDefault454=true;this.save();}return result;};

/* ===== Boot ===== */""")

# ---------- versió ----------
rep('content="2026-11-05-contrasenya-v45.3"', 'content="2026-12-18-lector-ocular-v45.4"')
rep('<title>LECAA · v45.3</title>', '<title>LECAA · v45.4</title>')
rep("""'data-lecaa-revision':'guia-v45.3'},'Senzilles · Detallades · ARASAAC · Edició 45.3')""", """'data-lecaa-revision':'guia-v45.4'},'Senzilles · Detallades · ARASAAC · Edició 45.4')""")

# ---------- política CSP: empremta de l'script incrustat ----------
m = re.search(r'<script>(.*?)</script>', s, re.S)
h256 = base64.b64encode(hashlib.sha256(m.group(1).encode()).digest()).decode()
s, n = re.subn(r"'sha256-[A-Za-z0-9+/=]+'", "'sha256-" + h256 + "'", s, count=1)
assert n == 1
open(path, 'w', encoding='utf-8').write(s)
print('fet', len(s))
