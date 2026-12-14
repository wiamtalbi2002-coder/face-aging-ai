HEAD = """<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600&display=swap" rel="stylesheet">"""

CSS = """
:root, .dark {--bg:#0c0c10; --panel:#15151b; --line:#23232c; --muted:#a3a3ad; --amber:#f5a524; --indigo:#7c7cff;}
.gradio-container {max-width: 1320px !important; margin: 0 auto !important; background: var(--bg) !important;
  font-family: Inter, 'Segoe UI', system-ui, sans-serif !important;}
body, .main, .wrap {background: var(--bg) !important;}
footer {display: none !important;}
.mono {font-family: 'JetBrains Mono', Consolas, monospace;}
@keyframes orbit {to {transform: rotate(360deg)}}
@keyframes counter {to {transform: rotate(-360deg)}}
@keyframes rise {from {opacity: 0; transform: translateY(18px)} to {opacity: 1; transform: none}}
@keyframes pulse {0%,100% {opacity: .35} 50% {opacity: 1}}
@keyframes flow {from {background-position: 0 0} to {background-position: 24px 0}}
.rise {animation: rise .8s cubic-bezier(.2,.7,.2,1) both;}
@media (prefers-reduced-motion: reduce) {.rise, .orbit, .counter, .pulse, .flow {animation: none !important;}}

/* brand bar + pill tabs */
#brand {display:flex; align-items:center; justify-content:space-between; padding: 14px 4px 0;}
#brand .logo {display:flex; align-items:center; gap:10px; font-weight:700; font-size:19px; color:#f4f4f6; letter-spacing:-.02em;}
#brand .status {font-size:13px; color:#34d399; display:flex; align-items:center; gap:8px;}
#brand .dot {width:8px; height:8px; border-radius:50%; background:#34d399;}
#nav-tabs > div:first-child {border-bottom: 1px solid var(--line) !important; justify-content: center; gap: 6px; padding-bottom: 10px;}
#nav-tabs button[role="tab"] {border: 0 !important; border-radius: 999px !important; padding: 8px 16px !important;
  color: var(--muted) !important; font-size: 14px !important; background: transparent !important;}
#nav-tabs button[role="tab"][aria-selected="true"] {background: #1c1c24 !important; color: #f4f4f6 !important;}
#nav-tabs button[role="tab"][aria-selected="true"]::after {display: none !important;}

/* landing */
.hero {display:flex; flex-wrap:wrap; gap:48px; align-items:center; padding: 56px 40px 48px;}
.hero .left {flex: 1 1 460px; min-width: 0;}
.pill {display:inline-flex; align-items:center; gap:8px; font-size:13px; color:var(--amber); border:1px solid #3a2e14;
  background:#1a150b; padding:6px 12px; border-radius:999px;}
.pill .pulse {width:6px; height:6px; border-radius:50%; background:var(--amber); animation: pulse 2.4s ease-in-out infinite;}
.hero h1 {margin: 20px 0 0; font-size: clamp(44px,6.4vw,84px); line-height:1.02; letter-spacing:-.045em; font-weight:800; color:#f4f4f6;}
.hero h1 span {color: var(--indigo);}
.hero p.sub {margin: 24px 0 0; max-width: 520px; font-size: 19px; line-height: 1.55; color: var(--muted);}
.stagewrap {flex: 1 1 400px; display:flex; justify-content:center;}
.stage {position:relative; width: 420px; height: 420px; max-width: 100%;}
.stage .track {position:absolute; inset:40px; border-radius:50%; border:1px dashed #2e2e38;}
.orbit {position:absolute; inset:0; }
.sat {position:absolute; width:72px; height:88px; margin:-44px 0 0 -36px;}
.sat .card {width:72px; height:88px; border-radius:16px; border:1px solid #2e2e38; overflow:hidden; display:flex;
  flex-direction:column; align-items:center; justify-content:flex-end;}
.sat .lbl {font-family:'JetBrains Mono',monospace; font-size:11px; color:#d4d4da; padding:3px 0 6px;}
.stage .center {position:absolute; left:50%; top:50%; transform:translate(-50%,-50%); text-align:center;}
.stage .big {font-family:'JetBrains Mono',monospace; font-size:60px; font-weight:600; color:#f4f4f6; line-height:1;}
.stage .cap {margin-top:8px; font-size:12px; color:var(--muted); letter-spacing:.08em; text-transform:uppercase;}
.bento {display:grid; grid-template-columns: repeat(3, minmax(0,1fr)); gap:16px; padding: 0 8px 24px;}
.tile {background:var(--panel); border:1px solid var(--line); border-radius:24px; padding:28px; display:flex; flex-direction:column; gap:12px;}
.tile .k {font-size:13px; font-weight:600; margin:0;}
.tile .v {font-size:52px; font-weight:800; letter-spacing:-.04em; line-height:1; color:#f4f4f6; margin:0;}
.tile p.d {margin:0; color:var(--muted); font-size:15px; line-height:1.5;}
.bars {display:flex; align-items:flex-end; gap:6px; height:60px;}
.bars div {flex:1; background:var(--amber); border-radius:4px;}
#cta button {background: #f4f4f6 !important; color: #0c0c10 !important; border-radius: 14px !important; font-weight: 600 !important;}

/* studio */
.panel {background: var(--panel) !important; border: 1px solid var(--line) !important; border-radius: 22px !important; padding: 18px !important;}
.step {font-size:12px; color:var(--muted); letter-spacing:.08em; font-weight:600; margin: 4px 0 6px;}
.step b {color: var(--amber);}
#go button, #go {background: var(--amber) !important; color: #111 !important; font-weight: 600 !important; border-radius: 14px !important;}
.chips {display:flex; gap:8px; flex-wrap:wrap; margin-bottom:6px;}
.chip {font-family:'JetBrains Mono',monospace; font-size:13px; padding:7px 12px; border-radius:999px; background:#1c1c24; color:#f4f4f6;}
.chip.then {background:#241d0e; color:var(--amber);}
.ai {font-size:12px; color:#8b8b96;}
#strip {background: #0a0a0c !important; border-radius: 16px !important;}
.verify {display:flex; flex-direction:column; gap:18px; color:#f4f4f6;}
.vhead {display:flex; align-items:center; gap:16px;}
.ring {width:92px; height:92px; border-radius:50%; display:flex; align-items:center; justify-content:center; flex:0 0 92px;}
.ring .in {width:78px; height:78px; border-radius:50%; background:var(--panel); display:flex; flex-direction:column; align-items:center; justify-content:center;}
.ring .n {font-family:'JetBrains Mono',monospace; font-size:26px; font-weight:600; line-height:1;}
.ring .s {font-size:10px; color:var(--muted);}
.lab {font-size:12px; color:var(--muted); letter-spacing:.08em; font-weight:600; margin:0 0 8px;}
.meter {height:12px; border-radius:999px; background:#2a2a34; overflow:hidden;}
.meter div {height:100%; background:var(--indigo); border-radius:999px;}
.row {display:flex; align-items:center; gap:8px; font-family:'JetBrains Mono',monospace; font-size:11px; margin:6px 0;}
.row .a {width:42px; color:var(--muted);}
.row .t {position:relative; flex:1; height:8px; background:#22222a; border-radius:999px;}
.row .t .f {position:absolute; left:0; top:0; bottom:0; border-radius:999px;}
.row .t .m {position:absolute; top:-3px; bottom:-3px; width:2px; background:#f4f4f6;}
.row .r {width:30px; text-align:right; color:#f4f4f6;}

/* results: light screen */
#results-screen {background:#f5f5f7 !important; border-radius:28px; padding: 40px 28px !important; color:#1d1d1f;}
.rtitle {display:flex; justify-content:space-between; align-items:flex-end; flex-wrap:wrap; gap:16px; margin-bottom:24px;}
.rtitle h1 {margin:8px 0 0; font-size:clamp(34px,4.6vw,52px); letter-spacing:-.04em; line-height:1.05; font-weight:800; color:#1d1d1f;}
.rtitle p {margin:0; max-width:400px; font-size:16px; line-height:1.55; color:#6e6e73;}
.kpis {display:grid; grid-template-columns: repeat(4, minmax(0,1fr)); gap:14px; margin-bottom:18px;}
.kpi {background:#fff; border-radius:22px; padding:24px;}
.kpi .l {margin:0; font-size:14px; color:#6e6e73;}
.kpi .v {margin:10px 0 4px; font-size:42px; font-weight:800; letter-spacing:-.04em; color:#1d1d1f;}
.kpi .v small {font-size:21px; color:#8e8e93;}
.kpi .g {margin:0; font-size:14px; font-weight:600; color:#047857;} .kpi .w {margin:0; font-size:14px; font-weight:600; color:#b45309;}
.rgrid {display:flex; flex-wrap:wrap; gap:14px;}
.chart {flex: 999 1 520px; background:#fff; border-radius:22px; padding:26px; color:#1d1d1f;}
.chart h2, .dark h2 {margin:0; font-size:22px; letter-spacing:-.02em;}
.legend {display:flex; gap:18px; font-size:13px; color:#6e6e73; margin:14px 0;}
.sw {display:inline-block; width:12px; height:12px; border-radius:3px; margin-right:6px; vertical-align:-1px;}
.pr {display:flex; align-items:center; gap:14px; margin:14px 0;}
.pr .who {width:110px;} .pr .who b {font-family:'JetBrains Mono',monospace; font-size:14px;} .pr .who span {display:block; font-size:12px; color:#6e6e73;}
.pr .bars2 {flex:1; display:flex; flex-direction:column; gap:6px;}
.pr .bar {display:flex; align-items:center; gap:8px; font-family:'JetBrains Mono',monospace; font-size:12px;}
.pr .bar div {height:14px; border-radius:4px;}
.pr .win {width:80px; text-align:right; font-size:12px; font-weight:600;}
.dark {flex: 1 1 300px; background:#1d1d1f; color:#f5f5f7; border-radius:22px; padding:26px; display:flex; flex-direction:column; gap:14px;}
.fix {background:#2c2c30; border-radius:16px; padding:16px; font-size:13px;}
.fix b {color:#34d399;}
#metric {background: transparent !important; border: 0 !important;}
#grids {background:#fff !important; border-radius:22px !important; margin-top:14px;}

/* trust */
.thead {display:flex; flex-wrap:wrap; gap:32px; align-items:flex-end; padding: 48px 8px 28px;}
.thead h1 {flex:1 1 520px; margin:0; font-size:clamp(38px,5.4vw,66px); line-height:1.04; letter-spacing:-.045em; font-weight:800; color:#f4f4f6;}
.thead h1 span {color: var(--muted);}
.thead p {flex:1 1 320px; margin:0; font-size:17px; line-height:1.6; color:var(--muted);}
#stages {background: transparent !important; border: 0 !important;}
#stages .wrap {gap: 10px !important;}
#stages label {flex: 1 1 160px; min-height: 64px; border-radius: 16px !important; background: var(--panel) !important;
  border: 1.5px solid var(--line) !important; font-size: 16px !important; font-weight: 600 !important;}
#stages label.selected {border-color: var(--amber) !important; background: #1d180c !important;}
.flowline {height:2px; margin: 4px 8px 14px; background: repeating-linear-gradient(90deg,var(--amber) 0 8px,transparent 8px 16px);
  background-size: 24px 2px; animation: flow 1.2s linear infinite;}
.detail {background:var(--panel); border:1px solid var(--line); border-radius:22px; padding:26px; display:flex; flex-wrap:wrap; gap:26px; color:#f4f4f6;}
.detail .dl {flex:1 1 360px;} .detail .dl p {margin:10px 0 0; font-size:19px; line-height:1.5;}
.detail .meta {flex:1 1 260px; font-size:14px;}
.detail .meta div {display:flex; justify-content:space-between; border-bottom:1px solid var(--line); padding:10px 0;}
.detail .meta span {color:var(--muted);}
.two {display:grid; grid-template-columns: repeat(2, minmax(0,1fr)); gap:16px; margin-top:16px;}
.list h2 {margin:0 0 14px; font-size:26px; letter-spacing:-.03em; color:#f4f4f6;}
.li {display:flex; gap:14px; margin:14px 0;} .li p {margin:0;} .li .t {font-size:16px; font-weight:600; color:#f4f4f6;}
.li .d {margin-top:4px; font-size:14px; line-height:1.55; color:var(--muted);}
.law {border:1px solid var(--line); border-radius:22px; padding:26px; margin-top:16px; color:#f4f4f6;}
.law .k {margin:0; font-size:13px; font-weight:600; color:var(--indigo);}
.law p.b {margin:8px 0 0; font-size:17px; line-height:1.55;}
@media (max-width: 900px) {.bento, .kpis, .two {grid-template-columns: 1fr;}}
"""

