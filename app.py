import json

import pandas as pd
import streamlit as st

import db
import ui
from config import ALLOWED_TYPES, CLASS_CODES, DISCLAIMER, LESION_INFO, MODEL_ACCURACY
from inference import CitraTidakValid, muat_model, prediksi

st.set_page_config(page_title="DermaScan · Deteksi Kanker Kulit", page_icon=":material/dermatology:", layout="wide")
db.init_db()
ui.inject_css()


@st.cache_resource(show_spinner="Memuat model klasifikasi...")
def get_model():
    return muat_model()


ss = st.session_state
ss.setdefault("user", None)
ss.setdefault("page", "Beranda")
ss.setdefault("hasil_id", None)


def go(page, **kw):
    ss.page = page
    for k, v in kw.items():
        ss[k] = v
    st.rerun()


DISCLAIMER_HTML = DISCLAIMER.replace("**bukan diagnosis medis**", "<b>bukan diagnosis medis</b>")


# ---------------------------------------------------------------- Login
def halaman_login():
    left, _, right = st.columns([1.15, 0.08, 1])
    with left:
        ui.md(
            '<div class="hero" style="min-height:520px;display:flex;flex-direction:column;justify-content:space-between">'
            '<div><div class="eyebrow">DermaScan</div>'
            '<h1>Skrining awal lesi kulit dari citra dermatoskopi</h1>'
            '<p>Unggah citra lesi kulit dan dapatkan klasifikasi ke tujuh kategori diagnostik '
            'beserta indikasi potensi kanker dalam hitungan detik.</p></div>'
            '<div class="stats">'
            '<div class="stat"><b>7</b><span>Kategori lesi</span></div>'
            '<div class="stat"><b>10.015</b><span>Citra pelatihan HAM10000</span></div>'
            '<div class="stat"><b>CNN</b><span>MobileNetV2</span></div>'
            '</div></div>'
        )
    with right:
        st.write("")
        ui.page_header("Selamat datang", "Masuk ke akun Anda",
                       "Gunakan akun Anda untuk menjalankan analisis dan melihat riwayat.")
        tab_login, tab_daftar = st.tabs(["Masuk", "Daftar Akun"])
        with tab_login:
            with st.form("login"):
                ident = st.text_input("Username atau Email")
                pw = st.text_input("Kata Sandi", type="password")
                if st.form_submit_button("Masuk", type="primary", width="stretch"):
                    user = db.login(ident, pw) if ident and pw else None
                    if user:
                        ss.user = user
                        go("Upload Gambar")
                    else:
                        st.error("Username/email atau kata sandi salah.")
        with tab_daftar:
            with st.form("daftar"):
                u = st.text_input("Username")
                e = st.text_input("Email")
                p = st.text_input("Kata Sandi", type="password", help="Minimal 6 karakter")
                if st.form_submit_button("Buat Akun", type="primary", width="stretch"):
                    if not (u and e and p):
                        st.error("Semua kolom wajib diisi.")
                    elif "@" not in e:
                        st.error("Format email tidak valid.")
                    elif len(p) < 6:
                        st.error("Kata sandi minimal 6 karakter.")
                    else:
                        ok, msg = db.register(u, e, p)
                        (st.success if ok else st.error)(msg)


# ---------------------------------------------------------------- Beranda
def halaman_beranda():
    ui.md(
        '<div class="hero"><div class="eyebrow">Beranda</div>'
        '<h1>Klasifikasi citra dermatoskopi berbasis CNN</h1>'
        '<p>Sistem mengenali tujuh kategori lesi kulit pada dataset HAM10000 menggunakan model '
        'MobileNetV2 hasil transfer learning, lalu menunjukkan apakah lesi tersebut berpotensi kanker.</p>'
        '</div>'
    )
    ui.md(
        '<div class="steps">'
        '<div class="step"><div class="num">1</div><h4>Unggah citra</h4>'
        '<p>Pilih citra dermatoskopi berformat JPG atau JPEG dan periksa pratinjaunya.</p></div>'
        '<div class="step"><div class="num">2</div><h4>Jalankan klasifikasi</h4>'
        '<p>Citra diproses (RGB, 224×224 piksel, normalisasi) lalu diklasifikasikan oleh model.</p></div>'
        '<div class="step"><div class="num">3</div><h4>Tinjau hasil</h4>'
        '<p>Lihat jenis lesi, probabilitas tiap kategori, dan simpan otomatis ke riwayat.</p></div>'
        '</div>'
    )
    a, _ = st.columns([1, 4])
    if a.button("Mulai Analisis", type="primary", icon=":material/arrow_forward:", width="stretch"):
        go("Upload Gambar")
    st.write("")
    ui.page_header("Kategori", "Tujuh kategori lesi HAM10000")
    ui.lesion_grid([(c, LESION_INFO[c][0], LESION_INFO[c][1]) for c in CLASS_CODES])
    st.write("")
    ui.note(DISCLAIMER_HTML)


