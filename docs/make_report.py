"""Membuat laporan .docx (perhitungan manual + web simulasi) dari hasil rf.py seed 70."""
import io, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import cairosvg
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
import rf

SEED, N_TREES, M = 70, 3, 2
X = {"Kehadiran": "Sedang", "Jam_Belajar": "Cukup", "Aktif_Praktikum": "Ya", "Nilai_Tugas": "Cukup"}
NAMA, NIM, KELAS = "Daegal Fauzan Kadafi", "301240005", "5A"
GITHUB = "https://github.com/daegalkadafi18-oss/random-forest-simulasi-kelulusan"
DEPLOY = "[tempel link deploy Render di sini]"
YT = "[tempel link video YouTube di sini]"
OUT = sys.argv[1] if len(sys.argv) > 1 else "Laporan_Random_Forest.docx"
SHOTS = os.path.join(os.path.dirname(__file__))

forest = rf.train_forest(N_TREES, M, SEED)
votes, counts, final = rf.vote(forest, X)
nm = lambda s: s.replace("_", " ")

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.27), Inches(11.69)
for a in ("left_margin", "right_margin"): setattr(sec, a, Inches(1))
sec.top_margin = sec.bottom_margin = Inches(0.9)
st = doc.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(12)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
for lvl, sz in ((1, 15), (2, 13)):
    h = doc.styles[f"Heading {lvl}"]; h.font.name = "Times New Roman"; h.font.size = Pt(sz)
    h.font.bold = True; h.font.color.rgb = RGBColor(0, 0, 0)
    h.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")


def para(text="", bold=False, italic=False, align=None, size=None, after=6, indent=None):
    p = doc.add_paragraph(); r = p.add_run(text); r.bold, r.italic = bold, italic
    if size: r.font.size = Pt(size)
    if align == "c": p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if align == "j": p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(after)
    if indent: p.paragraph_format.left_indent = Inches(indent)
    return p


def check(text, indent=0.3):
    return para("✓ " + text, indent=indent, after=2)


def formula(text, indent=0.6):
    p = para(text, indent=indent, after=2, size=11); return p


def caption(text):
    para(text, align="c", italic=True, after=10)


def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr(); s = OxmlElement("w:shd")
    s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), color); tcPr.append(s)


