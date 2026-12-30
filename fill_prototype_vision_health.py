# -*- coding: utf-8 -*-
"""Mengisi canvas Prototype Vision Canvas berdasarkan BAB I bagian G (Health)."""
from pathlib import Path
import pymupdf
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Cm
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "acuan" / "11.Prototype_Vision_Canvas_Basic_EN.pdf"
OUT = ROOT / "laporan" / "canvas"
OUT.mkdir(parents=True, exist_ok=True)
PNG = OUT / "Prototype_Vision_Canvas_Health_filled.png"
DOCX = ROOT / "acuan" / "11.Prototype_Vision_Canvas_Health.docx"

SCALE = 2.4
BLUE = (28, 78, 155)
DARK = (22, 62, 126)
FONT_DIR = Path(r"C:\Windows\Fonts")


def font(size, bold=False):
    names = ["arialbd.ttf", "arial.ttf"] if bold else ["arial.ttf"]
    for n in names:
        p = FONT_DIR / n
        if p.exists():
            return ImageFont.truetype(str(p), round(size * SCALE))
    return ImageFont.load_default()


def wrap(draw, text, f, w):
    out = []
    for para in text.split("\n"):
        cur = ""
        for word in para.split():
            trial = (cur + " " + word).strip()
            if not cur or draw.textlength(trial, font=f) <= w:
                cur = trial
            else:
                out.append(cur)
                cur = word
        if cur:
            out.append(cur)
    return out


def block(draw, x, y, w, text, size=7, fill=BLUE, lh=1.15, bold=False):
    f = font(size, bold)
    yy = round(y * SCALE)
    for line in wrap(draw, text, f, w * SCALE):
        draw.text((round(x * SCALE), yy), line, font=f, fill=fill)
        yy += round(size * lh * SCALE)


def main():
    pdf = pymupdf.open(str(TEMPLATE))
    pix = pdf[0].get_pixmap(matrix=pymupdf.Matrix(SCALE, SCALE), alpha=False)
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    d = ImageDraw.Draw(im)

    # Metadata pada kolom Project / Team / Version & Date (kiri atas).
    block(d, 51, 4, 90, "Health", 5.6, DARK, 1.0, True)
    block(d, 51, 11, 90, "Ipan Ramadan", 5.6, DARK, 1.0, True)
    block(d, 76, 18, 110, "v1.0, 15 Desember 2026", 5.6, DARK, 1.0, True)

    # Vision Statement: isi di bawah deskripsi bawaan template.
    vision = (
        "Platform diagnosis kesehatan organisasi UMKM berbasis web yang mudah digunakan, "
        "terukur, dan terintegrasi dengan otomatisasi pelaporan untuk mendorong tata kelola "
        "usaha yang sehat, mandiri, dan berkelanjutan."
    )
    block(d, 42, 121, 758, vision, 5.8, BLUE, 1.08)

    # Empat kolom: Target Group, Needs, Products, Benefit.
    target_group = (
        "• Pemilik dan pengelola UMKM mikro–kecil yang ingin mengevaluasi kesehatan "
        "organisasi usaha secara terukur.\n"
        "• Karyawan atau anggota tim yang menilai lingkungan kerja, keterlibatan "
        "pemimpin, dan nilai organisasi berdasarkan pengalaman sehari-hari.\n"
        "• Guru, konsultan, dan pendamping UMKM sebagai alat bantu diskusi; "
        "perancangan utama tetap berpusat pada pemilik dan karyawan."
    )
    needs = (
        "• Proses asesmen yang sederhana dan sesuai peran.\n"
        "• Hasil evaluasi tersaji secara visual dan dapat diterjemahkan menjadi "
        "langkah perbaikan.\n"
        "• Keberlanjutan data profil dan asesmen, prediksi tervalidasi, serta "
        "notifikasi otomatis agar informasi penting tidak terlewat.\n"
        "• Transparansi batas kemampuan sistem, termasuk keterangan bahwa evaluasi "
        "kebergunaan (SUS) berstatus simulasi/dummy karena responden nyata belum "
        "dikumpulkan."
    )
    products = (
        "• Aplikasi web Health: asesmen enam faktor, dashboard grafik radar dan batang, "
        "perbandingan, rekomendasi, eksplorasi otomatis, riwayat asesmen, pengaturan "
        "akun, dan unduh laporan PDF.\n"
        "• API PHP dan MySQL untuk autentikasi, profil, data usaha, dan asesmen.\n"
        "• n8n untuk prediksi, monitoring, laporan SQL harian, pencatatan prediksi_log, "
        "serta notifikasi Telegram."
    )
    benefit = (
        "• Gambaran kondisi organisasi usaha yang lebih objektif dan terstruktur.\n"
        "• Pemilik menentukan prioritas perbaikan berbasis data; karyawan menyampaikan "
        "penilaian secara terukur sesuai peran.\n"
        "• Mendorong budaya pengambilan keputusan berbasis data dan tata kelola UMKM "
        "yang sehat, mandiri, dan berkelanjutan."
    )
    # Isi dimulai setelah label kolom dan dibuat ringkas agar tetap berada di dalam garis.
    block(d, 42, 187, 168, target_group, 5.0, BLUE, 1.08)
    block(d, 232, 187, 158, needs, 5.0, BLUE, 1.08)
    block(d, 412, 187, 158, products, 5.0, BLUE, 1.08)
    block(d, 594, 187, 168, benefit, 5.0, BLUE, 1.08)

    im.save(PNG, optimize=True)

    doc = Document()
    sec = doc.sections[0]
    sec.orientation = WD_ORIENT.LANDSCAPE
    sec.page_width = Cm(29.7)
    sec.page_height = Cm(21)
    sec.top_margin = sec.bottom_margin = sec.left_margin = sec.right_margin = Cm(0)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = 0
    p.paragraph_format.line_spacing = 1
    p.add_run().add_picture(str(PNG), width=Cm(29.7), height=Cm(21))
    doc.core_properties.title = "Prototype Vision Canvas – Health"
    doc.core_properties.subject = "Prototype Vision Canvas berdasarkan BAB I bagian G"
    doc.core_properties.author = "Ipan Ramadan"
    doc.save(DOCX)
    print(f"PNG saved: {PNG}")
    print(f"DOCX saved: {DOCX}")


if __name__ == "__main__":
    main()
