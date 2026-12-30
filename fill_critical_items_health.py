# -*- coding: utf-8 -*-
"""Mengisi template Critical Items Diagram dengan isi BAB I bagian G untuk Health."""
from pathlib import Path
import textwrap
import pymupdf
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Cm
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "acuan" / "7.Critical_Items_Diagram_Basic_EN.pdf"
OUT_DIR = ROOT / "laporan" / "canvas"
OUT_DIR.mkdir(parents=True, exist_ok=True)
PNG = OUT_DIR / "Critical_Items_Diagram_Health_filled.png"
DOCX = ROOT / "acuan" / "7.Critical_Items_Diagram_Health.docx"
PDF_OUT = OUT_DIR / "7.Critical_Items_Diagram_Health.pdf"

SCALE = 2.4
BLUE = (28, 78, 155)
DARK_BLUE = (22, 62, 126)
FONT_DIR = Path(r"C:\Windows\Fonts")


def font(name, size):
    candidates = [FONT_DIR / name, FONT_DIR / "arial.ttf"]
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def wrap_lines(draw, text, fnt, max_width):
    words = text.split()
    lines, current = [], ""
    for word in words:
        trial = (current + " " + word).strip()
        if not current or draw.textlength(trial, font=fnt) <= max_width:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def bullet_block(draw, x, y, width, items, size=8.0, line_gap=2.0, bullet="•"):
    fnt = font("arial.ttf", round(size * SCALE))
    line_height = round(size * SCALE + line_gap * SCALE)
    cur_y = round(y * SCALE)
    for item in items:
        lines = wrap_lines(draw, item, fnt, width * SCALE - 13 * SCALE)
        for index, line in enumerate(lines):
            prefix = bullet + " " if index == 0 else "  "
            draw.text((round(x * SCALE), cur_y), prefix + line, font=fnt, fill=BLUE)
            cur_y += line_height
        cur_y += round(1.0 * SCALE)
    return cur_y / SCALE


def text_block(draw, x, y, width, text, size=7.5, line_gap=1.5, fill=BLUE, align="left"):
    fnt = font("arial.ttf", round(size * SCALE))
    lines = []
    for para in text.split("\n"):
        lines.extend(wrap_lines(draw, para, fnt, width * SCALE))
    line_height = round(size * SCALE + line_gap * SCALE)
    cur_y = round(y * SCALE)
    for line in lines:
        if align == "center":
            xx = round((x + width / 2) * SCALE - draw.textlength(line, font=fnt) / 2)
        else:
            xx = round(x * SCALE)
        draw.text((xx, cur_y), line, font=fnt, fill=fill)
        cur_y += line_height
    return cur_y / SCALE