# ---------------------------------------------------------------- Upload
def halaman_upload():
    ui.page_header("Analisis baru", "Unggah citra dermatoskopi",
                   "Pilih citra lesi kulit hasil dermatoskop berformat <b>JPG atau JPEG</b>, "
                   "periksa pratinjaunya, lalu jalankan klasifikasi.")
    left, right = st.columns([1.1, 1], gap="large")
    with left:
        f = st.file_uploader("Pilih gambar", type=None, accept_multiple_files=False)
        valid = False
        if f is not None:
            ext = f.name.rsplit(".", 1)[-1].lower() if "." in f.name else ""
            if ext not in ALLOWED_TYPES:
                st.error(f"Format berkas .{ext or '?'} tidak didukung. Gunakan berkas JPG atau JPEG.")
            else:
                valid = True

        clicked = st.button("Klasifikasi Citra", type="primary", icon=":material/biotech:", width="stretch")
        st.write("")
        ui.md(
            '<div class="card"><div class="eyebrow">Panduan citra</div><ul class="guide">'
            '<li>Gunakan citra dari dermatoskop, bukan foto kamera biasa.</li>'
            '<li>Pastikan lesi berada di tengah dan terlihat jelas, tidak buram.</li>'
            '<li>Format JPG/JPEG, ukuran maksimal 10 MB.</li>'
            '<li>Satu citra hanya berisi satu lesi.</li></ul></div>'
        )
    with right:
        if valid:
            st.image(f, caption=f.name, width="stretch")
        else:
            ui.md('<div class="empty">Pratinjau citra akan tampil di sini<br>setelah berkas dipilih.</div>')

    if clicked:
        if f is None:
            st.warning("Silakan pilih gambar terlebih dahulu.")
        elif not valid:
            st.error("Berkas tidak valid. Pilih berkas JPG atau JPEG.")
        else:
            data = f.getvalue()
            try:
                with st.spinner("Memproses citra dan menjalankan model..."):
                    idx, probs = prediksi(get_model(), data)
                hid = db.simpan_hasil(ss.user["id_pengguna"], idx, probs, data)
                go("Hasil Analisis", hasil_id=hid)
            except CitraTidakValid as e:
                st.error(f"Gagal memproses citra: {e}")
            except Exception:
                st.error("Terjadi kegagalan saat pemrosesan atau prediksi. Hasil tidak dapat ditampilkan.")


# ---------------------------------------------------------------- Hasil
def tampil_hasil(r):
    probs = json.loads(r["probabilitas_semua"])
    left, right = st.columns([1, 1.25], gap="large")
    with left:
        st.image(r["citra"], width="stretch")
        ui.md(f'<div style="color:#5B6B73;font-size:.85rem;margin-top:.3rem">'
              f'ID analisis #{r["id_klasifikasi"]} · {ui.esc(r["tanggal_klasifikasi"])}</div>')
    with right:
        ui.verdict(bool(r["berpotensi_kanker"]))
        akurasi = f"{MODEL_ACCURACY * 100:.2f}%" if MODEL_ACCURACY is not None else "Belum dievaluasi"
        ui.kpis([
            ("Jenis lesi", f"{r['nama_lesi']} ({r['kode_lesi'].upper()})", True),
            ("Probabilitas prediksi", f"{r['probabilitas'] * 100:.2f}%", False),
            ("Akurasi model (data uji)", akurasi, False),
        ])
        ui.note(DISCLAIMER_HTML)
    st.write("")
    ui.page_header("Rincian", "Probabilitas per kategori")
    rows = sorted(
        [(c, LESION_INFO[c][0], p) for c, p in zip(CLASS_CODES, probs)], key=lambda x: x[2], reverse=True
    )
    ui.prob_bars(rows)


