"""Inti algoritme Random Forest (C4.5 / Gain Ratio) dari nol, untuk simulasi.
Studi kasus: Prediksi kelulusan mahasiswa pada mata kuliah Sistem Operasi."""
import math
import random
from html import escape

FEATURES = ["Kehadiran", "Jam_Belajar", "Aktif_Praktikum", "Nilai_Tugas"]
FEATURE_VALUES = {
    "Kehadiran": ["Tinggi", "Sedang", "Rendah"],
    "Jam_Belajar": ["Banyak", "Cukup", "Sedikit"],
    "Aktif_Praktikum": ["Ya", "Tidak"],
    "Nilai_Tugas": ["Baik", "Cukup"],
}
TARGET = "Lulus"
CLASSES = ["Tidak", "Ya"]  # urutan kolom: No, Yes

_RAW = [
    ("Rendah", "Sedikit", "Tidak", "Cukup", "Tidak"),
    ("Rendah", "Sedikit", "Tidak", "Baik", "Tidak"),
    ("Tinggi", "Sedikit", "Tidak", "Cukup", "Ya"),
    ("Sedang", "Cukup", "Tidak", "Cukup", "Ya"),
    ("Sedang", "Banyak", "Ya", "Cukup", "Ya"),
    ("Sedang", "Banyak", "Ya", "Baik", "Tidak"),
    ("Tinggi", "Banyak", "Ya", "Baik", "Ya"),
    ("Rendah", "Cukup", "Tidak", "Cukup", "Tidak"),
    ("Rendah", "Banyak", "Ya", "Cukup", "Ya"),
    ("Sedang", "Cukup", "Ya", "Cukup", "Ya"),
    ("Rendah", "Cukup", "Ya", "Baik", "Ya"),
    ("Tinggi", "Cukup", "Tidak", "Baik", "Ya"),
    ("Tinggi", "Sedikit", "Ya", "Cukup", "Ya"),
    ("Sedang", "Cukup", "Tidak", "Baik", "Tidak"),
]
DATASET = [dict(zip(["No"] + FEATURES + [TARGET], (i + 1,) + r)) for i, r in enumerate(_RAW)]


def fmt(x, nd=6):
    """Format angka dengan koma desimal (gaya laporan)."""
    return f"{x:.{nd}f}".replace(".", ",")


def entropy(counts):
    n = sum(counts)
    return sum(-c / n * math.log2(c / n) for c in counts if c > 0) if n else 0.0


def class_counts(rows):
    return [sum(1 for r in rows if r[TARGET] == c) for c in CLASSES]


def majority(counts):
    # seri -> pilih kelas terakhir ("Ya")
    best = max(range(len(CLASSES)), key=lambda i: (counts[i], i))
    return CLASSES[best]


# ---------- string rumus (untuk ditampilkan seperti di laporan) ----------
def f_entropy(counts):
    n = sum(counts)
    terms = [f"(- {c}/{n} * log2({c}/{n}))" for c in counts]
    return " + ".join(terms) + f" = {fmt(entropy(counts))}"


def analyse(rows, feats):
    """Hitung entropy, gain, split info, gain ratio untuk tiap atribut kandidat."""
    n = len(rows)
    counts = class_counts(rows)
    h = entropy(counts)
    out = []
    for f in feats:
        vals = []
        for v in FEATURE_VALUES[f]:
            sub = [r for r in rows if r[f] == v]
            if not sub:
                continue
            c = class_counts(sub)
            p = len(sub) / n
            vals.append({
                "value": v, "n": len(sub), "counts": c,
                "entropy": entropy(c), "entropy_formula": f_entropy(c),
                "split_part": -p * math.log2(p),
            })
        gain = h - sum(v["n"] / n * v["entropy"] for v in vals)
        split = sum(v["split_part"] for v in vals)
        ratio = gain / split if split > 1e-12 else 0.0
        gain_formula = (f"{fmt(h)} - (" + " + ".join(
            f"({v['n']}/{n} * {fmt(v['entropy'])})" for v in vals) + f") = {fmt(gain)}")
        split_formula = " + ".join(f"((-{v['n']}/{n}) * log2({v['n']}/{n}))" for v in vals) + f" = {fmt(split)}"
        out.append({"feature": f, "values": vals, "gain": gain, "split_info": split,
                    "gain_ratio": ratio, "gain_formula": gain_formula,
                    "split_formula": split_formula,
                    "ratio_formula": f"{fmt(gain)} / {fmt(split)} = {fmt(ratio)}"})
    return n, counts, h, out


# ---------- pembentukan pohon ----------
def build_tree(rows, avail, rng, m, node_id, path, nodes):
    counts = class_counts(rows)
    label = majority(counts)
    base = {"id": node_id, "n": len(rows), "counts": counts, "label": label, "path": path}
    if sum(1 for c in counts if c > 0) == 1:
        nodes.append({**base, "leaf": True, "reason": "Semua data sudah berada di kelas yang sama"})
        return {**base, "leaf": True}
    valid = [f for f in avail if len({r[f] for r in rows}) > 1]
    if not valid:
        nodes.append({**base, "leaf": True, "reason": "Atribut habis / tidak ada pemisah, ambil kelas mayoritas"})
        return {**base, "leaf": True}
    chosen = rng.sample(valid, min(m, len(valid)))
    chosen.sort(key=FEATURES.index)
    n, cnt, h, cands = analyse(rows, chosen)
    best = max(cands, key=lambda c: c["gain_ratio"])  # seri -> atribut pertama
    nodes.append({**base, "leaf": False, "entropy": h, "entropy_formula": f_entropy(cnt),
                  "candidates": cands, "best": best["feature"]})
    node = {**base, "leaf": False, "feature": best["feature"], "children": {}}
    rest = [f for f in avail if f != best["feature"]]
    for i, v in enumerate([v["value"] for v in best["values"]], 1):
        sub = [r for r in rows if r[best["feature"]] == v]
        cid = f"{node_id}.{i}"
        node["children"][v] = build_tree(sub, rest, rng, m, cid, f"{best['feature']}={v}", nodes)
    return node


