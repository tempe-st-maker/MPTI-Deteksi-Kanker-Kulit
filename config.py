"""Konfigurasi model dan label. Ubah di sini jika urutan label dari dataset berbeda."""

MODEL_PATH = "model/best_skin_cancer_model.keras"
IMG_SIZE = (224, 224)

# Urutan indeks output model (0-6). Asumsi: urutan alfabet nama folder kelas.
# WAJIB dikonfirmasi dengan struktur folder dataset Albert.
CLASS_CODES = ["akiec", "bcc", "bkl", "df", "mel", "nv", "vasc"]

LESION_INFO = {
    "akiec": ("Actinic Keratoses / Karsinoma Intraepitel", True),
    "bcc": ("Basal Cell Carcinoma (Karsinoma Sel Basal)", True),
    "bkl": ("Benign Keratosis-like Lesions (Keratosis Jinak)", False),
    "df": ("Dermatofibroma", False),
    "mel": ("Melanoma", True),
    "nv": ("Melanocytic Nevi (Tahi Lalat)", False),
    "vasc": ("Vascular Lesions (Lesi Vaskular)", False),
}

# Akurasi model pada data uji. Isi setelah evaluasi; None = belum dievaluasi.
MODEL_ACCURACY = None

ALLOWED_TYPES = ["jpg", "jpeg"]
DISCLAIMER = (
    "Hasil klasifikasi ini merupakan keluaran model dan hanya berfungsi sebagai alat bantu "
    "skrining awal. Hasil ini **bukan diagnosis medis** dan tidak menggantikan pemeriksaan "
    "oleh dokter. Jika Anda memiliki lesi kulit yang mencurigakan, segera konsultasikan ke tenaga medis."
)
