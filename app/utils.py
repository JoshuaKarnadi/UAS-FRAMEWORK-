"""Fungsi bantu: parsing input form & validasi sederhana."""
import math
import re
from typing import Optional

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def parse_float(teks: Optional[str], label: str, minimum: Optional[float] = None,
                maximum: Optional[float] = None) -> float:
    bersih = (teks or "").strip().replace(",", ".")
    try:
        nilai = float(bersih)
    except ValueError:
        raise ValueError(f"{label} harus berupa angka.")
    if math.isnan(nilai) or math.isinf(nilai):
        raise ValueError(f"{label} harus berupa angka.")
    if minimum is not None and nilai < minimum:
        raise ValueError(f"{label} minimal {minimum:g}.")
    if maximum is not None and nilai > maximum:
        raise ValueError(f"{label} maksimal {maximum:g}.")
    return nilai


def parse_int(teks: Optional[str], label: str, minimum: Optional[int] = None,
              maximum: Optional[int] = None) -> int:
    nilai = parse_float(teks, label, minimum, maximum)
    if nilai != int(nilai):
        raise ValueError(f"{label} harus bilangan bulat.")
    return int(nilai)


def safe_next(url: Optional[str], default: str = "/") -> str:
    """Hanya izinkan redirect ke path internal (cegah open redirect)."""
    if url and url.startswith("/") and not url.startswith("//") and "\\" not in url:
        return url
    return default
