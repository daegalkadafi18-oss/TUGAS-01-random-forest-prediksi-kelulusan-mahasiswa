import os
import random

from flask import Flask, render_template, request

import rf

app = Flask(__name__)
DEFAULT_SEED = 70  # seed yang dipakai pada laporan perhitungan manual
DEFAULT_X = {"Kehadiran": "Sedang", "Jam_Belajar": "Cukup", "Aktif_Praktikum": "Ya", "Nilai_Tugas": "Cukup"}


@app.template_filter("f6")
def f6(x):
    return rf.fmt(x, 6)


@app.route("/", methods=["GET", "POST"])
def index():
    form = request.form if request.method == "POST" else {}
    n_trees = max(1, min(int(form.get("n_trees", 3) or 3), 15))
    m = max(1, min(int(form.get("m", 2) or 2), len(rf.FEATURES)))
    seed = int(form.get("seed", DEFAULT_SEED) or DEFAULT_SEED)
    if form.get("acak"):
        seed = random.randint(1, 99999)
    x = {f: form.get(f, DEFAULT_X[f]) for f in rf.FEATURES}

    forest = rf.train_forest(n_trees, m, seed)
    votes, counts, final = rf.vote(forest, x)
    for f in forest:
        v = next(v for v in votes if v["tree"] == f["index"])
        f["svg"] = rf.tree_svg(f["tree"], v["path"])
        f["pred"] = v["label"]
    oob, oob_n = rf.oob_accuracy(forest)
    return render_template(
        "index.html", rf=rf, forest=forest, votes=votes, counts=counts, final=final, x=x,
        n_trees=n_trees, m=m, seed=seed, oob=oob, oob_n=oob_n, is_default=(seed == DEFAULT_SEED),
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
