"""Modul preprocessing (PraPemrosesCitra) dan model (ModelKlasifikasi)."""
import io

import numpy as np
from PIL import Image, UnidentifiedImageError

from config import IMG_SIZE, MODEL_PATH


class CitraTidakValid(Exception):
    pass


def validasi_citra(data: bytes) -> Image.Image:
    try:
        img = Image.open(io.BytesIO(data))
        img.verify()
        img = Image.open(io.BytesIO(data))
        if img.format not in ("JPEG", "MPO"):
            raise CitraTidakValid("Format berkas harus JPG atau JPEG.")
        return img
    except (UnidentifiedImageError, OSError) as e:
        raise CitraTidakValid("Citra tidak dapat dibaca.") from e


def preprocess(img: Image.Image) -> np.ndarray:
    img = img.convert("RGB")                       # konversi RGB
    img = img.resize(IMG_SIZE, Image.BILINEAR)     # resize 224x224
    arr = np.asarray(img, dtype=np.float32) / 255.0  # normalisasi 0-1
    return np.expand_dims(arr, 0)


def muat_model():
    import keras
    return keras.saving.load_model(MODEL_PATH, compile=False)


def prediksi(model, data: bytes):
    x = preprocess(validasi_citra(data))
    probs = model.predict(x, verbose=0)[0]
    if not np.all(np.isfinite(probs)):
        raise RuntimeError("Model tidak menghasilkan prediksi yang valid.")
    return int(np.argmax(probs)), probs