CLOCK = ('<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="#f5a524" stroke-width="2" '
         'stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>')

BRAND = f"""<div id="brand"><div class="logo">{CLOCK}Chronos</div>
<div class="status"><span class="dot"></span>Offline · models on this laptop</div></div>"""

AGES = [0, 10, 20, 30, 40, 50, 60, 70, 80]


def _silhouette(a, size=56):
    g = max(0.0, min(1.0, (a - 30) / 50))
    v = int(58 + g * 120)
    tone = f"rgb({v},{v},{v + 12})"
    head = 15 if a < 10 else 12
    return (f'<svg viewBox="0 0 72 70" width="{size}" height="{int(size * 0.97)}" aria-hidden="true">'
            f'<circle cx="36" cy="24" r="{head}" fill="{tone}"/><path d="M8 70c4-18 16-24 28-24s24 6 28 24z" fill="{tone}"/></svg>')


def _orbit():
    import math
    out = []
    for i, a in enumerate(AGES):
        t = i / len(AGES) * 2 * math.pi - math.pi / 2
        x, y = 50 + 44 * math.cos(t), 50 + 44 * math.sin(t)
        bg = "#2a2316" if a < 10 else ("#1d1d2e" if a > 55 else "#1f1f27")
        out.append(f'<div class="sat" style="left:{x:.1f}%;top:{y:.1f}%"><div class="card" '
                   f'style="background:linear-gradient(180deg,#1c1c24,{bg})">{_silhouette(a)}'
                   f'<span class="lbl">{"child" if a < 10 else a}</span></div></div>')
    return "".join(out)


