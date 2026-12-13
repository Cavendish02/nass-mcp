"""Hijri (Umm al-Qura) <-> Gregorian, via hijridate."""

from __future__ import annotations

from datetime import date

from hijridate import Gregorian, Hijri

HIJRI_MONTHS = [
    "محرم",
    "صفر",
    "ربيع الأول",
    "ربيع الآخر",
    "جمادى الأولى",
    "جمادى الآخرة",
    "رجب",
    "شعبان",
    "رمضان",
    "شوال",
    "ذو القعدة",
    "ذو الحجة",
]
WEEKDAYS = ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]


def hijri_to_gregorian(year: int, month: int, day: int) -> dict:
    g = Hijri(year, month, day).to_gregorian()
    return {"gregorian": g.isoformat(), "weekday_ar": WEEKDAYS[g.weekday()]}


def gregorian_to_hijri(year: int, month: int, day: int) -> dict:
    h = Gregorian(year, month, day).to_hijri()
    return {
        "hijri": f"{h.year:04d}-{h.month:02d}-{h.day:02d}",
        "text_ar": f"{h.day} {HIJRI_MONTHS[h.month - 1]} {h.year} هـ",
        "weekday_ar": WEEKDAYS[date(year, month, day).weekday()],
    }
