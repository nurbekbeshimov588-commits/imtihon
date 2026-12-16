"""Vazifalar ro'yxatini boshqarish dasturi (SQLite)."""

import sqlite3
from datetime import datetime
from pathlib import Path

# Baza fayli dastur joylashgan papkada yaratiladi
BAZA = Path(__file__).with_name("vazifalar.db")


def jadval_yaratish(ulanish):
    """Jadval mavjud bo'lmasa, uni yaratadi."""
    ulanish.execute("""
        CREATE TABLE IF NOT EXISTS vazifalar (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            fan       TEXT    NOT NULL,
            vazifa    TEXT    NOT NULL,
            muddat    TEXT    NOT NULL,           -- YYYY-MM-DD
            bajarildi INTEGER NOT NULL DEFAULT 0  -- 0: yo'q, 1: ha
        )
    """)
    ulanish.commit()


def matn_sorash(savol):
    """Bo'sh bo'lmagan matn so'raydi."""
    while True:
        matn = input(savol).strip()
        if matn:
            return matn
        print("Qiymat bo'sh bo'lmasligi kerak.")


def sana_sorash(savol):
    """To'g'ri sana kiritilguncha so'raydi."""
    while True:
        matn = input(savol).strip()
        try:
            return datetime.strptime(matn, "%Y-%m-%d").date().isoformat()
        except ValueError:
            print("Sanani YYYY-MM-DD ko'rinishida kiriting, masalan 2026-12-25.")


def id_sorash():
    """Vazifa ID raqamini so'raydi."""
    while True:
        matn = input("Vazifa ID: ").strip()
        if matn.isdecimal() and len(matn) <= 15:
            return int(matn)
        print("ID butun son bo'lishi kerak.")


def qoshish(ulanish):
    """Yangi vazifa qo'shadi."""
    fan = matn_sorash("Fan: ")
    vazifa = matn_sorash("Vazifa: ")
    muddat = sana_sorash("Muddat (YYYY-MM-DD): ")
    ulanish.execute(
        "INSERT INTO vazifalar (fan, vazifa, muddat) VALUES (?, ?, ?)",
        (fan, vazifa, muddat),
    )
    ulanish.commit()  # saqlanmasa, DB Browser'da ko'rinmaydi
    print("Vazifa qo'shildi.")


def royxat(ulanish):
    """Barcha vazifalarni muddat bo'yicha chiqaradi."""
    qatorlar = ulanish.execute(
        "SELECT id, fan, vazifa, muddat, bajarildi FROM vazifalar ORDER BY muddat"
    ).fetchall()
    if not qatorlar:
        print("Ro'yxat bo'sh.")
        return
    for id_, fan, vazifa, muddat, bajarildi in qatorlar:
        holat = "bajarildi" if bajarildi else "bajarilmagan"
        print(f"{id_}. {fan} | {vazifa} | {muddat} | {holat}")


def belgilash(ulanish):
    """Vazifani bajarildi deb belgilaydi."""
    natija = ulanish.execute(
        "UPDATE vazifalar SET bajarildi = 1 WHERE id = ?", (id_sorash(),)
    )
    ulanish.commit()
    print("Bajarildi deb belgilandi." if natija.rowcount else "Bunday ID yo'q.")


def ochirish(ulanish):
    """Vazifani o'chiradi."""
    natija = ulanish.execute(
        "DELETE FROM vazifalar WHERE id = ?", (id_sorash(),)
    )
    ulanish.commit()
    print("Vazifa o'chirildi." if natija.rowcount else "Bunday ID yo'q.")


def main():
    ulanish = sqlite3.connect(BAZA)
    try:
        jadval_yaratish(ulanish)
        while True:
            print("\n1. Qo'shish")
            print("2. Ro'yxat")
            print("3. Bajarildi deb belgilash")
            print("4. O'chirish")
            print("0. Chiqish")
            tanlov = input("Tanlov: ").strip()

            try:
                if tanlov == "1":
                    qoshish(ulanish)
                elif tanlov == "2":
                    royxat(ulanish)
                elif tanlov == "3":
                    belgilash(ulanish)
                elif tanlov == "4":
                    ochirish(ulanish)
                elif tanlov == "0":
                    print("Dastur tugadi.")
                    break
                else:
                    print("Noto'g'ri tanlov.")
            except sqlite3.Error as xato:
                # Xato yashirilmaydi, sababi ko'rsatiladi
                ulanish.rollback()
                print(f"Baza xatosi: {xato}")
    finally:
        ulanish.close()


if __name__ == "__main__":
    main()