LANDING = f"""
<div class="hero">
 <div class="left">
  <span class="pill rise"><span class="pulse"></span>Master's project · EMSI × Université Côte d'Azur</span>
  <h1 class="rise" style="animation-delay:.08s">One photo.<br>Every age<br><span>you'll ever be.</span></h1>
  <p class="sub rise" style="animation-delay:.16s">Chronos estimates your age, renders your face from childhood to eighty
  inside your own photo, and checks every frame with a second AI.</p>
 </div>
 <div class="stagewrap"><div class="stage"><div class="track"></div>
  <div class="orbit">{_orbit()}</div>
  <div class="center"><div class="big">0→80</div><div class="cap">nine decades · one face</div></div>
 </div></div>
</div>
"""

BENTO = """
<div class="bento">
 <div class="tile"><p class="k" style="color:#7c7cff">PERSONALIZED</p><p class="v">+53%</p>
  <p class="d">closer to the person's real older face than a generic model (identity 0.249 → 0.381).</p></div>
 <div class="tile"><p class="k" style="color:#f5a524">SELF-CORRECTING</p>
  <div class="bars"><div style="height:9%;opacity:.35"></div><div style="height:19%;opacity:.42"></div><div style="height:27%;opacity:.49"></div>
  <div style="height:35%;opacity:.56"></div><div style="height:50%;opacity:.63"></div><div style="height:59%;opacity:.7"></div>
  <div style="height:69%;opacity:.77"></div><div style="height:79%;opacity:.84"></div><div style="height:88%;opacity:.91"></div></div>
  <p class="d">A second AI reads every frame's age and regenerates any that miss by more than 4 years.</p></div>
 <div class="tile"><p class="k" style="color:#34d399">PRIVATE BY DESIGN</p>
  <svg viewBox="0 0 24 24" width="44" height="44" fill="none" stroke="#34d399" stroke-width="1.5" stroke-linecap="round"
  stroke-linejoin="round" aria-hidden="true"><rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg>
  <p class="d">Runs offline on a laptop. Consent first, nothing stored, every output labelled AI-generated.</p></div>
</div>
"""