def create_filled_image():
    pdf = pymupdf.open(str(TEMPLATE))
    page = pdf[0]
    pix = page.get_pixmap(matrix=pymupdf.Matrix(SCALE, SCALE), alpha=False)
    image = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    draw = ImageDraw.Draw(image)

    # Metadata diisi pada ruang kosong setelah label Project/Team/Version.
    header_font = font("arialbd.ttf", round(5.3 * SCALE))
    draw.text((52 * SCALE, 5 * SCALE), "Health", font=header_font, fill=DARK_BLUE)
    draw.text((52 * SCALE, 13 * SCALE), "Ipan Ramadan", font=header_font, fill=DARK_BLUE)
    draw.text((52 * SCALE, 21 * SCALE), "v1.0, 15 Des 2026", font=header_font, fill=DARK_BLUE)

    # 1. Findings from needfinding, segitiga kiri atas.
    needfinding = [
        "P1 Penilaian manual membuat keputusan terlambat",
        "P2 Risiko salah hitung; status UMKM sulit dikenali",
        "P3 Tanpa prediksi dan rekomendasi, pendamping tidak tahu langkah lanjut",
        "P4 Pemilik punya waktu sedikit; formulir panjang membingungkan",
        "P5 Data profil dan asesmen belum mudah ditelusuri",
    ]
    bullet_block(draw, 100, 100, 155, needfinding, size=4.7, line_gap=0.6)

    # Findings from benchmarking, segitiga kanan atas.
    benchmarking = [
        "Dashboard dan grafik membantu pembacaan data",
        "Otomasi alur bisnis mempercepat pelaporan",
        "Kondisi organisasi dipengaruhi nilai, sumber daya, stabilitas, lingkungan kerja, kepemimpinan, dan kinerja",
        "Perlu validasi masukan dan audit log prediksi",
    ]
    bullet_block(draw, 560, 100, 190, benchmarking, size=4.7, line_gap=0.6)

    # Pengalaman dan fungsi utama pada roda tengah.
    center_items = [
        ("Hasil muncul\nsegera", 370, 188, 82, "center"),
        ("Skor dan status\notomatis", 457, 188, 83, "center"),
        ("Form mudah\ndipahami", 330, 248, 80, "center"),
        ("Dashboard dan\ngrafik", 493, 248, 70, "center"),
        ("Tampilan jelas\ndi ponsel", 330, 317, 80, "center"),
        ("Rekomendasi\nper status", 493, 317, 70, "center"),
        ("Pantau tren\nlewat riwayat", 372, 386, 82, "center"),
        ("Notifikasi\notomatis", 458, 386, 80, "center"),
    ]
    for txt, x, y, w, align in center_items:
        text_block(draw, x, y, w, txt, size=5.5, line_gap=0.5, fill=BLUE, align=align)

    # 2. Important Experiences, area kiri tengah.
    experiences = [
        "Pengisian cepat: slider 1–5 dengan petunjuk tiap faktor",
        "Hasil muncul segera setelah dikirim (target respons di bawah 500 ms)",
        "Bahasa sederhana tanpa istilah teknis bagi pemilik UMKM",
        "Dapat dibuka dari laptop maupun ponsel di sela operasional usaha",
        "Owner menilai sumber daya, stabilitas, dan kinerja; Karyawan menilai lingkungan kerja dan kepemimpinan",
        "Hasil tersimpan dan dapat ditelusuri kembali lewat riwayat prediksi",
    ]
    bullet_block(draw, 45, 320, 245, experiences, size=4.7, line_gap=0.6)

    # 3. Important Functions, area kanan tengah.
    functions = [
        "Hitung total skor (6–30) dan tentukan status kesehatan otomatis: Sangat Sehat, Sehat, Cukup Sehat, atau Kurang Sehat",
        "Dashboard: profil enam faktor, distribusi skor, dan perbandingan antar-UMKM",
        "Rekomendasi intervensi sesuai kelas status kesehatan",
        "Setiap prediksi tersimpan ke log dan memicu notifikasi Telegram",
        "Login dan formulir asesmen berdasarkan peran Owner/Karyawan",
    ]
    bullet_block(draw, 560, 320, 225, functions, size=4.7, line_gap=0.6)

    # 4. Important Experiences & Functions in the Future, panel kiri bawah.
    future = (
        "Pendamping dapat memantau banyak UMKM melalui ringkasan harian otomatis; pemilik menerima notifikasi jika skor berubah; "
        "dan tren kesehatan usaha dapat ditelusuri dari riwayat penilaian. Pengembangan berikutnya diarahkan pada prediksi "
        "berdasarkan riwayat, evaluasi SUS dengan responden nyata, serta alamat webhook yang lebih stabil."
    )
    text_block(draw, 180, 510, 190, future, size=4.5, line_gap=0.65, fill=BLUE)

    # 5. HMW questions, panel kanan bawah.
    hmw = (
        "Bagaimana pemilik dan pegawai UMKM dapat menilai kesehatan usahanya dengan cepat dan mudah dipahami?\n"
        "Bagaimana skor dan status dapat dihitung otomatis tanpa Excel dan dapat ditelusuri?\n"
        "Bagaimana pendamping dapat membandingkan banyak UMKM dan langsung mendapat rekomendasi tindak lanjut?\n"
        "Bagaimana kondisi organisasi, bukan hanya keuangan, dinilai dari sudut pandang Owner dan Pegawai?"
    )
    text_block(draw, 490, 510, 250, hmw, size=4.5, line_gap=0.7, fill=BLUE)

    image.save(PNG, optimize=True)
    print(f"PNG saved: {PNG} ({image.width}x{image.height})")


def create_docx():
    doc = Document()
    sec = doc.sections[0]
    sec.orientation = WD_ORIENT.LANDSCAPE
    sec.page_width = Cm(29.7)
    sec.page_height = Cm(21.0)
    sec.top_margin = Cm(0)
    sec.bottom_margin = Cm(0)
    sec.left_margin = Cm(0)
    sec.right_margin = Cm(0)
    sec.header_distance = Cm(0)
    sec.footer_distance = Cm(0)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = 0
    pf.space_after = 0
    pf.line_spacing = 1.0
    run = p.add_run()
    run.add_picture(str(PNG), width=Cm(29.7), height=Cm(21.0))
    doc.core_properties.title = "Critical Items Diagram – Health"
    doc.core_properties.subject = "Critical Items Diagram berdasarkan BAB I bagian G"
    doc.core_properties.author = "Ipan Ramadan"
    doc.save(DOCX)
    print(f"DOCX saved: {DOCX}")


if __name__ == "__main__":
    create_filled_image()
    create_docx()
