"""Menghitung skor System Usability Scale (SUS).

Pemakaian:
  python scripts/hitung_sus.py 4,2,4,1,4,2,5,1,4,2
  python scripts/hitung_sus.py --csv sus_jawaban.csv
"""

import csv
import sys


def skor_sus(jawaban):
    if len(jawaban) != 10:
        raise ValueError("Butuh tepat 10 jawaban")

    values = []
    for i, text in enumerate(jawaban):
        v = int(str(text).strip())
        if v < 1 or v > 5:
            raise ValueError(f"Jawaban ke-{i + 1} di luar rentang 1-5")
        values.append(v)

    skor = []
    for i, v in enumerate(values):
        skor.append(v - 1 if i % 2 == 0 else 5 - v)

    return sum(skor) * 2.5, skor


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)

    if sys.argv[1] == "--csv":
        if len(sys.argv) < 3:
            raise SystemExit("Usage: hitung_sus.py --csv <file.csv>")

        hasil = []
        with open(sys.argv[2], newline="", encoding="utf-8") as f:
            for baris in csv.reader(f):
                if not baris or not any(str(x).strip() for x in baris):
                    continue
                nilai, _ = skor_sus(baris[:10])
                hasil.append(nilai)
                print(f"Responden {len(hasil)}: {nilai:.1f}")

        if not hasil:
            raise SystemExit("Tidak ada data di CSV")

        rata = sum(hasil) / len(hasil)
        print(f"\nJumlah responden : {len(hasil)}")
        print(f"Rata-rata SUS    : {rata:.1f}")
        print(
            "Kategori         : "
            + (
                "di atas rata-rata (>68)"
                if rata > 68
                else "di bawah rata-rata"
            )
        )
        print(
            "Target modul     : "
            + ("TERCAPAI (>=80)" if rata >= 80 else "belum tercapai (<80)")
        )
    else:
        nilai, skor = skor_sus(sys.argv[1].split(","))
        print("Skor per butir :", ", ".join(str(x) for x in skor))
        print("Jumlah         :", sum(skor))
        print(f"Skor SUS       : {nilai:.1f}")
        print(
            "Kategori       : "
            + ("di atas rata-rata (>68)" if nilai > 68 else "di bawah rata-rata")
        )


if __name__ == "__main__":
    main()