IDLE_VERIFY = """<div class="verify"><div class="vhead">
<div class="ring" style="background:conic-gradient(#2a2a34 100%,#2a2a34 0)"><div class="in"><span class="n">--</span><span class="s">looks</span></div></div>
<div><p class="lab">VERIFICATION</p><p style="margin:0;font-size:15px;color:#a3a3ad">Run the time machine to see<br>how each frame scores.</p></div></div></div>"""


def verify_html(target, looks, ident, rows, est_now):
    err = abs(looks - target)
    ok = err <= 4
    pct = int(min(100, looks / 80 * 100))
    tl = "child" if target < 10 else str(target)
    msg = "within 4 years" if ok else f"off by {err:.0f} years"
    color = "#34d399" if ok else "#f5a524"
    same = " · same person" if ident >= 0.363 else ""
    bars = []
    for a, lk in rows:
        c = "#34d399" if abs(lk - a) <= 4 else "#f5a524"
        bars.append(f'<div class="row"><span class="a">{"child" if a < 10 else a}</span><div class="t">'
                    f'<div class="f" style="width:{min(100, lk / 80 * 100):.0f}%;background:{c}"></div>'
                    f'<div class="m" style="left:{a / 80 * 100:.0f}%"></div></div><span class="r">{lk:.0f}</span></div>')
    return f"""<div class="verify">
<div class="vhead"><div class="ring" style="background:conic-gradient(#f5a524 {pct}%,#2a2a34 0)">
<div class="in"><span class="n">{looks:.0f}</span><span class="s">looks</span></div></div>
<div><p class="lab">VERIFICATION</p><p style="margin:0;font-size:15px;line-height:1.45">Target <b class="mono">{tl}</b> ·
MiVOLO reads <b class="mono">{looks:.0f}</b><br><span style="color:{color}">{msg}</span></p></div></div>
<div><p class="lab">IDENTITY · STILL YOU?</p><div class="meter"><div style="width:{ident * 100:.0f}%"></div></div>
<div class="mono" style="display:flex;justify-content:space-between;font-size:12px;color:#a3a3ad;margin-top:6px">
<span>{ident:.3f}{same}</span><span>same person ≥ 0.363</span></div></div>
<div><p class="lab">TARGET vs LOOKS · ALL DECADES</p>{''.join(bars)}
<p style="margin:8px 0 0;font-size:11px;color:#8b8b96">White tick = target. You now: ≈{est_now:.0f} (± 5).</p></div></div>"""