def predict_tree(tree, x):
    path = [tree["id"]]
    while not tree["leaf"]:
        v = x.get(tree["feature"])
        if v not in tree["children"]:
            return tree["label"], path
        tree = tree["children"][v]
        path.append(tree["id"])
    return tree["label"], path


def train_forest(n_trees=3, m=2, seed=70, data=None):
    data = data or DATASET
    rng = random.Random(seed)
    forest = []
    for t in range(1, n_trees + 1):
        boot = [dict(data[rng.randrange(len(data))]) for _ in data]
        used = {r["No"] for r in boot}
        oob = [r for r in data if r["No"] not in used]
        nodes = []
        tree = build_tree(boot, list(FEATURES), rng, m, "1", "", nodes)
        forest.append({"index": t, "bootstrap": boot, "oob": oob, "nodes": nodes, "tree": tree})
    return forest


def vote(forest, x):
    votes = []
    for f in forest:
        label, path = predict_tree(f["tree"], x)
        votes.append({"tree": f["index"], "label": label, "path": path})
    counts = {c: sum(1 for v in votes if v["label"] == c) for c in CLASSES}
    top = max(counts.values())
    winners = [c for c in CLASSES if counts[c] == top]
    final = winners[0] if len(winners) == 1 else "Ya (seri, diambil kelas \"Ya\")"
    return votes, counts, final


def oob_accuracy(forest, data=None):
    data = data or DATASET
    ok = tot = 0
    for r in data:
        vs = [predict_tree(f["tree"], r)[0] for f in forest if r["No"] in {o["No"] for o in f["oob"]}]
        if vs:
            tot += 1
            c = {k: vs.count(k) for k in CLASSES}
            ok += (max(CLASSES, key=lambda k: (c[k], k == "Ya")) == r[TARGET])
    return (ok / tot if tot else None), tot


# ---------- gambar pohon (SVG) ----------
def tree_svg(tree, highlight=()):
    hl = set(highlight)
    leaves = []

    def count_leaves(t):
        return 1 if t["leaf"] else sum(count_leaves(c) for c in t["children"].values())

    GAP, VGAP = 104, 118
    total = count_leaves(tree)
    pos = {}
    cursor = [0]

    def place(t, depth):
        if t["leaf"]:
            x = cursor[0] * GAP + GAP / 2
            cursor[0] += 1
        else:
            xs = [place(c, depth + 1) for c in t["children"].values()]
            x = sum(xs) / len(xs)
        pos[t["id"]] = (x, depth * VGAP + 44)
        return x

    place(tree, 0)
    maxd = max(y for _, y in pos.values())
    W, H = max(total * GAP, 220), maxd + 70
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
             f'font-family="Arial, Helvetica, sans-serif">']
    nodes_svg = []

    def draw(t):
        x, y = pos[t["id"]]
        if not t["leaf"]:
            for v, c in t["children"].items():
                cx, cy = pos[c["id"]]
                on = c["id"] in hl and t["id"] in hl
                col, wd = ("#ff7f27", 3.2) if on else ("#a9d86e", 2)
                parts.append(f'<line x1="{x}" y1="{y + 24}" x2="{cx}" y2="{cy - (18 if c["leaf"] else 24)}" '
                             f'stroke="{col}" stroke-width="{wd}"/>')
                mx, my = (x + cx) / 2, (y + cy) / 2 + 4
                parts.append(f'<rect x="{mx - 4 * len(v) - 4}" y="{my - 11}" width="{8 * len(v) + 8}" height="15" '
                             f'fill="#fff" opacity=".85"/>'
                             f'<text x="{mx}" y="{my}" font-size="11" text-anchor="middle" fill="#333">{escape(v)}</text>')
                draw(c)
            nodes_svg.append(
                f'<ellipse cx="{x}" cy="{y}" rx="56" ry="25" fill="#92d050" '
                f'stroke="{"#ff7f27" if t["id"] in hl else "#7cb83e"}" stroke-width="{3 if t["id"] in hl else 1}"/>'
                f'<text x="{x}" y="{y - 3}" font-size="10" text-anchor="middle" fill="#fff">{t["id"]}</text>'
                f'<text x="{x}" y="{y + 10}" font-size="11.5" font-weight="bold" text-anchor="middle" fill="#fff">'
                f'{escape(t["feature"].replace("_", " "))}</text>')
        else:
            good = t["label"] == "Ya"
            nodes_svg.append(
                f'<rect x="{x - 32}" y="{y - 18}" width="64" height="36" rx="9" fill="{"#92d050" if good else "#e8776b"}" '
                f'stroke="{"#ff7f27" if t["id"] in hl else "none"}" stroke-width="3"/>'
                f'<text x="{x}" y="{y + 5}" font-size="13" font-weight="bold" text-anchor="middle" fill="#fff">{t["label"]}</text>'
                f'<text x="{x}" y="{y + 32}" font-size="10" text-anchor="middle" fill="#666">({t["id"]}) n={t["n"]}</text>')

    draw(tree)
    parts.extend(nodes_svg)
    parts.append("</svg>")
    return "".join(parts)
