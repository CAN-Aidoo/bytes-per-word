"""Fig. 1, Fig. 2 and Table 1 (PROTOCOL 9) from analysis/tables/analysis_results.json. Standard library only, deterministic.

  figures/pred_vs_measured.(pdf|svg)   predicted vs measured tok/s, log-log; bytes filled, FLOPs (F1) open; Host A circles, Host B squares; +-20% band
  figures/ratio_tests.(pdf|svg)        Q2 pairs: measured ratio vs bytes prediction R_B and FLOPs prediction 1 (Q3 is dropped, so no cross-machine panel)
  paper/table1.tex                     host constants, cell counts, Q1 outcome
Each figure is built once from drawing primitives and written both as SVG and as a small hand-made vector PDF (Helvetica, no dependencies).
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("BPW_ROOT") or os.path.dirname(HERE)
W, H, M = 520, 420, 60
GREEN, RED, GREY, BLACK = (0.1, 0.6, 0.4), (0.8, 0.25, 0.0), (0.5, 0.5, 0.5), (0.1, 0.1, 0.1)


# primitives: ("line", x1, y1, x2, y2, color, width, dash) ("rect", x, y, w, h, stroke, fill, width) ("circle", cx, cy, r, stroke, fill, width)
#             ("text", x, y, string, size, color, anchor, rotate)
class Canvas:
    def __init__(self):
        self.p = []

    def line(self, x1, y1, x2, y2, c=BLACK, w=1, dash=None):
        self.p.append(("line", x1, y1, x2, y2, c, w, dash))

    def rect(self, x, y, w, h, stroke=BLACK, fill=None, width=1):
        self.p.append(("rect", x, y, w, h, stroke, fill, width))

    def circle(self, x, y, r, stroke=BLACK, fill=None, width=1):
        self.p.append(("circle", x, y, r, stroke, fill, width))

    def text(self, x, y, s, size=11, c=BLACK, anchor="start", rot=0):
        self.p.append(("text", x, y, s, size, c, anchor, rot))

    def svg(self):
        col = lambda c: "none" if c is None else "#%02x%02x%02x" % tuple(int(255 * v) for v in c)
        o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="sans-serif"><rect width="{W}" height="{H}" fill="white"/>']
        for q in self.p:
            if q[0] == "line":
                d = f' stroke-dasharray="{q[7]}"' if q[7] else ""
                o.append(f'<line x1="{q[1]:.1f}" y1="{q[2]:.1f}" x2="{q[3]:.1f}" y2="{q[4]:.1f}" stroke="{col(q[5])}" stroke-width="{q[6]}"{d}/>')
            elif q[0] == "rect":
                o.append(f'<rect x="{q[1]:.1f}" y="{q[2]:.1f}" width="{q[3]:.1f}" height="{q[4]:.1f}" stroke="{col(q[5])}" fill="{col(q[6])}" stroke-width="{q[7]}"/>')
            elif q[0] == "circle":
                o.append(f'<circle cx="{q[1]:.1f}" cy="{q[2]:.1f}" r="{q[3]}" stroke="{col(q[4])}" fill="{col(q[5])}" stroke-width="{q[6]}"/>')
            else:
                t = q[3].replace("&", "&amp;").replace("<", "&lt;")
                tr = f' transform="rotate({-q[7]} {q[1]:.1f} {q[2]:.1f})"' if q[7] else ""
                o.append(f'<text x="{q[1]:.1f}" y="{q[2]:.1f}" font-size="{q[4]}" fill="{col(q[5])}" text-anchor="{q[6]}"{tr}>{t}</text>')
        return "".join(o) + "</svg>"

    def pdf(self):
        ops = []
        c = lambda col: "%.3f %.3f %.3f" % col
        for q in self.p:
            if q[0] == "line":
                d = f"[{q[7].replace(' ', ' ')}] 0 d " if q[7] else "[] 0 d "
                ops.append(f"{c(q[5])} RG {q[6]} w {d}{q[1]:.2f} {H-q[2]:.2f} m {q[3]:.2f} {H-q[4]:.2f} l S")
            elif q[0] == "rect":
                paint = ("B" if q[6] else "S")
                ops.append(f"{c(q[5])} RG {c(q[6]) if q[6] else '0 0 0'} rg {q[7]} w [] 0 d {q[1]:.2f} {H-q[2]-q[4]:.2f} {q[3]:.2f} {q[4]:.2f} re {paint}")
            elif q[0] == "circle":
                x, y, r, k = q[1], H - q[2], q[3], 0.5523 * q[3]
                path = (f"{x+r:.2f} {y:.2f} m {x+r:.2f} {y+k:.2f} {x+k:.2f} {y+r:.2f} {x:.2f} {y+r:.2f} c {x-k:.2f} {y+r:.2f} {x-r:.2f} {y+k:.2f} {x-r:.2f} {y:.2f} c "
                        f"{x-r:.2f} {y-k:.2f} {x-k:.2f} {y-r:.2f} {x:.2f} {y-r:.2f} c {x+k:.2f} {y-r:.2f} {x+r:.2f} {y-k:.2f} {x+r:.2f} {y:.2f} c")
                ops.append(f"{c(q[4])} RG {c(q[5]) if q[5] else '0 0 0'} rg {q[6]} w [] 0 d {path} {'B' if q[5] else 'S'}")
            else:
                s = q[3].replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
                x = q[1] - (len(q[3]) * q[4] * 0.5 * 0.5 if q[6] == "middle" else len(q[3]) * q[4] * 0.5 if q[6] == "end" else 0)
                if q[7]:
                    a = math.radians(q[7]); cs, sn = math.cos(a), math.sin(a)
                    tm = f"{cs:.4f} {sn:.4f} {-sn:.4f} {cs:.4f} {q[1]:.2f} {H-q[2]-len(q[3]) * q[4] * 0.25:.2f} Tm"
                else:
                    tm = f"1 0 0 1 {x:.2f} {H-q[2]:.2f} Tm"
                ops.append(f"BT /F1 {q[4]} Tf {c(q[5])} rg {tm} ({s}) Tj ET")
        stream = ("\n".join(ops)).encode("latin-1", "replace")
        objs = [b"<< /Type /Catalog /Pages 2 0 R >>", b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
                f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {W} {H}] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>".encode(),
                b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream", b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
        out, offs = b"%PDF-1.4\n", []
        for i, o in enumerate(objs, 1):
            offs.append(len(out)); out += f"{i} 0 obj\n".encode() + o + b"\nendobj\n"
        xr = len(out)
        out += f"xref\n0 {len(objs)+1}\n0000000000 65535 f \n".encode() + b"".join(f"{x:010d} 00000 n \n".encode() for x in offs)
        return out + f"trailer\n<< /Size {len(objs)+1} /Root 1 0 R >>\nstartxref\n{xr}\n%%EOF\n".encode()


def _scale(lo, hi):
    a, b = math.log10(lo), math.log10(hi)
    return lambda v: (math.log10(v) - a) / (b - a)


def _axes(cv, lo, hi, xl, yl):
    cv.rect(M, M / 2, W - 1.5 * M, H - 1.5 * M, stroke=BLACK)
    d = int(math.floor(math.log10(lo)))
    sc = _scale(lo, hi)
    while 10 ** d <= hi:
        v = 10 ** d
        if lo <= v <= hi:
            f = sc(v)
            cv.text(M + f * (W - 1.5 * M), H - M + 14, f"{v:g}", anchor="middle")
            cv.text(M - 6, H - M - f * (H - 1.5 * M) + 4, f"{v:g}", anchor="end")
        d += 1
    cv.text(W / 2, H - 12, xl, anchor="middle")
    cv.text(14, H / 2, yl, anchor="middle", rot=90)


def _pt(sc, x, y):
    return M + sc(x) * (W - 1.5 * M), H - M - sc(y) * (H - 1.5 * M)


def fig1(res):
    pts = [(h, c["y"], c["pred_bytes"], c["pred_flops_F1"]) for h in "AB" for c in res["Q1"][h]["cells"].values()]
    vals = [v for p in pts for v in p[1:]] or [1, 10]
    lo, hi = 10 ** math.floor(math.log10(min(vals) * 0.8)), 10 ** math.ceil(math.log10(max(vals) * 1.2))
    sc = _scale(lo, hi)
    cv = Canvas()
    _axes(cv, lo, hi, "measured tok/s", "predicted tok/s")
    cv.line(*_pt(sc, lo, lo), *_pt(sc, hi, hi))
    for k in (1.2, 0.8):
        x0 = max(lo, lo / k) if k < 1 else lo
        x1 = hi / k if k > 1 else hi
        x0 = lo if k > 1 else lo / k
        cv.line(*_pt(sc, max(x0, lo), max(x0, lo) * k), *_pt(sc, min(x1, hi), min(x1, hi) * k), c=GREY, dash="4 3")
    for h, y, pb, pf in pts:
        for pred, filled in ((pb, True), (pf, False)):
            x, yy = _pt(sc, y, min(max(pred, lo), hi))
            col = GREEN if filled else RED
            if h == "A":
                cv.circle(x, yy, 4, stroke=col, fill=col if filled else None, width=1.5)
            else:
                cv.rect(x - 4, yy - 4, 8, 8, stroke=col, fill=col if filled else None, width=1.5)
    cv.text(70, 22, "filled: bytes", c=GREEN); cv.text(150, 22, "open: FLOPs (F1)", c=RED)
    cv.text(260, 22, "circle: Host A, square: Host B, dashed: +-20%")
    return cv


def fig2(res):
    us = res["Q2"]["units"]
    rs = [u["R"] for u in us] + [u["R_B"] for u in us] + [1.0]
    lo, hi = 10 ** math.floor(math.log10(min(rs) * 0.8)), 10 ** math.ceil(math.log10(max(rs) * 1.2))
    sc = _scale(lo, hi)
    cv = Canvas()
    _axes(cv, lo, hi, "pair", "tok/s ratio (lower-bit / higher-bit)")
    n = max(len(us), 1)
    yv = lambda v: H - M - sc(v) * (H - 1.5 * M)
    for i, u in enumerate(us):
        x = M + (i + 0.5) / n * (W - 1.5 * M)
        cv.circle(x, yv(u["R"]), 4, stroke=BLACK, fill=BLACK)
        cv.rect(x - 4, yv(u["R_B"]) - 4, 8, 8, stroke=GREEN, width=1.5)
        cv.line(x - 8, yv(1.0), x + 8, yv(1.0), c=RED, w=2)
        cv.text(x, H - M + 28, f"{u['host']} {u['model'][6:]} {u['pair']}", size=8, anchor="middle")
    cv.text(70, 22, "dot: measured"); cv.text(150, 22, "square: bytes prediction", c=GREEN); cv.text(300, 22, "bar: FLOPs prediction (1)", c=RED)
    return cv


def table1(res):
    k, q1, q3, q2 = res["constants"], res["Q1"], res["Q3"], res["Q2"]["primary"]
    f = lambda x: "n/a" if x is None else f"{x:.1f}"
    r = ["\\begin{tabular}{lrr}", "\\hline", " & Host A & Host B \\\\", "\\hline",
         f"B1 (GB/s) & {k['A']['B1']/1e9:.2f} & {k['B']['B1']/1e9:.2f} \\\\", f"B2 (GB/s) & {k['A']['B2']/1e9:.2f} & {k['B']['B2']/1e9:.2f} \\\\",
         f"F1 (GFLOP/s) & {k['A']['F1']/1e9:.1f} & {k['B']['F1']/1e9:.1f} \\\\", f"F2 (GFLOP/s) & {k['A']['F2']/1e9:.1f} & {k['B']['F2']/1e9:.1f} \\\\",
         f"cells planned / completed & {q1['A']['planned_eligible']} / {q1['A']['completed']} & {q1['B']['planned_eligible']} / {q1['B']['completed']} \\\\",
         f"DNF / failed / not run & {len(q1['A']['dnf'])} / {len(q1['A']['failed'])} / {len(q1['A']['skipped'])} & {len(q1['B']['dnf'])} / {len(q1['B']['failed'])} / {len(q1['B']['skipped'])} \\\\",
         f"MAPE bytes (\\%) & {f(q1['A'].get('mape_bytes_pct'))} & {f(q1['B'].get('mape_bytes_pct'))} \\\\",
         f"Q1 outcome & {q1['A']['decision'].replace('_', ' ')} & {q1['B']['decision'].replace('_', ' ')} \\\\", "\\hline", "\\end{tabular}", "",
         f"% rho = {q3['rho']:.3f}, rho2 = {q3['rho2']:.3f}; Q3 dropped = {q3['dropped']}; V7 pass = {q3['V7']['pass']}; Q2 n = {q2['n']}, decision = {q2['decision']}"]
    return "\n".join(r) + "\n"


if __name__ == "__main__":
    p = os.path.join(ROOT, "analysis", "tables", "analysis_results.json")
    if not os.path.exists(p):
        sys.exit("analysis/tables/analysis_results.json missing: run analyse.py first")
    res = json.load(open(p))
    os.makedirs(os.path.join(ROOT, "figures"), exist_ok=True)
    for name, fn in (("pred_vs_measured", fig1), ("ratio_tests", fig2)):
        cv = fn(res)
        open(os.path.join(ROOT, "figures", name + ".svg"), "w").write(cv.svg())
        open(os.path.join(ROOT, "figures", name + ".pdf"), "wb").write(cv.pdf())
    open(os.path.join(ROOT, "paper", "table1.tex"), "w").write(table1(res))
    print("wrote figures/pred_vs_measured.(pdf|svg), figures/ratio_tests.(pdf|svg), paper/table1.tex")