PEOPLE = [("p048", "man", .315, .433, 7.4, .9), ("p047", "woman", .229, .369, 7.3, 5.5),
          ("p062", "woman", .162, .384, 2.1, 4.5), ("p013", "man · dark photo", .302, .242, 4.4, 16.2),
          ("p039", "woman · halftone", .266, .160, 3.8, 20.5)]


def results_html(metric="Identity ↑"):
    is_id = metric.startswith("Identity")
    mx = 0.5 if is_id else 22
    rows = []
    for pid, who, iS, iP, aS, aP in PEOPLE:
        s, p = (iS, iP) if is_id else (aS, aP)
        better = p > s if is_id else p < s
        fmt = (lambda v: f"{v:.3f}") if is_id else (lambda v: f"{v:.1f} y")
        rows.append(f"""<div class="pr"><div class="who"><b>{pid}</b><span>{who}</span></div><div class="bars2">
<div class="bar"><div style="width:{s / mx * 85:.0f}%;background:#c7c7cc"></div><span style="color:#6e6e73">{fmt(s)}</span></div>
<div class="bar"><div style="width:{p / mx * 85:.0f}%;background:#4f46e5"></div><b>{fmt(p)}</b></div></div>
<span class="win" style="color:{'#047857' if better else '#b45309'}">{'SelfAge ✓' if better else 'SAM'}</span></div>""")
    return f"""
<div class="rtitle"><div><p style="margin:0;font-size:14px;font-weight:600;color:#4f46e5">EVALUATION · FG-NET · 5 PEOPLE · 24 AGES</p>
<h1>Personalized aging looks<br>like the real person.</h1></div>
<p>Each model saw one teenage photo. Its output was compared with the person's <b style="color:#1d1d1f">real photo</b> at that age.</p></div>
<div class="kpis">
<div class="kpi"><p class="l">Identity vs real photo</p><p class="v"><small>0.249 →</small> 0.381</p><p class="g">+53% with personalization</p></div>
<div class="kpi"><p class="l">SelfAge better in</p><p class="v">21<small> / 24</small></p><p class="g">p = 0.0002 · permutation test</p></div>
<div class="kpi"><p class="l">Recognised as same person</p><p class="v"><small>4 →</small> 14<small> / 24</small></p><p class="g">SFace cosine ≥ 0.363</p></div>
<div class="kpi"><p class="l">Age error (trade-off)</p><p class="v"><small>3.8 →</small> 6.6<small> yrs</small></p><p class="w">not significant · p = 0.094</p></div>
</div>
<div class="rgrid">
<div class="chart"><h2>Per person</h2><p style="margin:4px 0 0;font-size:13px;color:#6e6e73">Raw input photos, before cleaning · {metric}</p>
<div class="legend"><span><span class="sw" style="background:#c7c7cc"></span>SAM · generic</span>
<span><span class="sw" style="background:#4f46e5"></span>SelfAge · personalized</span></div>{''.join(rows)}</div>
<div class="dark"><p style="margin:0;font-size:13px;font-weight:600;color:#f5a524">INPUT QUALITY STUDY</p><h2>Two failures, one cause</h2>
<p style="margin:0;font-size:14px;line-height:1.55;color:#c7c7cc">039 was a printed halftone photo, 013 was very dark.
Cleaning the input, without retraining:</p>
<div class="fix"><b style="color:#f5f5f7" class="mono">p039 · descreen</b><br>Age error 20.5 → <b>8.9</b> · Identity 0.160 → <b>0.415</b></div>
<div class="fix"><b style="color:#f5f5f7" class="mono">p013 · contrast</b><br>Age error 16.2 → <b>11.6</b> · Identity 0.242 → <b>0.317</b></div>
<p style="margin:0;font-size:13px;color:#a1a1a6">Overall SelfAge: age error 9.95 → 6.57, identity 0.312 → 0.381, same person 11 → 14 / 24.</p></div>
</div>"""