def halaman_hasil():
    ui.page_header("Hasil", "Hasil analisis")
    r = db.detail(ss.hasil_id, ss.user["id_pengguna"]) if ss.hasil_id else None
    if not r:
        st.info("Belum ada hasil analisis. Silakan unggah citra terlebih dahulu.")
        if st.button("Ke halaman upload", icon=":material/upload:"):
            go("Upload Gambar")
        return
    tampil_hasil(r)
    st.write("")
    a, b, _ = st.columns([1, 1, 2.5])
    if a.button("Kembali ke Beranda", icon=":material/arrow_back:", width="stretch"):
        go("Beranda")
    if b.button("Analisis Gambar Lain", type="primary", icon=":material/add_photo_alternate:", width="stretch"):
        go("Upload Gambar")


# ---------------------------------------------------------------- Riwayat
def halaman_riwayat():
    ui.page_header("Riwayat", "Riwayat analisis",
                   "Seluruh hasil klasifikasi yang pernah Anda jalankan tersimpan di sini.")
    rows = db.riwayat(ss.user["id_pengguna"])
    if not rows:
        st.info("Belum ada riwayat klasifikasi.")
        return
    df = pd.DataFrame(rows)
    df["tanggal"] = pd.to_datetime(df["tanggal_klasifikasi"])

    c1, c2, c3 = st.columns([2, 1, 1])
    q = c1.text_input("Cari", placeholder="Tanggal (YYYY-MM-DD) atau jenis lesi")
    d_from = c2.date_input("Dari tanggal", value=df["tanggal"].min().date())
    d_to = c3.date_input("Sampai tanggal", value=df["tanggal"].max().date())

    m = (df["tanggal"].dt.date >= d_from) & (df["tanggal"].dt.date <= d_to)
    if q:
        ql = q.lower()
        m &= (
            df["tanggal_klasifikasi"].str.contains(ql, regex=False)
            | df["nama_lesi"].str.lower().str.contains(ql, regex=False)
            | df["kode_lesi"].str.contains(ql, regex=False)
        )
    df = df[m]

    total, risiko = len(df), int(df["berpotensi_kanker"].sum()) if len(df) else 0
    ui.kpis([("Total analisis", str(total), False), ("Berpotensi kanker", str(risiko), False)])

    tabel = pd.DataFrame({
        "No": range(1, len(df) + 1),
        "ID": df["id_klasifikasi"].values,
        "Tanggal & Waktu": df["tanggal_klasifikasi"].values,
        "Hasil Klasifikasi": ["Berpotensi Kanker" if k else "Tidak Berpotensi" for k in df["berpotensi_kanker"]],
        "Jenis Lesi": df["nama_lesi"].values,
        "Probabilitas": [f"{p * 100:.2f}%" for p in df["probabilitas"]],
        "Status": "Tersimpan",
    })
    st.dataframe(tabel, hide_index=True, width="stretch")

    if len(df):
        c1, c2 = st.columns([3, 1], vertical_alignment="bottom")
        pilih = c1.selectbox(
            "Pilih data untuk dilihat",
            df["id_klasifikasi"].tolist(),
            format_func=lambda i: f"#{i} · " + df.loc[df.id_klasifikasi == i, "tanggal_klasifikasi"].iloc[0]
            + " · " + df.loc[df.id_klasifikasi == i, "nama_lesi"].iloc[0],
        )
        if c2.button("Lihat Detail", type="primary", icon=":material/visibility:", width="stretch"):
            go("Hasil Analisis", hasil_id=pilih)


# ---------------------------------------------------------------- Router
if ss.user is None:
    halaman_login()
else:
    with st.sidebar:
        ui.brand()
        ui.user_box(ss.user["username_pengguna"])
        ui.md('<div class="navlabel">Menu</div>')
        pages = ["Beranda", "Upload Gambar", "Hasil Analisis", "Riwayat"]
        choice = st.radio("Menu", pages, index=pages.index(ss.page), label_visibility="collapsed")
        if choice != ss.page:
            go(choice)
        st.divider()
        if st.button("Keluar", icon=":material/logout:"):
            ss.user, ss.hasil_id = None, None
            go("Beranda")
    {
        "Beranda": halaman_beranda,
        "Upload Gambar": halaman_upload,
        "Hasil Analisis": halaman_hasil,
        "Riwayat": halaman_riwayat,
    }[ss.page]()