def table(headers, rows, widths=None, size=10, bold_rows=()):
    t = doc.add_table(rows=1, cols=len(headers)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]; c.text = ""; r = c.paragraphs[0].add_run(str(h)); r.bold = True; r.font.size = Pt(size)
        c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER; shade(c, "BFBFBF")
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""; r = cells[i].paragraphs[0].add_run(str(v)); r.font.size = Pt(size)
            r.bold = ri in bold_rows
            cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths): row.cells[i].width = Inches(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def pic(path_or_bytes, width=6.0):
    doc.add_picture(path_or_bytes, width=Inches(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER


def tree_png(tree, hl=()):
    svg = rf.tree_svg(tree, hl)
    return io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(), scale=1.6, background_color="white"))


def data_rows(rows):
    return [[r["No"]] + [r[f] for f in rf.FEATURES] + [r[rf.TARGET]] for r in rows]



def fx(counts, ent=None):
    """Rumus entropy gaya contoh: (−a/n log2 a/n) + (−b/n log2 b/n) = x ; urutan kelas Ya, Tidak."""
    c = counts[::-1] if False else [counts[1], counts[0]]
    n = sum(c)
    e = rf.entropy(c) if ent is None else ent
    return " + ".join(f"(−{k}/{n} log2 {k}/{n})" for k in c) + f" = {rf.fmt(e)}"


# nomor halaman di footer
fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
for typ, txt in (("begin", None), (None, "PAGE"), ("end", None)):
    r_ = fp.add_run()
    if typ:
        e_ = OxmlElement("w:fldChar"); e_.set(qn("w:fldCharType"), typ); r_._r.append(e_)
    else:
        e_ = OxmlElement("w:instrText"); e_.set(qn("xml:space"), "preserve"); e_.text = txt; r_._r.append(e_)


HEAD = ["No"] + [nm(f) for f in rf.FEATURES] + [rf.TARGET]

# ============ JUDUL (tanpa sampul, seperti contoh) ============
para("Perhitungan Manual dan Simulasi Algoritme Random Forest", bold=True, align="c", size=18, after=4)
para("Studi Kasus: Prediksi Kelulusan Mahasiswa pada Mata Kuliah Sistem Operasi", bold=True, align="c", size=13, after=4)
para(f"{NAMA} — {NIM}", align="c", after=2)
para("Mata Kuliah Machine Learning — Tugas 1", align="c", after=14)

doc.add_heading("Pendahuluan", 1)
para("Random Forest adalah metode ensemble yang membangun banyak pohon keputusan dari sampel data yang berbeda-beda, kemudian "
     "menggabungkan prediksi setiap pohon dengan voting mayoritas. Dokumen ini menyajikan perhitungan manual Random Forest pada studi kasus "
     "prediksi kelulusan mahasiswa di mata kuliah Sistem Operasi, mengikuti langkah pada modul contoh (pembentukan pohon dengan Entropy, "
     "Gain, Split Info, dan Gain Ratio), lalu dilanjutkan dengan web simulasi yang menampilkan hasil yang sama.", align="j")

doc.add_heading("Langkah-langkah Algoritme", 1)
for i, t_ in enumerate([
    "Lakukan bootstrap sampling (pengambilan sampel acak dengan pengembalian) sebanyak n = 14 data untuk setiap pohon.",
    "Pada setiap node, pilih m = 2 fitur secara acak, lalu hitung Entropy, Gain, Split Info, dan Gain Ratio.",
    "Fitur dengan Gain Ratio tertinggi dipilih sebagai node. Ulangi untuk setiap cabang sampai semua data pada cabang berada dalam kelas yang sama.",
    "Ulangi langkah 1–3 untuk membentuk pohon keputusan kedua dan ketiga.",
    "Klasifikasikan data baru dengan voting mayoritas dari ketiga pohon."], 1):
    para(f"{i}. {t_}", indent=0.3, align="j", after=3)

doc.add_heading("Rumus yang Digunakan", 1)
for nama_, rumus_ in [("Entropy", "Entropy(S) = Σ −pi · log2(pi)"),
                      ("Gain", "Gain(S, A) = Entropy(S) − Σ (|Si| / |S|) · Entropy(Si)"),
                      ("Split Info", "SplitInfo(S, A) = − Σ (|Si| / |S|) · log2(|Si| / |S|)"),
                      ("Gain Ratio", "GainRatio(S, A) = Gain(S, A) / SplitInfo(S, A)")]:
    para(nama_ + ":", bold=True, after=1); formula(rumus_, indent=0.4)
para("Keterangan: pi adalah proporsi data kelas ke-i pada himpunan S, Si adalah subset data untuk nilai ke-i dari atribut A, dan 0 · log2 0 "
     "dianggap bernilai 0. Seluruh nilai dibulatkan sampai 6 angka di belakang koma (Gain Ratio 5 angka).", align="j")

doc.add_heading("Data dan Atribut", 1)
para("Data yang digunakan adalah data simulasi/ilustrasi sebanyak 14 baris mahasiswa yang disusun berdasarkan empat faktor yang lazim "
     "memengaruhi kelulusan mata kuliah. Atribut dan nilainya:", align="j")
table(["Atribut", "Nilai", "Keterangan"], [
    ["Kehadiran", "Tinggi, Sedang, Rendah", "Tingkat kehadiran perkuliahan"],
    ["Jam Belajar", "Banyak, Cukup, Sedikit", "Jam belajar mandiri per minggu"],
    ["Aktif Praktikum", "Ya, Tidak", "Keaktifan mahasiswa saat praktikum"],
    ["Nilai Tugas", "Baik, Cukup", "Kualitas nilai tugas"],
    ["Lulus (target)", "Ya, Tidak", "Kelas yang diprediksi"]], widths=[1.5, 2.2, 2.5], size=10)
caption("Tabel 1. Atribut data kelulusan mahasiswa")
table(HEAD, data_rows(rf.DATASET), size=10)
caption("Tabel 2. Data kelulusan mahasiswa mata kuliah Sistem Operasi")
c0 = rf.class_counts(rf.DATASET)
para(f"Dari 14 data terdapat {c0[1]} data Ya (lulus) dan {c0[0]} data Tidak (tidak lulus).", align="j")
para("Entropy(Total) = " + fx(c0) , indent=0.3)

doc.add_heading("Pembentukan Pohon Keputusan", 1)
NAMA_POHON = {1: "Pertama (Pohon 1)", 2: "Kedua (Pohon 2)", 3: "Ketiga (Pohon 3)"}
tbl = [2]
fig = [0]


def node_block(nd, t, first):
    cands = nd["candidates"]
    names = [nm(c["feature"]) for c in cands]
    if first:
        para("Node 1 (Akar / Root)", bold=True, after=3)
        para(f"Node akar memakai seluruh 14 data hasil bootstrap Pohon {t['index']}.", align="j", after=3)
    else:
        para(f"Node {nd['id']}" + (f" ({nm(nd['path']).replace('=', ' = ')})" if nd["path"] else ""), bold=True, after=3)
        para(f"Node ini berisi {nd['n']} data (nomor asli: {orig(nd, t)}) dengan komposisi {nd['counts'][1]} Ya dan {nd['counts'][0]} Tidak.", align="j", after=3)
    para(f"Fitur yang dipilih secara acak (m = {M}): {' dan '.join(names)}.", align="j", after=3)
    rows_ = [[r["No"]] + [r[c["feature"]] for c in cands] + [r[rf.TARGET]] for r in nd["_rows"]]
    table(["No"] + names + ["Lulus"], rows_, size=10)
    caption(f"Tabel. Data Node {nd['id']} (Pohon {t['index']}) dengan fitur terpilih")
    para("a. Entropy", bold=True, after=2)
    para("Entropy(Total) = " + fx(nd["counts"]), indent=0.3, after=2)
    for c in cands:
        para(f"Entropy {nm(c['feature'])}", indent=0.3, after=1)
        for v in c["values"]: para(f"Entropy({v['value']}) = " + fx(v["counts"], v["entropy"]), indent=0.6, after=1, size=11)
    para("b. Gain", bold=True, after=2)
    for c in cands:
        terms = " + ".join(f"{v['n']}/{nd['n']} × {rf.fmt(v['entropy'])}" for v in c["values"])
        para(f"Gain(S,{nm(c['feature'])}) = {rf.fmt(nd['entropy'])} − ({terms}) = {rf.fmt(c['gain'])}", indent=0.3, after=2, size=11)
    para("c. Split Info", bold=True, after=2)
    for c in cands:
        terms = " + ".join(f"(−{v['n']}/{nd['n']} log2 {v['n']}/{nd['n']})" for v in c["values"])
        para(f"SplitInfo(S,{nm(c['feature'])}) = {terms} = {rf.fmt(c['split_info'])}", indent=0.3, after=2, size=11)
    para("d. Gain Ratio", bold=True, after=2)
    for c in cands:
        para(f"GainRatio(S,{nm(c['feature'])}) = {rf.fmt(c['gain'])} / {rf.fmt(c['split_info'])} = {rf.fmt(c['gain_ratio'], 5)}", indent=0.3, after=2, size=11)
    rows, bold = [["Total", "", nd["n"], nd["counts"][1], nd["counts"][0], rf.fmt(nd["entropy"]), "", "", ""]], []
    for c in cands:
        bold.append(len(rows))
        rows.append([nm(c["feature"]), "", "", "", "", "", rf.fmt(c["gain"]), rf.fmt(c["split_info"]), rf.fmt(c["gain_ratio"], 5)])
        for v in c["values"]:
            rows.append(["", v["value"], v["n"], v["counts"][1], v["counts"][0], rf.fmt(v["entropy"]), "", "", rf.fmt(v["split_part"], 5)])
    table([f"Node {nd['id']}", "Nilai", "Jumlah", "Ya", "Tidak", "Entropy", "Gain", "Split Info", "Gain Ratio"], rows,
          widths=[1.0, 0.8, 0.55, 0.4, 0.5, 0.75, 0.7, 0.7, 0.7], size=9, bold_rows=bold)
    caption(f"Tabel. Perhitungan Entropy, Gain, Split Info, dan Gain Ratio Node {nd['id']} (Pohon {t['index']})")
    others = [c for c in cands if c["feature"] != nd["best"]]
    best = next(c for c in cands if c["feature"] == nd["best"])
    bandingkan = " dan ".join(f"Gain Ratio {nm(o['feature'])} ({rf.fmt(o['gain_ratio'], 5)})" for o in others)
    para(f"Keputusan: Gain Ratio {nm(best['feature'])} ({rf.fmt(best['gain_ratio'], 5)}) lebih besar daripada {bandingkan}, sehingga "
         f"{nm(best['feature'])} dijadikan node pada titik ini dan data dipecah menjadi cabang "
         f"{', '.join(v['value'] for v in best['values'])}.", align="j")


def orig(nd, t):
    return ", ".join(str(r["No"]) for r in nd["_rows"])


def leaf_block(nd, t):
    kls = "Ya" if nd["label"] == "Ya" else "Tidak"
    para(f"Node {nd['id']} ({nm(nd['path']).replace('=', ' = ')}): berisi {nd['n']} data (nomor asli: {orig(nd, t)}); "
         + (f"semuanya berkelas {kls}, sehingga menjadi daun ({kls}) dan perhitungan cabang ini selesai."
            if nd["reason"].startswith("Semua") else f"{nd['reason']}, sehingga menjadi daun ({kls})."), align="j")


def attach_rows(t):
    """Lampirkan data tiap node (untuk tabel data node) dengan menelusuri ulang bootstrap."""
    def walk(tree, rows):
        nd = next(n for n in t["nodes"] if n["id"] == tree["id"]); nd["_rows"] = rows
        if not tree["leaf"]:
            for v, c in tree["children"].items():
                walk(c, [r for r in rows if r[tree["feature"]] == v])
    walk(t["tree"], t["bootstrap"])


for t in forest:
    attach_rows(t)
    doc.add_heading(f"Pohon Keputusan {NAMA_POHON[t['index']]}", 2)
    para(f"Langkah 1: Bootstrap Sampling Pohon {t['index']}", bold=True, after=3)
    para("Diambil 14 data secara acak dengan pengembalian dari Tabel 2. Nomor asli data terpilih secara berurutan: "
         + ", ".join(str(r["No"]) for r in t["bootstrap"]) + ". Data yang muncul lebih dari satu kali ditulis ulang sesuai jumlah kemunculannya.", align="j")
    table(HEAD, data_rows(t["bootstrap"]), size=10)
    caption(f"Tabel {tbl[0] + 1}. Data kelulusan setelah dilakukan bootstrap sampling (Pohon {t['index']})"); tbl[0] += 1
    cb = rf.class_counts(t["bootstrap"])
    para(f"Data yang tidak terpilih (out-of-bag): {', '.join(str(r['No']) for r in t['oob']) or '-'}. "
         f"Komposisi kelas hasil bootstrap: {cb[1]} Ya dan {cb[0]} Tidak.", align="j")
    para("Langkah 2–3: Pemilihan Fitur Acak dan Perhitungan Gain Ratio", bold=True, after=3)
    for i, nd in enumerate(t["nodes"]):
        node_block(nd, t, i == 0) if not nd["leaf"] else leaf_block(nd, t)
    para(f"Hasil Pohon Keputusan {NAMA_POHON[t['index']].split(' (')[0]}", bold=True, after=3)
    para(f"Semua data pada setiap cabang telah masuk ke dalam satu kelas, sehingga perhitungan Pohon {t['index']} selesai.", align="j")
    pic(tree_png(t["tree"]), 5.6)
    fig[0] += 1; caption(f"Gambar {fig[0]}. Pohon Keputusan {NAMA_POHON[t['index']]}")

doc.add_heading("Klasifikasi Data Baru dengan Mayoritas Vote", 1)
para("Diberikan data mahasiswa baru dengan kondisi berikut. Apakah mahasiswa tersebut lulus?", align="j")
table(["Atribut", "Nilai"], [[nm(f), X[f]] for f in rf.FEATURES], widths=[2.0, 1.6], size=10)
caption(f"Tabel {tbl[0] + 1}. Kondisi data mahasiswa yang akan diprediksi"); tbl[0] += 1


def jalur(tree, x):
    out = []
    while not tree["leaf"]:
        v = x[tree["feature"]]; out.append(f"{nm(tree['feature'])} = {v}")
        if v not in tree["children"]: return out, tree["label"]
        tree = tree["children"][v]
    return out, tree["label"]


for v, t in zip(votes, forest):
    steps, lab = jalur(t["tree"], X)
    para(f"Pohon {v['tree']}: " + " → ".join(steps) + f" → {lab}.", bold=False, after=3)
    pic(tree_png(t["tree"], v["path"]), 5.0)
    fig[0] += 1; caption(f"Gambar {fig[0]}. Penelusuran data uji pada Pohon {v['tree']} (hasil: {lab})")
table(["Pohon Keputusan", "Fitur Akar", "Prediksi"], [[v["tree"], nm(t["tree"]["feature"]), v["label"]] for v, t in zip(votes, forest)],
      widths=[1.6, 1.6, 1.4], size=10)
caption(f"Tabel {tbl[0] + 1}. Hasil mayoritas vote"); tbl[0] += 1
para("ŷ = mode{h1(x), h2(x), h3(x)} = mode{" + ", ".join(v["label"] for v in votes) + "} = " + final.split(" ")[0], align="c")
doc.add_heading("Kesimpulan", 1)
ya, tidak = counts["Ya"], counts["Tidak"]
para(f"Dengan tiga pohon keputusan tersebut, {ya} pohon menghasilkan Ya dan {tidak} pohon menghasilkan Tidak. Berdasarkan mayoritas vote, "
     f"mahasiswa dengan atribut Kehadiran: {X['Kehadiran']}, Jam Belajar: {X['Jam_Belajar']}, Aktif Praktikum: {X['Aktif_Praktikum']}, "
     f"Nilai Tugas: {X['Nilai_Tugas']} diprediksi {'LULUS' if final.startswith('Ya') else 'TIDAK LULUS'} mata kuliah Sistem Operasi.", align="j")
para("Setiap pohon dapat berbeda karena dibentuk secara acak, yaitu dari data hasil bootstrap sampling dan fitur yang dipilih pada setiap node. "
     "Perbedaan inilah yang membuat gabungan banyak pohon pada Random Forest lebih stabil dibandingkan satu pohon keputusan tunggal.", align="j")
oob, oob_n = rf.oob_accuracy(forest)
para(f"Sebagai gambaran, akurasi out-of-bag simulasi ini sebesar {oob * 100:.1f}% dari {oob_n} data. Angka ini hanya ilustrasi karena datanya sangat kecil.", align="j")
doc.add_page_break()

# ============ BAB 2 WEB ============
doc.add_heading("B. Web Simulasi Random Forest", 1)
doc.add_heading("1. Deskripsi Singkat", 2)
para("Web simulasi dibuat dengan Python dan Flask. Algoritme Random Forest (bootstrap sampling, entropy, gain, split info, gain ratio, "
     "pembentukan pohon, dan mayoritas vote) ditulis sendiri pada berkas rf.py tanpa library machine learning, sehingga setiap angka pada web "
     "sama dengan perhitungan manual pada bagian A. Dengan seed 70, jumlah pohon 3 dan m = 2, web menghasilkan tabel dan pohon yang identik dengan laporan ini.", align="j")
doc.add_heading("2. Struktur Project", 2)
table(["Berkas", "Fungsi"], [
    ["app.py", "Aplikasi Flask: membaca parameter, melatih hutan, merender halaman"],
    ["rf.py", "Inti algoritme Random Forest + pembuat gambar pohon (SVG)"],
    ["templates/index.html", "Tampilan halaman (data, parameter, hasil, tabel perhitungan, pohon)"],
    ["static/style.css", "Gaya tampilan"],
    ["requirements.txt, Procfile, render.yaml", "Konfigurasi deploy ke Render"],
    ["docs/", "Pembuat laporan dan tangkapan layar"],
], widths=[2.4, 3.8], size=10)
doc.add_heading("3. Cara Menjalankan di Komputer", 2)
for s in ["git clone " + GITHUB, "cd random-forest-simulasi-kelulusan", "pip install -r requirements.txt", "python app.py",
          "Buka http://127.0.0.1:5000 pada browser"]:
    formula(s, indent=0.4)
doc.add_heading("4. Tampilan dan Cara Penggunaan", 2)
pic(os.path.join(SHOTS, "web_1_data_parameter.png"), 6.0)
caption("Gambar 7. Halaman utama: data latih dan form parameter")
para("a. Atur jumlah pohon, nilai m, dan seed. Seed yang sama selalu menghasilkan hutan yang sama; tombol \"Acak Ulang\" memakai seed baru.", indent=0.3, align="j")
para("b. Pilih nilai atribut data uji (Kehadiran, Jam Belajar, Aktif Praktikum, Nilai Tugas), lalu klik \"Jalankan Simulasi\".", indent=0.3, align="j")
pic(os.path.join(SHOTS, "web_2_hasil_vote.png"), 5.8)
caption("Gambar 8. Hasil mayoritas vote dan prediksi akhir")
para("c. Bagian hasil menampilkan suara tiap pohon, prediksi akhir, dan akurasi out-of-bag.", indent=0.3, align="j")
pic(os.path.join(SHOTS, "web_3_pohon1_lengkap.png"), 6.0)
caption("Gambar 9. Detail pohon 1: bootstrap, perhitungan tiap node, dan struktur pohon")
para("d. Setiap node dapat dibuka untuk melihat rumus entropy, gain, split info, dan gain ratio beserta tabelnya. Jalur data uji pada gambar pohon ditandai oranye.", indent=0.3, align="j")
pic(os.path.join(SHOTS, "web_4_struktur_pohon1.png"), 6.0)
caption("Gambar 10. Struktur pohon keputusan 1 pada web")
doc.add_heading("5. Cara Deploy ke Render", 2)
for i, s in enumerate(["Upload seluruh isi project ke repository GitHub.",
                       "Masuk ke render.com, pilih New → Web Service, lalu hubungkan repository tersebut.",
                       "Isi Build Command: pip install -r requirements.txt dan Start Command: gunicorn app:app (atau biarkan render.yaml terbaca otomatis).",
                       "Pilih paket Free, klik Create Web Service, tunggu proses build selesai.",
                       "Salin URL yang diberikan Render sebagai link deploy web simulasi."], 1):
    para(f"{i}. {s}", indent=0.3, align="j", after=3)
doc.add_page_break()

# ============ BAB 3 LINK ============
doc.add_heading("C. Tautan Pengumpulan", 1)
table(["Item", "Tautan"], [["Project GitHub", GITHUB], ["Video Tutorial YouTube", YT], ["Link Deploy Web Simulasi", DEPLOY]],
      widths=[2.2, 4.0], size=11)
doc.save(OUT)
print("saved", OUT)
