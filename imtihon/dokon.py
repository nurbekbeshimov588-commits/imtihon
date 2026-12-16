"""Do'kon mahsulotlarini boshqarish dasturi (SQLite)."""

import sqlite3
from contextlib import closing
from pathlib import Path

# Baza fayli dastur joylashgan papkada saqlanadi
BAZA = Path(__file__).with_name("dokon.db")


def jadval_yaratish(ulanish):
    """Jadval mavjud bo'lmasa, uni yaratadi."""
    with ulanish:  # o'zgarishlar avtomatik saqlanadi
        ulanish.execute("""
            CREATE TABLE IF NOT EXISTS mahsulotlar (
                id      INTEGER PRIMARY KEY AUTOINCREMENT,
                nomi    TEXT    NOT NULL,
                narxi   INTEGER NOT NULL CHECK (narxi >= 0),    -- so'mda
                miqdori INTEGER NOT NULL CHECK (miqdori >= 0)
            )
        """)


def matn_sorash(savol):
    """Bo'sh bo'lmagan matn so'raydi."""
    while True:
        matn = input(savol).strip()
        if matn:
            return matn
        print("Qiymat bo'sh bo'lmasligi kerak.")


def son_sorash(savol):
    """Manfiy bo'lmagan butun son so'raydi."""
    while True:
        matn = input(savol).strip()
        # isdecimal faqat raqamlardan iborat matnni qabul qiladi
        if matn.isdecimal() and len(matn) <= 15:
            return int(matn)
        print("0 yoki musbat butun son kiriting (15 xonagacha).")


def korsatish(qatorlar):
    """Mahsulotlar ro'yxatini chiqaradi."""
    if not qatorlar:
        print("Mahsulot topilmadi.")
        return
    for id_, nomi, narxi, miqdori in qatorlar:
        print(f"{id_}. {nomi} | narxi: {narxi} so'm | miqdori: {miqdori}")


def qoshish(ulanish):
    nomi = matn_sorash("Nomi: ")
    narxi = son_sorash("Narxi: ")
    miqdori = son_sorash("Miqdori: ")
    with ulanish:
        # "?" belgilari SQL in'eksiyadan himoya qiladi
        ulanish.execute(
            "INSERT INTO mahsulotlar (nomi, narxi, miqdori) VALUES (?, ?, ?)",
            (nomi, narxi, miqdori),
        )
    print("Mahsulot qo'shildi.")


def royxat(ulanish):
    korsatish(ulanish.execute("SELECT * FROM mahsulotlar ORDER BY id").fetchall())


def qidirish(ulanish):
    soz = matn_sorash("Qidirilayotgan nom: ")
    korsatish(ulanish.execute(
        "SELECT * FROM mahsulotlar WHERE nomi LIKE ?", (f"%{soz}%",)
    ).fetchall())


def ozgartirish(ulanish):
    id_ = son_sorash("Mahsulot ID: ")
    narxi = son_sorash("Yangi narxi: ")
    miqdori = son_sorash("Yangi miqdori: ")
    with ulanish:
        natija = ulanish.execute(
            "UPDATE mahsulotlar SET narxi = ?, miqdori = ? WHERE id = ?",
            (narxi, miqdori, id_),
        )
    print("O'zgartirildi." if natija.rowcount else "Bunday ID topilmadi.")


def ochirish(ulanish):
    id_ = son_sorash("Mahsulot ID: ")
    # O'chirishdan oldin tasdiq so'raladi
    if input("Rostdan o'chirilsinmi? (ha/yo'q): ").strip().lower() != "ha":
        print("Bekor qilindi.")
        return
    with ulanish:
        natija = ulanish.execute("DELETE FROM mahsulotlar WHERE id = ?", (id_,))
    print("O'chirildi." if natija.rowcount else "Bunday ID topilmadi.")


def main():
    amallar = {
        "1": qoshish,
        "2": royxat,
        "3": qidirish,
        "4": ozgartirish,
        "5": ochirish,
    }
    # closing dastur tugaganda ulanishni yopadi
    with closing(sqlite3.connect(BAZA)) as ulanish:
        jadval_yaratish(ulanish)
        while True:
            print("\n1-Qo'shish 2-Ro'yxat 3-Qidirish "
                  "4-O'zgartirish 5-O'chirish 0-Chiqish")
            tanlov = input("Tanlov: ").strip()
            if tanlov == "0":
                break
            if tanlov not in amallar:
                print("Noto'g'ri tanlov.")
                continue
            try:
                amallar[tanlov](ulanish)
            except sqlite3.Error as xato:
                # Xato yashirilmaydi, sababi ko'rsatiladi
                print(f"Baza xatosi: {xato}")


if __name__ == "__main__":
    main()