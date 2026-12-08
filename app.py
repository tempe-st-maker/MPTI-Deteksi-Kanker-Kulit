import json

import pandas as pd
import streamlit as st

import db
from config import ALLOWED_TYPES, CLASS_CODES, DISCLAIMER, LESION_INFO, MODEL_ACCURACY
from inference import CitraTidakValid, muat_model, prediksi

st.set_page_config(page_title="Deteksi Kanker Kulit", page_icon="🩺", layout="wide")
db.init_db()


@st.cache_resource(show_spinner="Memuat model CNN...")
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


# ---------------------------------------------------------------- Login
def halaman_login():
    st.title("🩺 Deteksi Kanker Kulit")
    st.caption("Klasifikasi citra dermatoskopi menggunakan CNN (MobileNetV2) — dataset HAM10000")
    col, _ = st.columns([1, 1])
    with col:
        tab_login, tab_daftar = st.tabs(["Login", "Daftar Akun"])
        with tab_login:
            with st.form("login"):
                ident = st.text_input("Username atau Email")
                pw = st.text_input("Kata Sandi", type="password")
                if st.form_submit_button("Login", type="primary", width='stretch'):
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
                p = st.text_input("Kata Sandi", type="password")
                if st.form_submit_button("Daftar", width='stretch'):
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
    st.title("🩺 Aplikasi Deteksi Kanker Kulit")
    st.write(
        "Aplikasi ini mengklasifikasikan citra **dermatoskopi** lesi kulit ke dalam tujuh kategori "
        "diagnostik dataset HAM10000 menggunakan model Convolutional Neural Network (MobileNetV2 "
        "transfer learning), lalu menunjukkan apakah lesi tersebut **berpotensi kanker**."
    )
    df = pd.DataFrame(
        [(c.upper(), LESION_INFO[c][0], "Ya" if LESION_INFO[c][1] else "Tidak") for c in CLASS_CODES],
        columns=["Kode", "Jenis Lesi", "Berpotensi Kanker"],
    )
    st.dataframe(df, hide_index=True, width='stretch')
    st.info(DISCLAIMER)
    if st.button("Mulai Analisis →", type="primary"):
        go("Upload Gambar")


# ---------------------------------------------------------------- Upload
def halaman_upload():
    st.title("Upload Citra Dermatoskopi")
    st.write("Unggah citra lesi kulit hasil dermatoskop berformat **JPG atau JPEG**.")
    f = st.file_uploader("Pilih gambar", type=None, accept_multiple_files=False)
    valid = False
    if f is not None:
        ext = f.name.rsplit(".", 1)[-1].lower() if "." in f.name else ""
        if ext not in ALLOWED_TYPES:
            st.error(f"Format berkas **.{ext or '?'}** tidak didukung. Gunakan berkas JPG atau JPEG.")
        else:
            valid = True
            st.image(f, caption="Pratinjau citra", width=320)

    if st.button("🔍 Klasifikasi", type="primary"):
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
    c1, c2 = st.columns([1, 1.3])
    with c1:
        st.image(r["citra"], caption=f"Citra dianalisis — {r['tanggal_klasifikasi']}", width='stretch')
    with c2:
        if r["berpotensi_kanker"]:
            st.error("### ⚠️ Berpotensi Kanker Kulit")
        else:
            st.success("### ✅ Tidak Berpotensi Kanker (Lesi Jinak)")
        st.metric("Jenis lesi", f"{r['nama_lesi']} ({r['kode_lesi'].upper()})")
        st.metric("Probabilitas prediksi", f"{r['probabilitas'] * 100:.2f}%")
        if MODEL_ACCURACY is not None:
            st.metric("Akurasi model (data uji)", f"{MODEL_ACCURACY * 100:.2f}%")
        else:
            st.caption("Akurasi model: belum dievaluasi.")
    st.subheader("Probabilitas per kategori")
    df = pd.DataFrame(
        {"Kategori": [f"{c.upper()} – {LESION_INFO[c][0]}" for c in CLASS_CODES],
         "Probabilitas (%)": [round(p * 100, 2) for p in probs]}
    ).sort_values("Probabilitas (%)", ascending=False)
    st.bar_chart(df, x="Kategori", y="Probabilitas (%)", horizontal=True)
    st.warning(DISCLAIMER)


def halaman_hasil():
    st.title("Hasil Analisis")
    r = db.detail(ss.hasil_id, ss.user["id_pengguna"]) if ss.hasil_id else None
    if not r:
        st.info("Belum ada hasil analisis. Silakan unggah citra terlebih dahulu.")
        if st.button("Ke halaman upload"):
            go("Upload Gambar")
        return
    tampil_hasil(r)
    a, b, _ = st.columns([1, 1, 3])
    if a.button("← Kembali ke Beranda"):
        go("Beranda")
    if b.button("Analisis gambar lain", type="primary"):
        go("Upload Gambar")


# ---------------------------------------------------------------- Riwayat
def halaman_riwayat():
    st.title("Riwayat Analisis")
    rows = db.riwayat(ss.user["id_pengguna"])
    if not rows:
        st.info("Belum ada riwayat klasifikasi.")
        return
    df = pd.DataFrame(rows)
    df["tanggal"] = pd.to_datetime(df["tanggal_klasifikasi"])

    c1, c2, c3 = st.columns([2, 1, 1])
    q = c1.text_input("Cari (tanggal YYYY-MM-DD atau jenis lesi)")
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
    st.caption(f"{len(df)} data ditemukan")

    tabel = pd.DataFrame({
        "No": range(1, len(df) + 1),
        "ID": df["id_klasifikasi"].values,
        "Tanggal & Waktu": df["tanggal_klasifikasi"].values,
        "Hasil Klasifikasi": ["Berpotensi Kanker" if k else "Tidak Berpotensi" for k in df["berpotensi_kanker"]],
        "Jenis Lesi": df["nama_lesi"].values,
        "Probabilitas": [f"{p * 100:.2f}%" for p in df["probabilitas"]],
        "Status": "Tersimpan",
    })
    st.dataframe(tabel, hide_index=True, width='stretch')

    if len(df):
        pilih = st.selectbox(
            "Lihat Detail",
            df["id_klasifikasi"].tolist(),
            format_func=lambda i: f"ID {i} — " + df.loc[df.id_klasifikasi == i, "tanggal_klasifikasi"].iloc[0]
            + " — " + df.loc[df.id_klasifikasi == i, "nama_lesi"].iloc[0],
        )
        if st.button("Lihat Detail", type="primary"):
            go("Hasil Analisis", hasil_id=pilih)


# ---------------------------------------------------------------- Router
if ss.user is None:
    halaman_login()
else:
    with st.sidebar:
        st.markdown(f"👤 **{ss.user['username_pengguna']}**")
        pages = ["Beranda", "Upload Gambar", "Hasil Analisis", "Riwayat"]
        choice = st.radio("Menu", pages, index=pages.index(ss.page))
        if choice != ss.page:
            go(choice)
        st.divider()
        if st.button("Logout"):
            ss.user, ss.hasil_id = None, None
            go("Beranda")
    {
        "Beranda": halaman_beranda,
        "Upload Gambar": halaman_upload,
        "Hasil Analisis": halaman_hasil,
        "Riwayat": halaman_riwayat,
    }[ss.page]()