STAGES = [
    ("01 Detect", "YuNet", "Apache-2.0 (OpenCV Zoo)", "CPU · milliseconds",
     "Finds the largest face and its five landmarks: eyes, nose tip and mouth corners."),
    ("02 Estimate", "MiVOLO v2", "CC BY-NC 4.0", "CPU · about 1 s",
     "Reads the current age from face and body together, shown as a ±5-year range rather than one number."),
    ("03 Age", "SAM · SelfAge", "MIT · MIT", "CPU · about 5 s per decade",
     "SAM renders the face at 1024 px for each target age. SelfAge, trained on three photos of a person, gives the personalized version."),
    ("04 Paste back", "BiSeNet face parser", "MIT (facexlib)", "CPU · under 1 s",
     "Only skin, brows, eyes, nose and lips are replaced. Hair, hijab, clothes and background stay original; colour is matched."),
    ("05 Verify", "MiVOLO + SFace", "CC BY-NC · Apache-2.0", "CPU · about 1 s",
     "Each frame is re-aged by MiVOLO; any frame off by more than 4 years is regenerated. SFace checks it still looks like you."),
]
STAGE_NAMES = [s[0] for s in STAGES]

TRUST_HEAD = """<div class="thead"><h1>How Chronos works,<br><span>and what it can't do.</span></h1>
<p>Five models, one pipeline, all running on a laptop CPU. Pick a stage to see what it does and which model powers it.</p></div>
<div class="flowline"></div>"""


