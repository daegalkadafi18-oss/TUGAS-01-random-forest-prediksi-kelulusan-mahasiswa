# Simulasi Random Forest – Prediksi Kelulusan Mata Kuliah Sistem Operasi

Web simulasi algoritme Random Forest (bootstrap sampling, entropy, gain, split info, gain ratio, mayoritas vote)
yang ditulis dari nol dengan Python + Flask, tanpa library machine learning.

Dengan **seed 70, 3 pohon, m = 2** hasil web sama persis dengan perhitungan manual pada laporan.

## Menjalankan
```
pip install -r requirements.txt
python app.py
```
Buka http://127.0.0.1:5000

## Deploy (Render)
New → Web Service → hubungkan repo ini. Build: `pip install -r requirements.txt`, Start: `gunicorn app:app`.

## Struktur
- `rf.py` – inti algoritme + pembuat gambar pohon (SVG)
- `app.py` – aplikasi Flask
- `templates/index.html`, `static/style.css` – tampilan
- `docs/make_report.py` – pembuat laporan .docx, `docs/*.png` – tangkapan layar
