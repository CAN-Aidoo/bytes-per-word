"""Fig. 1, Fig. 2 and Table 1 (PROTOCOL 9) from analysis/tables/analysis_results.json. Standard library only (SVG and LaTeX text), deterministic.

  figures/fig1_pred_vs_meas.svg   predicted vs measured tok/s, log-log, bytes (filled) and FLOPs F1 (open), Host A circles, Host B squares, +-20% band
  figures/fig2_ratios.svg         Q2 pairs: measured ratio R vs predicted R_B (bytes) and 1 (FLOPs); Q3 is dropped, so no right panel
  paper/table1.tex                host constants, rho, V7, cell counts, Q1 and Q2 outcomes
The calibration cell is marked in Fig. 2 only (it is excluded from Q1 and so absent from Fig. 1).
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("BPW_ROOT") or os.path.dirname(HERE)
W, H, M = 520, 420, 60


def _scale(lo, hi):
    a, b = math.log10(lo), math.log10(hi)
    return lambda v: (math.log10(v) - a) / (b - a)


def _svg(body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="sans-serif" font-size="11">'
            f'<title>{title}</title><rect width="{W}" height="{H}" fill="white"/>{body}</svg>')


def _axes(lo, hi, xl, yl):
    s = []
    s.append(f'<rect x="{M}" y="{M/2}" width="{W-1.5*M}" height="{H-1.5*M}" fill="none" stroke="#444"/>')
    d = int(math.floor(math.log10(lo)))
    while 10 ** d <= hi:
        v = 10 ** d
        if lo <= v <= hi:
            f = _scale(lo, hi)(v)
            x, y = M + f * (W - 1.5 * M), H - M - f * (H - 1.5 * M)
            s.append(f'<text x="{x:.1f}" y="{H-M+14}" text-anchor="middle">{v:g}</text><text x="{M-6}" y="{y+4:.1f}" text-anchor="end">{v:g}</text>')
        d += 1
    s.append(f'<text x="{W/2}" y="{H-12}" text-anchor="middle">{xl}</text><text x="14" y="{H/2}" transform="rotate(-90 14 {H/2})" text-anchor="middle">{yl}</text>')
    return "".join(s)


def _pt(sc, x, y):
    return M + sc(x) * (W - 1.5 * M), H - M - sc(y) * (H - 1.5 * M)


def fig1(res):
    pts = [(h, c["y"], c["pred_bytes"], c["pred_flops_F1"]) for h in "AB" for c in res["Q1"][h]["cells"].values()]
    vals = [v for p in pts for v in p[1:]] or [1, 10]
    lo, hi = 10 ** math.floor(math.log10(min(vals) * 0.8)), 10 ** math.ceil(math.log10(max(vals) * 1.2))
    sc = _scale(lo, hi)
    b = _axes(lo, hi, "measured tok/s", "predicted tok/s")
    x0, y0 = _pt(sc, lo, lo); x1, y1 = _pt(sc, hi, hi)
    b += f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="#444"/>'
    for k, dash in ((1.2, "4 3"), (0.8, "4 3")):
        a, c = _pt(sc, lo, min(max(lo * k, lo), hi)), _pt(sc, hi / k if k > 1 else hi, hi if k > 1 else hi * k)
        xa, ya = _pt(sc, lo, lo * k) if lo * k <= hi else (x0, y0)
        xb, yb = _pt(sc, hi / k, hi) if k > 1 else _pt(sc, hi, hi * k)
        b += f'<line x1="{xa:.1f}" y1="{ya:.1f}" x2="{xb:.1f}" y2="{yb:.1f}" stroke="#888" stroke-dasharray="{dash}"/>'
    for h, y, pb, pf in pts:
        for pred, filled in ((pb, True), (pf, False)):
            x, yy = _pt(sc, y, min(max(pred, lo), hi))
            fill = "#1b6" if filled else "none"
            sh = f'<circle cx="{x:.1f}" cy="{yy:.1f}" r="4"' if h == "A" else f'<rect x="{x-4:.1f}" y="{yy-4:.1f}" width="8" height="8"'
            b += f'{sh} fill="{fill}" stroke="#1b6" stroke-width="1.5"/>' if filled else f'{sh} fill="none" stroke="#c40" stroke-width="1.5"/>'
    b += '<text x="70" y="22" fill="#1b6">filled: bytes</text><text x="150" y="22" fill="#c40">open: FLOPs (F1)</text><text x="260" y="22">circle: Host A, square: Host B, dashed: +-20%</text>'
    return _svg(b, "Fig. 1 predicted vs measured tok/s")


def fig2(res):
    us = res["Q2"]["units"]
    rs = [u["R"] for u in us] + [u["R_B"] for u in us] + [1.0]
    lo, hi = 10 ** math.floor(math.log10(min(rs) * 0.8)), 10 ** math.ceil(math.log10(max(rs) * 1.2))
    sc = _scale(lo, hi)
    b = _axes(lo, hi, "pair", "tok/s ratio (lower-bit / higher-bit)")
    n = max(len(us), 1)
    for i, u in enumerate(us):
        x = M + (i + 0.5) / n * (W - 1.5 * M)
        yv = lambda v: H - M - sc(v) * (H - 1.5 * M)
        b += f'<circle cx="{x:.1f}" cy="{yv(u["R"]):.1f}" r="4" fill="#222"/><rect x="{x-4:.1f}" y="{yv(u["R_B"])-4:.1f}" width="8" height="8" fill="none" stroke="#1b6" stroke-width="1.5"/><line x1="{x-8:.1f}" y1="{yv(1.0):.1f}" x2="{x+8:.1f}" y2="{yv(1.0):.1f}" stroke="#c40" stroke-width="2"/>'
        b += f'<text x="{x:.1f}" y="{H-M+28}" text-anchor="middle" font-size="9">{u["host"]} {u["model"][6:]} {u["pair"]}</text>'
    b += '<text x="70" y="22">dot: measured</text><text x="150" y="22" fill="#1b6">square: bytes prediction</text><text x="300" y="22" fill="#c40">bar: FLOPs prediction (1)</text>'
    return _svg(b, "Fig. 2 quantisation-ratio test (Q3 dropped)")


def table1(res):
    k, q1, q3, q2 = res["constants"], res["Q1"], res["Q3"], res["Q2"]["primary"]
    f = lambda x: "n/a" if x is None else f"{x:.1f}"
    r = ["\\begin{tabular}{lrr}", "\\hline", " & Host A & Host B \\\\", "\\hline",
         f"B1 (GB/s) & {k['A']['B1']/1e9:.2f} & {k['B']['B1']/1e9:.2f} \\\\",
         f"B2 (GB/s) & {k['A']['B2']/1e9:.2f} & {k['B']['B2']/1e9:.2f} \\\\",
         f"F1 (GFLOP/s) & {k['A']['F1']/1e9:.1f} & {k['B']['F1']/1e9:.1f} \\\\",
         f"F2 (GFLOP/s) & {k['A']['F2']/1e9:.1f} & {k['B']['F2']/1e9:.1f} \\\\",
         f"cells planned / completed & {q1['A']['planned_eligible']} / {q1['A']['completed']} & {q1['B']['planned_eligible']} / {q1['B']['completed']} \\\\",
         f"DNF / failed / skipped & {len(q1['A']['dnf'])} / {len(q1['A']['failed'])} / {len(q1['A']['skipped'])} & {len(q1['B']['dnf'])} / {len(q1['B']['failed'])} / {len(q1['B']['skipped'])} \\\\",
         f"MAPE bytes (\\%) & {f(q1['A'].get('mape_bytes_pct'))} & {f(q1['B'].get('mape_bytes_pct'))} \\\\",
         f"Q1 outcome & {q1['A']['decision'].replace('_', ' ')} & {q1['B']['decision'].replace('_', ' ')} \\\\", "\\hline", "\\end{tabular}", "",
         f"% rho = {q3['rho']:.3f}, rho2 = {q3['rho2']:.3f}; Q3 dropped = {q3['dropped']}; V7 pass = {q3['V7']['pass']}; Q2 n = {q2['n']}, decision = {q2['decision']}"]
    return "\n".join(r) + "\n"


if __name__ == "__main__":
    import sys
    p = os.path.join(ROOT, "analysis", "tables", "analysis_results.json")
    if not os.path.exists(p):
        sys.exit("analysis/tables/analysis_results.json missing: run analyse.py first")
    res = json.load(open(p))
    os.makedirs(os.path.join(ROOT, "figures"), exist_ok=True)
    open(os.path.join(ROOT, "figures", "fig1_pred_vs_meas.svg"), "w").write(fig1(res))
    open(os.path.join(ROOT, "figures", "fig2_ratios.svg"), "w").write(fig2(res))
    open(os.path.join(ROOT, "paper", "table1.tex"), "w").write(table1(res))
    print("wrote figures/fig1_pred_vs_meas.svg, figures/fig2_ratios.svg, paper/table1.tex")