def stage_html(name):
    n, m, lic, run, d = next(s for s in STAGES if s[0] == name)
    return f"""<div class="detail"><div class="dl"><p class="mono" style="margin:0;font-size:13px;color:#f5a524">STAGE {n.upper()}</p>
<p>{d}</p></div><div class="meta"><div><span>Model</span>{m}</div><div><span>Licence</span>{lic}</div>
<div style="border:0"><span>Runs on</span>{run}</div></div></div>"""


def _li(icon_path, color, t, d):
    return (f'<div class="li"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="{color}" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="flex:0 0 22px;margin-top:2px">'
            f'<path d="{icon_path}"/></svg><div><p class="t">{t}</p><p class="d">{d}</p></div></div>')


OK, WARN = "M20 6 9 17l-5-5", "M12 9v4m0 4h.01M10.3 3.9 2.5 17.5A2 2 0 0 0 4.2 20.5h15.6a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0Z"
TRUST_BODY = f"""<div class="two">
<div class="tile list"><h2>Principles</h2>
{_li(OK, '#34d399', 'Consent before processing', 'Nothing runs until the user confirms the face is theirs or they have permission.')}
{_li(OK, '#34d399', 'Nothing stored', 'Photos stay in memory and disappear when the app closes.')}
{_li(OK, '#34d399', 'Always labelled', 'Every output says AI-generated: a plausible appearance, never a prediction.')}
{_li(OK, '#34d399', 'Private photos stay private', 'No family photos were used; heredity was explored only on public research data.')}</div>
<div class="tile list"><h2>Known limits</h2>
{_li(WARN, '#f5a524', 'Babies are hard', 'Every model struggles under age 5; outputs below 10 are labelled childhood.')}
{_li(WARN, '#f5a524', 'Small evaluation', '5 people and 24 target ages: significant for identity, too small for broad claims.')}
{_li(WARN, '#f5a524', 'Input quality matters', 'Dark or printed photos degrade results; lighting is corrected automatically.')}
{_li(WARN, '#f5a524', 'Genes and lifestyle are invisible', 'A photo cannot show health, smoking or sun, so the future face is one plausible version.')}</div>
</div>
<div class="law"><p class="k">EU AI ACT · ARTICLE 50</p><p class="b">AI-generated images must be disclosed and machine-readably
marked. Chronos labels every frame visibly today; an invisible watermark and C2PA credentials are next.</p>
<p style="margin:10px 0 0;font-size:13px;color:#8b8b96">Coursework only, not for commercial use. MiVOLO v2 and FG-NET are
licensed for non-commercial research.</p></div>"""

