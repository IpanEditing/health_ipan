# -*- coding: utf-8 -*-
"""Membangun Laporan DIP (Sampul s.d. BAB I + Daftar Pustaka) Health.

Output:
  laporan/Laporan_DIP_Health_SI_SEHAT_Bab_I.docx
  laporan/Laporan_DIP_Health_SI_SEHAT_Bab_I.pdf
  laporan/gambar/gambar-1-1-alur-design-thinking.png
"""
import os
import re
import sys
import json
from pathlib import Path

from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER, WD_BREAK
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
LAP = ROOT / "laporan"
GAMBAR_DIR = LAP / "gambar"
FONTS = Path(r"C:\Windows\Fonts")

TITLE_1 = "PERANCANGAN DAN PENGEMBANGAN PLATFORM"
TITLE_2 = "KESEHATAN ORGANISASI UMKM BERBASIS WEB"
TITLE_3 = "(HEALTH) MENGGUNAKAN PENDEKATAN"
TITLE_4 = "DESIGN THINKING"
JUDUL_LENGKAP = (
    "Perancangan dan Pengembangan Platform Kesehatan Organisasi UMKM "
    "Berbasis Web (Health) Menggunakan Pendekatan Design Thinking"
)
NAMA = "IPAN RAMADAN"
NIM = "2390343055"
TANGGAL = "15 Desember 2026"
LOGO = GAMBAR_DIR / "logo-polimedia.png"
FIGURE_1_1 = GAMBAR_DIR / "gambar-1-1-alur-design-thinking.png"

DAFTAR_PUSTAKA = [
    "Bielawa, A. (2018). The application of design thinking in small and medium enterprises. *Studia i Prace WNEiZ*, *52*, 367–378. https://doi.org/10.18276/sip.2018.52/2-28",
    "Fitriaruli, H., & Suyatno, D. F. (2024). Analisis perbaikan user interface dan user experience pada aplikasi Gobis (Suroboyo Bus) menggunakan metode design thinking. *Journal of Emerging Information System and Business Intelligence (JEISBI)*, *5*(1), 132–143. https://doi.org/10.26740/jeisbi.v5i1.58943",
    "Herdiana, O., Maesaroh, S. S., & Nazya, A. F. (2022). Perencanaan business intelligence untuk strategi pengembangan produk unggulan UMKM. *Jurnal Teknologi Informatika dan Komputer*, *8*(2), 101–109. https://doi.org/10.37012/jtik.v8i2.1142",
    "HS, I., & Himawati, D. (2024). Performance reconfiguration in Indonesian MSMEs: Digital transformation, emerging skills, and organizational health. *Journal of Infrastructure Policy and Development*, *8*(3), 3101. https://doi.org/10.24294/jipd.v8i3.3101",
    "Lewrick, M. (2022). *Design thinking for business growth: How to design and scale business models and business ecosystems*. Wiley.",
    "Matytsyn, I. (2025). Business process automation as a mechanism for enhancing the efficiency of small and medium-sized enterprises. *Economic Analysis*, *4*(35), 687. https://doi.org/10.35774/econa2025.04.687",
    "Nadj, M., Maedche, A., & Schieder, C. (2020). The effect of interactive analytical dashboard features on situation awareness and task performance. *Decision Support Systems*, *135*, 113322. https://doi.org/10.1016/j.dss.2020.113322",
    "Nafiisa, B. L., Putri, Y. N. W., & Ayunin, Q. (2022). Dashboard visualisasi data UMK sebagai alat pengambilan keputusan menggunakan Microsoft Power BI. *Akuntansi dan Manajemen*, *17*(2), 86–105. https://doi.org/10.30630/jam.v17i2.199",
    "Okfalisa, Mahyarni, Anggraini, W., Saktioto, & Pranggono, B. (2022). Assessing digital readiness of small medium enterprises: Intelligent dashboard decision support system. *International Journal of Advanced Computer Science and Applications*, *13*(4). https://doi.org/10.14569/IJACSA.2022.0130412",
    "Warda Henisa, C. P. (2023). Perancangan website prototype pada UMKM ekspor CV. Risman Wijaya Keramik berdasarkan analisis UI/UX dengan metode design thinking. *Jurnal Multidisiplin Indonesia*, *2*(2), 225–240. https://doi.org/10.58344/jmi.v2i2.178",
    "Wardhana, A. C., Romadlon, F., Fitriana, G. F., Munikhah, I. A. T., Prasetya, N. A., Pratama, A. Y., Ramdhani, A. Y., & Suparyo, S. (2022). Evaluating village-owned enterprises and SMEs businesses engagement through web application using System-Usability Scale. *JURIKOM (Jurnal Riset Komputer)*, *9*(6), 1691. https://doi.org/10.30865/jurikom.v9i6.5035",
]

# ---------------------------------------------------------------------------
# Gambar 1.1: diagram alur enam instrumen design thinking
# ---------------------------------------------------------------------------
def make_figure():
    W, H = 2100, 820
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    f_bold = str(FONTS / "timesbd.ttf")
    f_reg = str(FONTS / "times.ttf")
    f_ital = str(FONTS / "timesi.ttf")
    f_bi = str(FONTS / "timesbi.ttf")

    def font(path, size):
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            return ImageFont.load_default()

    title_f = font(f_bold, 30)
    inst_f = font(f_bi, 27)
    desc_f = font(f_reg, 22)
    num_f = font(f_bold, 34)
    small_f = font(f_bold, 19)

    navy = (31, 78, 121)
    orange = (196, 90, 17)
    light = (242, 246, 250)
    dark = (33, 37, 41)
    gray = (100, 110, 120)

    bw, bh = 600, 290
    xs = [70, 750, 1430]
    ys = [70, 460]
    boxes = [
        # (col, row, stage, instrument, desc)
        (0, 0, "Memahami dan Mengamati", "Persona / User Profil",
         "Memetakan profil pemilik dan karyawan, kebutuhan, kendala, serta skenario penggunaan sistem."),
        (1, 0, "Mendefinisikan", "Critical Items Diagram",
         "Menentukan faktor kritis, pengalaman dan fungsi penting, serta merumuskan pertanyaan How Might We."),
        (2, 0, "Menggali Ide", "Brainstorming",
         "Menghasilkan klaster ide asesmen, visualisasi data, prediksi, dan otomatisasi alur kerja."),
        (2, 1, "Membuat Purwarupa", "Prototype to Test",
         "Membangun delapan varian purwarupa (3A–3H), menguji asumsi, dan memilih solusi terperinci."),
        (1, 1, "Menguji dan Memetakan", "Exploration Map",
         "Memetakan kebaruan fitur ke dalam comfort, stretch, dan risk zone serta mencatat umpan balik."),
        (0, 1, "Menetapkan Visi", "Prototype Vision Canvas",
         "Menetapkan target group, needs, products, benefit, dan vision statement Health."),
    ]
    centers = {}
    for i, (c, r, stage, inst, desc) in enumerate(boxes, start=1):
        x, y = xs[c], ys[r]
        centers[i] = (x + bw // 2, y + bh // 2)
        # shadow
        d.rounded_rectangle([x + 5, y + 7, x + bw + 5, y + bh + 7], radius=22, fill=(225, 231, 238))
        d.rounded_rectangle([x, y, x + bw, y + bh], radius=22, fill=light, outline=navy, width=5)
        # top accent
        d.rounded_rectangle([x, y, x + bw, y + 16], radius=8, fill=navy)
        # number circle
        cx, cy = x + 58, y + 70
        d.ellipse([cx - 31, cy - 31, cx + 31, cy + 31], fill=navy)
        n = str(i)
        bb = d.textbbox((0, 0), n, font=num_f)
        d.text((cx - (bb[2] - bb[0]) / 2, cy - (bb[3] - bb[1]) / 2 - bb[1]), n, font=num_f, fill="white")
        # stage label
        d.text((x + 105, y + 30), f"TAHAP {i}", font=small_f, fill=gray)
        # stage title (wrap if needed)
        def wrap(text, fnt, maxw):
            words = text.split()
            lines, cur = [], ""
            for w in words:
                trial = (cur + " " + w).strip()
                if d.textlength(trial, font=fnt) <= maxw:
                    cur = trial
                else:
                    if cur:
                        lines.append(cur)
                    cur = w
            if cur:
                lines.append(cur)
            return lines
        lines = wrap(stage, title_f, bw - 125)
        ty = y + 54
        for ln in lines:
            d.text((x + 105, ty), ln, font=title_f, fill=navy)
            ty += 32
        # instrument name
        if ty > y + 95:
            ty = y + 95
        lines = wrap(inst, inst_f, bw - 135)
        for ln in lines:
            d.text((x + 105, ty), ln, font=inst_f, fill=orange)
            ty += 30
        # separator
        sy = max(ty + 8, y + 128)
        d.line([x + 30, sy, x + bw - 30, sy], fill=(200, 210, 220), width=2)
        # description
        dy = sy + 16
        for ln in wrap(desc, desc_f, bw - 60):
            d.text((x + 30, dy), ln, font=desc_f, fill=dark)
            dy += 28

    def arrow(p1, p2, color=navy, width=7, head=18):
        d.line([p1, p2], fill=color, width=width)
        import math
        ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
        for s in (-1, 1):
            a = ang + math.pi + s * 0.45
            q = (p2[0] + math.cos(a) * head * 1.5, p2[1] + math.sin(a) * head * 1.5)
            d.line([p2, q], fill=color, width=width)

    # --- box1 -> box2 -> box3
    r1_mid = ys[0] + bh // 2
    arrow((xs[0] + bw + 8, r1_mid), (xs[1] - 8, r1_mid))
    arrow((xs[1] + bw + 8, r1_mid), (xs[2] - 8, r1_mid))
    # 3 -> 4 (turun)
    c3x = xs[2] + bw // 2
    arrow((c3x, ys[0] + bh + 8), (c3x, ys[1] - 8))
    # 4 -> 5 -> 6 (ke kiri)
    r2_mid = ys[1] + bh // 2
    arrow((xs[2] - 8, r2_mid), (xs[1] + bw + 8, r2_mid))
    arrow((xs[1] - 8, r2_mid), (xs[0] + bw + 18, r2_mid))

    # label konteks proyek kecil di kanan atas? space kosong di kanan baris 2 kiri
    img.save(FIGURE_1_1)
    print("figure saved:", FIGURE_1_1)


# ---------------------------------------------------------------------------
# Helper DOCX
# ---------------------------------------------------------------------------
TNR = "Times New Roman"


def set_run_font(run, size=12, bold=None, italic=None, name=TNR):
    run.font.name = name
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for att in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rFonts.set(qn(att), name)


def add_runs(paragraph, text, size=12, bold=False, italic=False):
    """Tambahkan teks dengan penanda Markdown sederhana tanpa salah membaca
    italic di dalam bagian bold, misalnya **judul *istilah asing* judul**.
    """
    def append_plain(value, is_bold, is_italic):
        # Pecah italic satu bintang setelah bagian bold telah dikenali.
        pos = 0
        while pos < len(value):
            start = value.find("*", pos)
            if start < 0:
                if value[pos:]:
                    run = paragraph.add_run(value[pos:])
                    set_run_font(run, size=size, bold=is_bold, italic=is_italic)
                break
            end = value.find("*", start + 1)
            if end < 0:
                run = paragraph.add_run(value[pos:])
                set_run_font(run, size=size, bold=is_bold, italic=is_italic)
                break
            if value[start: end + 1] == "**":
                # Pengaman untuk bintang yang tidak berpasangan.
                run = paragraph.add_run(value[pos:start + 1])
                set_run_font(run, size=size, bold=is_bold, italic=is_italic)
                pos = start + 1
                continue
            if value[pos:start]:
                run = paragraph.add_run(value[pos:start])
                set_run_font(run, size=size, bold=is_bold, italic=is_italic)
            run = paragraph.add_run(value[start + 1:end])
            set_run_font(run, size=size, bold=is_bold, italic=True)
            pos = end + 1

    pos = 0
    while pos < len(text):
        start = text.find("**", pos)
        if start < 0:
            append_plain(text[pos:], bold, italic)
            break
        if start > pos:
            append_plain(text[pos:start], bold, italic)
        end = text.find("**", start + 2)
        if end < 0:
            append_plain(text[start:], bold, italic)
            break
        append_plain(text[start + 2:end], True, italic)
        pos = end + 2


def fmt_para(p, align=WD_ALIGN_PARAGRAPH.JUSTIFY, first_line=Cm(1.0),
             line_spacing=2.0, before=0, after=0, left=0, right=0,
             keep_next=False, page_break_before=False, keep_together=False):
    pf = p.paragraph_format
    pf.alignment = align
    pf.first_line_indent = first_line
    pf.left_indent = left
    pf.right_indent = right
    pf.line_spacing = line_spacing
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.keep_with_next = keep_next
    pf.keep_together = keep_together
    if page_break_before:
        pf.page_break_before = True
    return p


def add_p(doc, text="", size=12, bold=False, italic=False,
          align=WD_ALIGN_PARAGRAPH.JUSTIFY, first_line=Cm(1.0),
          line_spacing=2.0, before=0, after=0, left=0, right=0,
          keep_next=False, page_break_before=False, keep_together=False):
    p = doc.add_paragraph()
    fmt_para(p, align=align, first_line=first_line, line_spacing=line_spacing,
             before=before, after=after, left=left, right=right, keep_next=keep_next,
             page_break_before=page_break_before, keep_together=keep_together)
    if text:
        add_runs(p, text, size=size, bold=bold, italic=italic)
    return p


def add_field(paragraph, instr):
    def mk_run():
        r = paragraph.add_run()
        set_run_font(r, size=12)
        return r
    r1 = mk_run()
    fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), "begin"); r1._r.append(fc)
    r2 = mk_run()
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = f" {instr} "
    r2._r.append(it)
    r3 = mk_run()
    fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), "separate"); r3._r.append(fc)
    r4 = mk_run()
    t = OxmlElement("w:t"); t.text = "1"; r4._r.append(t)
    r5 = mk_run()
    fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), "end"); r5._r.append(fc)


def setup_section(sec):
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(3.0)
    sec.bottom_margin = Cm(4.0)
    sec.left_margin = Cm(4.0)
    sec.right_margin = Cm(3.0)
    sec.header_distance = Cm(1.5)
    sec.footer_distance = Cm(1.5)


def set_pgnum(sec, fmt=None, start=None):
    sectPr = sec._sectPr
    for old in sectPr.findall(qn("w:pgNumType")):
        sectPr.remove(old)
    pg = OxmlElement("w:pgNumType")
    if fmt:
        pg.set(qn("w:fmt"), fmt)
    if start is not None:
        pg.set(qn("w:start"), str(start))
    # insert before w:cols if exists, else append
    cols = sectPr.find(qn("w:cols"))
    if cols is not None:
        cols.addprevious(pg)
    else:
        sectPr.append(pg)


def make_footer_number(sec, align, first_page=False):
    if first_page:
        footer = sec.first_page_footer
        footer.is_linked_to_previous = False
        p = footer.paragraphs[0]
        for r in list(p.runs):
            r._r.getparent().remove(r._r)
        p.alignment = align
        p.paragraph_format.first_line_indent = None
        p.paragraph_format.line_spacing = 1.0
        add_field(p, "PAGE")
        for r in p.runs:
            set_run_font(r, size=12)
    else:
        footer = sec.footer
        footer.is_linked_to_previous = False
        p = footer.paragraphs[0]
        for r in list(p.runs):
            r._r.getparent().remove(r._r)
        p.alignment = align
        p.paragraph_format.first_line_indent = None
        p.paragraph_format.line_spacing = 1.0
        add_field(p, "PAGE")
        for r in p.runs:
            set_run_font(r, size=12)


# ---------------------------------------------------------------------------
# Cover & front matter
# ---------------------------------------------------------------------------
def add_cover(doc, with_header=False):
    add_p(doc, "LAPORAN PROYEK", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
          first_line=None, line_spacing=1.5, after=10)
    p = doc.add_paragraph()
    fmt_para(p, align=WD_ALIGN_PARAGRAPH.CENTER, first_line=None, line_spacing=1.5, after=10)
    # build per line untuk judul yang panjang
    title_lines = [
        [("PERANCANGAN DAN PENGEMBANGAN PLATFORM", False)],
        [("KESEHATAN ORGANISASI UMKM BERBASIS WEB", False)],
        [("(", False), ("HEALTH", True), (") MENGGUNAKAN PENDEKATAN", False)],
        [("DESIGN THINKING", True)],
    ]
    for li, line in enumerate(title_lines):
        for txt, ital in line:
            r = p.add_run(txt)
            set_run_font(r, size=12, bold=True, italic=ital)
        if li < len(title_lines) - 1:
            p.add_run().add_break()
    add_p(doc, "Diajukan sebagai salah satu persyaratan untuk memperoleh gelar Sarjana Terapan",
          align=WD_ALIGN_PARAGRAPH.CENTER, first_line=None, line_spacing=1.5, before=10, after=26)
    p_logo = doc.add_paragraph()
    fmt_para(p_logo, align=WD_ALIGN_PARAGRAPH.CENTER, first_line=None, line_spacing=1.0, after=26)
    p_logo.add_run().add_picture(str(LOGO), width=Cm(10.42))
    add_p(doc, "Disusun oleh:", align=WD_ALIGN_PARAGRAPH.CENTER, first_line=None,
          line_spacing=1.5, after=12)
    add_p(doc, NAMA, align=WD_ALIGN_PARAGRAPH.CENTER, first_line=None, line_spacing=1.5, after=10)
    add_p(doc, f"NIM: {NIM}", align=WD_ALIGN_PARAGRAPH.CENTER, first_line=None, line_spacing=1.5, after=12)
    add_p(doc, "PROGRAM STUDI TEKNOLOGI REKAYASA MULTIMEDIA",
          align=WD_ALIGN_PARAGRAPH.CENTER, first_line=None, line_spacing=1.5, before=54, after=4)
    add_p(doc, "JURUSAN DESAIN", align=WD_ALIGN_PARAGRAPH.CENTER, first_line=None,
          line_spacing=1.5, after=4)
    add_p(doc, "POLITEKNIK NEGERI MEDIA KREATIF", align=WD_ALIGN_PARAGRAPH.CENTER,
          first_line=None, line_spacing=1.5, after=4)
    add_p(doc, "2026", align=WD_ALIGN_PARAGRAPH.CENTER, first_line=None, line_spacing=1.5)


def add_prakata(doc):
    add_p(doc, "PRAKATA", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, first_line=None,
          line_spacing=2.0, page_break_before=True, keep_next=True)
    add_p(doc, "Puji dan syukur ke hadirat Tuhan Yang Maha Esa atas segala rahmat dan karunia-Nya, "
               "sehingga penulis dapat menyelesaikan laporan proyek yang berjudul \u201cPerancangan dan "
               "Pengembangan Platform Kesehatan Organisasi UMKM Berbasis Web (Health) Menggunakan "
               "Pendekatan Design Thinking\u201d dengan baik. Laporan proyek ini disusun sebagai salah satu "
               "syarat untuk memperoleh gelar Sarjana Terapan pada Program Studi Teknologi Rekayasa Multimedia, "
               "Jurusan Desain, Politeknik Negeri Media Kreatif. Perancangan dan pengembangan sistem dilaksanakan "
               "secara bertahap mulai dari analisis kebutuhan pengguna, pemetaan proses, perancangan antarmuka, "
               "pengembangan aplikasi, hingga pengujian fungsional purwarupa, dengan seluruh biaya bersumber dari "
               "dana penulis sendiri.")
    add_p(doc, "Penyusunan laporan proyek ini tidak lepas dari bimbingan, arahan, serta dukungan dari "
               "berbagai pihak. Oleh karena itu, pada kesempatan ini penulis menyampaikan terima kasih "
               "yang sebesar-besarnya kepada:")
    items = [
        "Dwi Riyono, S.T., M.Ak., Ph.D., selaku Direktur Politeknik Negeri Media Kreatif.",
        "Yusuf Nurrachman, S.T., M.MSI., selaku Ketua Jurusan Desain Politeknik Negeri Media Kreatif.",
        "Deni Kuswoyo, S.Kom., M.Kom., selaku Koordinator Program Studi Teknologi Rekayasa Multimedia.",
        "[Nama Dosen Pembimbing I beserta Gelar], selaku Dosen Pembimbing I yang telah memberikan bimbingan, arahan, dan masukan dalam penyusunan laporan ini.",
        "[Nama Dosen Pembimbing II beserta Gelar], selaku Dosen Pembimbing II atas masukan dan saran yang diberikan.",
        "Bapak dan Ibu Dosen serta staf Program Studi Teknologi Rekayasa Multimedia yang telah memberikan bekal ilmu selama perkuliahan.",
        "Keluarga dan Orang Tua, atas doa, kasih sayang, serta dukungan moril dan materil yang senantiasa diberikan.",
        "Rekan mahasiswa dan teman-teman seperjuangan, atas kerja sama, semangat, dan diskusi yang membangun selama penyusunan laporan ini.",
        "Semua pihak yang tidak dapat penulis sebutkan satu per satu yang telah membantu kelancaran penulisan laporan ini.",
    ]
    for i, it in enumerate(items, 1):
        p = doc.add_paragraph()
        fmt_para(p, align=WD_ALIGN_PARAGRAPH.JUSTIFY, first_line=Cm(-0.63), left=Cm(1.27),
                 line_spacing=2.0)
        add_runs(p, f"{i}.\t{it}")
        # tab stop at 1.27 cm
        p.paragraph_format.tab_stops.add_tab_stop(Cm(1.27))
    add_p(doc, "Penulis menyadari bahwa laporan proyek ini masih memiliki keterbatasan. Kritik dan saran "
               "yang membangun sangat diharapkan untuk perbaikan dan penyempurnaan karya ini ke depan. "
               "Semoga laporan perancangan ini dapat memberikan manfaat bagi pihak yang membutuhkan.")
    add_p(doc, "Jakarta, 15 Desember 2026", align=WD_ALIGN_PARAGRAPH.RIGHT, first_line=None,
          line_spacing=2.0, before=12)
    add_p(doc, "Ipan Ramadan", align=WD_ALIGN_PARAGRAPH.RIGHT, first_line=None,
          line_spacing=2.0)
    add_p(doc, "NIM. 2390343055", align=WD_ALIGN_PARAGRAPH.RIGHT, first_line=None, line_spacing=2.0)


def add_ringkasan(doc):
    add_p(doc, "RINGKASAN", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, first_line=None,
          line_spacing=1.5, page_break_before=True, keep_next=True)
    teks = (
        "Keberlanjutan Usaha Mikro, Kecil, dan Menengah (UMKM) tidak hanya ditentukan oleh kualitas produk, "
        "tetapi juga oleh kesehatan organisasi internal yang meliputi nilai organisasi, sumber daya, stabilitas "
        "operasional, kualitas lingkungan kerja, keterlibatan pemimpin, dan kinerja usaha. Proses evaluasi internal "
        "pada skala UMKM umumnya masih bersifat intuitif, bergantung pada pengolahan data manual, serta menghasilkan "
        "angka mentah yang sulit diterjemahkan menjadi tindakan perbaikan. Perancangan ini bertujuan mengembangkan "
        "Health, yaitu platform kesehatan organisasi UMKM berbasis web yang mengintegrasikan asesmen sesuai peran, "
        "dashboard visual, prediksi, dan pelaporan otomatis. Pengguna utama terdiri atas pemilik usaha dan karyawan "
        "yang mengisi instrumen asesmen sesuai peran masing-masing, sedangkan sistem mengolah data melalui front-end "
        "React dan Vite, API PHP, basis data MySQL, serta alur kerja otomatis n8n berbasis webhook dan jadwal untuk "
        "prediksi, monitoring, laporan SQL harian, dan notifikasi Telegram. Pendekatan perancangan yang digunakan "
        "adalah design thinking melalui enam instrumen, yaitu Persona, Critical Items Diagram, Brainstorming, "
        "Prototype to Test, Exploration Map, dan Prototype Vision Canvas. Hasil perancangan diharapkan menyediakan "
        "alat diagnosis yang mudah dipahami, terukur, dan terintegrasi sehingga membantu pelaku UMKM mengambil "
        "keputusan perbaikan secara berbasis data."
    )
    add_p(doc, teks, align=WD_ALIGN_PARAGRAPH.JUSTIFY, first_line=None, line_spacing=1.0, after=10)
    add_p(doc, "Kata Kunci: *design thinking*, kesehatan organisasi, UMKM, *dashboard*, platform berbasis *web*",
          align=WD_ALIGN_PARAGRAPH.JUSTIFY, first_line=None, line_spacing=1.0)


DAFTAR_ISI_ENTRI = [
    # (key, label, level)
    ("sampul_dalam", "SAMPUL DALAM", 0),
    ("prakata", "PRAKATA", 0),
    ("ringkasan", "RINGKASAN", 0),
    ("daftar_isi", "DAFTAR ISI", 0),
    ("daftar_tabel", "DAFTAR TABEL", 0),
    ("daftar_gambar", "DAFTAR GAMBAR", 0),
    ("bab1", "BAB I PENDAHULUAN", 0),
    ("A", "A. Latar Belakang", 1),
    ("B", "B. Identifikasi Masalah", 1),
    ("C", "C. Batasan Masalah", 1),
    ("D", "D. Rumusan Masalah", 1),
    ("E", "E. Tujuan Perancangan", 1),
    ("F", "F. Manfaat Perancangan", 1),
    ("G", "G. Pendekatan Design Thinking", 1),
    ("G1", "1. Persona dan Profil Pengguna", 2),
    ("G2", "2. Critical Items Diagram", 2),
    ("G3", "3. Brainstorming", 2),
    ("G4", "4. Prototype to Test", 2),
    ("G5", "5. Exploration Map", 2),
    ("G6", "6. Prototype Vision Canvas", 2),
    ("daftar_pustaka", "DAFTAR PUSTAKA", 0),
]

TABEL_CAPTION = "Tabel 1.1 Pemetaan Fokus dan Luaran Instrumen Design Thinking"
GAMBAR_CAPTION = "Gambar 1.1 Alur Penerapan Enam Instrumen Design Thinking pada Perancangan Health"


def add_toc_line(doc, text, page, level):
    p = doc.add_paragraph()
    indent = {0: Cm(0), 1: Cm(1.0), 2: Cm(2.0)}[level]
    fmt_para(p, align=WD_ALIGN_PARAGRAPH.LEFT, first_line=None, line_spacing=1.0,
             left=indent, after=1.5)
    p.paragraph_format.tab_stops.add_tab_stop(Cm(14.0), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
    add_runs(p, f"{text}\t{page}", bold=(level == 0))
    return p


def add_daftar_isi(doc, pages):
    add_p(doc, "DAFTAR ISI", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, first_line=None,
          line_spacing=1.5, page_break_before=True, after=6, keep_next=True)
    for key, label, level in DAFTAR_ISI_ENTRI:
        add_toc_line(doc, label, pages.get(key, "0"), level)


def add_daftar_tabel(doc, pages):
    add_p(doc, "DAFTAR TABEL", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, first_line=None,
          line_spacing=1.5, page_break_before=True, after=6, keep_next=True)
    add_toc_line(doc, TABEL_CAPTION, pages.get("tabel_1_1", "0"), 0)


def add_daftar_gambar(doc, pages):
    add_p(doc, "DAFTAR GAMBAR", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, first_line=None,
          line_spacing=1.5, page_break_before=True, after=6, keep_next=True)
    add_toc_line(doc, GAMBAR_CAPTION, pages.get("gambar_1_1", "0"), 0)


# ---------------------------------------------------------------------------
# BAB I
# ---------------------------------------------------------------------------
def add_bab1(doc):
    p = doc.add_paragraph()
    fmt_para(p, align=WD_ALIGN_PARAGRAPH.CENTER, first_line=None, line_spacing=2.0,
             after=0, keep_next=True)
    r = p.add_run("BAB I")
    set_run_font(r, bold=True)
    p.add_run().add_break()
    r = p.add_run("PENDAHULUAN")
    set_run_font(r, bold=True)

    def sub(kode, judul):
        add_p(doc, f"{kode}. {judul}", bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
              first_line=None, line_spacing=2.0, keep_next=True)

    def anak(nomor, judul):
        add_p(doc, f"{nomor}. {judul}", bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
              first_line=None, line_spacing=2.0, keep_next=True)

    # A. Latar Belakang
    sub("A", "Latar Belakang")
    add_p(doc, "Usaha Mikro, Kecil, dan Menengah (UMKM) memiliki peran strategis sebagai penggerak utama "
               "perekonomian Indonesia karena menyerap tenaga kerja dalam jumlah besar dan menyumbang pertumbuhan "
               "ekonomi daerah. Meskipun demikian, keberlanjutan UMKM sering terhambat oleh persoalan internal yang "
               "bersifat struktural, seperti tata kelola yang belum tertib, pembagian peran yang belum jelas, "
               "pencatatan usaha yang belum terpisah dari keuangan pribadi, dan ketergantungan operasional yang tinggi "
               "pada pemilik. Persoalan tersebut menunjukkan bahwa kualitas produk dan akses pasar saja tidak cukup untuk "
               "menjamin daya saing apabila kesehatan organisasi internal tidak dikelola dengan baik. Temuan HS dan "
               "Himawati (2024) menunjukkan bahwa transformasi digital, pengembangan keterampilan, dan kesehatan "
               "organisasi menjadi faktor penting dalam rekonfigurasi kinerja UMKM di Indonesia. Oleh karena itu, "
               "evaluasi kesehatan organisasi menjadi kebutuhan mendasar bagi pelaku UMKM agar dapat mengenali kelemahan "
               "usaha secara dini dan menentukan prioritas perbaikan yang tepat.")
    add_p(doc, "Kesehatan organisasi mencakup kondisi nilai-nilai organisasi, kecukupan sumber daya dan infrastruktur, "
               "kestabilan operasional, kualitas lingkungan kerja, keterlibatan pemimpin, serta capaian kinerja usaha. "
               "Evaluasi terhadap faktor-faktor tersebut memerlukan instrumen yang konsisten dan responden yang memahami "
               "kondisi usaha secara langsung, baik dari sudut pandang pemilik sebagai pengelola maupun karyawan sebagai "
               "pelaksana. Namun, evaluasi internal pada skala UMKM umumnya masih dilakukan secara intuitif dan subjektif, "
               "tanpa indikator yang terukur dan tanpa proses pengumpulan pendapat yang terstruktur. Akibatnya, keputusan "
               "perbaikan usaha lebih banyak didasarkan pada pengalaman pribadi daripada data yang dapat diverifikasi. "
               "Kondisi ini menunjukkan perlunya suatu sistem yang mampu menghimpun penilaian dari beberapa peran sekaligus "
               "dan menyajikannya secara konsisten untuk mendukung pengambilan keputusan.")
    add_p(doc, "Selain lemah dalam pengukuran, pelaku UMKM juga menghadapi kesulitan dalam mengolah data evaluasi menjadi "
               "informasi yang bermakna. Pengolahan data survei secara manual menggunakan lembar kerja memerlukan waktu lama, "
               "rawan terjadi kekeliruan perhitungan, dan tidak menyediakan visualisasi interaktif yang memudahkan pembacaan. "
               "Padahal, perencanaan *business intelligence* dan *dashboard* visual terbukti membantu pelaku usaha merumuskan "
               "strategi pengembangan produk serta mengambil keputusan berdasarkan data (Herdiana et al., 2022; Nafiisa et al., "
               "2022). Agar benar-benar bermanfaat, *dashboard* analitik perlu dirancang interaktif dan selaras dengan tugas "
               "penggunanya karena karakteristik fitur *dashboard* memengaruhi kesadaran situasi dan kinerja tugas pengguna "
               "(Nadj et al., 2020). Temuan Okfalisa et al. (2022) juga menunjukkan bahwa *dashboard* cerdas dapat digunakan "
               "untuk menilai kesiapan digital UMKM secara lebih terarah. Dengan demikian, pemanfaatan *dashboard* bukan sekadar "
               "pemindahan angka ke layar, melainkan perancangan penyajian informasi yang mampu mempercepat pemahaman pengguna.")
    add_p(doc, "Perkembangan teknologi informasi membuka peluang bagi UMKM untuk mengatasi keterbatasan tersebut melalui "
               "aplikasi *web* yang terintegrasi. Otomatisasi proses bisnis terbukti meningkatkan efisiensi usaha kecil dan "
               "menengah melalui pengurangan pekerjaan berulang, percepatan aliran informasi, dan penguatan pengendalian "
               "operasional (Matytsyn, 2025). Berdasarkan kebutuhan tersebut, dikembangkan Health, yaitu sistem "
               "informasi analisis kesehatan organisasi UMKM berbasis *web* yang dirancang untuk memetakan enam faktor "
               "kesehatan organisasi, yaitu nilai organisasi, sumber daya, stabilitas operasional, kinerja, lingkungan kerja, "
               "dan kepemimpinan. Sistem ini menyediakan asesmen sesuai peran, yaitu Pemilik yang menilai nilai organisasi, "
               "sumber daya, stabilitas, dan kinerja, serta Karyawan yang menilai nilai organisasi, kualitas lingkungan kerja, "
               "dan keterlibatan pemimpin. Hasil asesmen kemudian diolah menjadi ringkasan, grafik radar dan grafik batang, "
               "perbandingan, rekomendasi, eksplorasi data, serta prediksi yang dapat diakses kembali oleh pengguna.")
    add_p(doc, "Secara teknis, lapisan *front-end* Health dikembangkan menggunakan React 19, Vite, Tailwind CSS, "
               "Chart.js, dan jsPDF, sedangkan seluruh permintaan data produksi dipusatkan melalui berkas layanan "
               "`src/service/api.js` agar alamat API tidak tersebar di berbagai halaman. Lapisan *back-end* menggunakan PHP "
               "dan MySQL untuk menyimpan data autentikasi, profil pengguna, usaha, asesmen, dan hasil evaluasi, sementara "
               "prediksi, monitoring, laporan SQL harian, dan notifikasi Telegram dikelola oleh alur kerja n8n yang berjalan "
               "pada Docker. Alur kerja n8n dipisahkan menjadi *workflow produksi* untuk prediksi produksi melalui *webhook* "
               "`/webhook/predict`, *workflow pengujian* untuk kebutuhan pengujian melalui `/webhook/predict-uas` serta notifikasi "
               "asesmen melalui `/webhook/assessment-saved`, dan *workflow monitoring* untuk monitoring berkala setiap 10 menit "
               "serta laporan SQL harian pada pukul 07.00 WIB. Setiap prediksi divalidasi pada rentang nilai 1–5 untuk enam "
               "faktor, dicatat ke dalam tabel `prediksi_log`, dan diiringi pengiriman notifikasi ke Telegram secara paralel "
               "agar tidak menghambat respons *webhook*. Dengan pemisahan tersebut, pengelolaan data akun dan asesmen tetap "
               "ditangani oleh PHP, sedangkan pekerjaan prediksi, agregasi SQL, dan monitoring terpusat pada n8n sehingga alur "
               "sistem lebih terukur dan mudah diaudit.")
    add_p(doc, "Agar sistem yang dibangun benar-benar sesuai dengan kebutuhan pengguna, perancangan Health menerapkan "
               "pendekatan *design thinking*. Pendekatan ini relevan bagi usaha kecil dan menengah karena membantu pelaku usaha "
               "memahami masalah secara empatik, menggali alternatif solusi secara kolaboratif, dan menguji gagasan secara "
               "iteratif sebelum implementasi (Bielawa, 2018). Penerapan *design thinking* pada perancangan antarmuka *web* UMKM "
               "mampu menghasilkan purwarupa yang lebih selaras dengan kebutuhan pengguna (Warda Henisa, 2023), sedangkan pada "
               "tahap perbaikan antarmuka dan pengalaman pengguna pendekatan ini membantu mengidentifikasi titik nyeri serta "
               "menentukan prioritas perbaikan yang berdampak (Fitriaruli & Suyatno, 2024). Dalam laporan ini, kerangka *Design "
               "Thinking for Business Growth* digunakan melalui enam instrumen, yaitu *Persona*, *Critical Items Diagram*, "
               "*Brainstorming*, *Prototype to Test*, *Exploration Map*, dan *Prototype Vision Canvas* (Lewrick, 2022).")
    add_p(doc, "Pada tahap pengujian fungsional, alur *webhook* prediksi telah diverifikasi melalui pengujian batas nilai "
               "masukan pada ambang 12, 13, 18, 19, 24, dan 25 dengan respons HTTP 200 untuk masukan valid serta HTTP 400 untuk "
               "masukan tidak valid. Pengujian kinerja awal menunjukkan rata-rata waktu respons *webhook* sebesar 125,0 ms pada "
               "10 kali pengujian dan 93,5 ms pada 5 kali pengujian sehingga berada di bawah target 500 ms, sementara notifikasi "
               "Telegram dan pencatatan `prediksi_log` berhasil diterima. Perlu ditegaskan bahwa pengukuran kebergunaan melalui "
               "kuesioner *System Usability Scale* (SUS) dengan responden nyata tidak dilaksanakan pada penelitian ini; angka SUS "
               "yang digunakan pada dokumen pendukung merupakan data simulasi berlabel *dummy* dan tidak ditafsirkan sebagai hasil "
               "evaluasi pengguna sebenarnya. Dengan demikian, laporan ini menekankan perancangan, implementasi, dan verifikasi "
               "fungsional sistem, sedangkan evaluasi kebergunaan empiris dengan pengguna nyata direkomendasikan sebagai agenda "
               "pengembangan selanjutnya.")

    # B. Identifikasi Masalah
    sub("B", "Identifikasi Masalah")
    add_p(doc, "Berdasarkan uraian latar belakang dan pengamatan terhadap proses evaluasi internal UMKM, teridentifikasi "
               "sejumlah permasalahan utama yang menjadi dasar perancangan Health. Permasalahan tersebut disajikan "
               "dalam bentuk pernyataan negatif untuk menegaskan kesenjangan antara kondisi yang terjadi dan kondisi yang "
               "diharapkan. Seluruh permasalahan saling berkaitan dan secara bersama-sama menghambat pemanfaatan data organisasi "
               "sebagai dasar pengambilan keputusan.")
    add_p(doc, "**1. Tata Kelola Internal UMKM Belum Terukur secara Objektif.** Banyak pelaku UMKM belum memiliki instrumen "
               "baku untuk menilai kondisi internal usaha, seperti nilai organisasi, kecukupan sumber daya, stabilitas operasional, "
               "kualitas lingkungan kerja, keterlibatan pemimpin, dan kinerja usaha. Penilaian kondisi usaha lebih sering dilakukan "
               "berdasarkan kesan umum pemilik tanpa indikator yang dapat dibandingkan antarbagian usaha atau antarwaktu. Karena "
               "tidak memiliki ukuran yang konsisten, pelaku UMKM sulit mengetahui aspek mana yang benar-benar lemah dan aspek mana "
               "yang perlu dipertahankan.")
    add_p(doc, "**2. Evaluasi Internal Masih Bersifat Intuitif dan Bergantung pada Pemilik.** Proses evaluasi kondisi usaha "
               "umumnya berhenti pada penilaian pribadi pemilik yang dilakukan secara lisan atau tanpa pencatatan sistematis. "
               "Penilaian tersebut jarang melibatkan karyawan yang mengalami langsung kualitas lingkungan kerja dan pola "
               "kepemimpinan sehari-hari. Akibatnya, hasil evaluasi belum mencerminkan kondisi organisasi secara utuh dan belum "
               "mampu menjelaskan akar persoalan operasional yang dirasakan anggota tim.")
    add_p(doc, "**3. Pengolahan Data dan Penyusunan Laporan Masih Manual serta Memakan Waktu.** Data hasil survei atau pengamatan "
               "internal sering hanya tersimpan dalam lembar kerja terpisah sehingga proses penghitungan rata-rata, penyusunan "
               "grafik, dan pembuatan laporan harus dilakukan secara manual. Pekerjaan berulang tersebut memerlukan waktu 2–3 hari, "
               "rentan terhadap kesalahan hitung, dan menyita perhatian pemilik dari kegiatan utama usaha. Padahal, perencanaan "
               "*business intelligence* yang tertata dapat mempercepat penyediaan informasi strategis bagi pelaku UMKM (Herdiana "
               "et al., 2022; Nafiisa et al., 2022).")
    add_p(doc, "**4. Kemampuan Menerjemahkan Data Menjadi Rencana Aksi Masih Terbatas.** Hasil evaluasi konvensional sering "
               "berhenti pada angka statistik mentah yang tidak disertai penjelasan mengenai makna dan tindakan lanjutannya. "
               "Pelaku UMKM mengalami kesulitan menghubungkan skor yang diperoleh dengan langkah perbaikan yang spesifik, terjadwal, "
               "dan dapat dipantau. Kondisi tersebut menyebabkan data evaluasi tidak tertindaklanjuti secara konsisten dan kegiatan "
               "perbaikan usaha berjalan tanpa prioritas yang jelas.")
    add_p(doc, "**5. Perspektif Karyawan Belum Terakomodasi dalam Proses Evaluasi.** Suara karyawan sebagai pihak yang "
               "menjalankan operasional harian sering tidak terhimpun dalam proses evaluasi internal. Tidak tersedianya wadah "
               "penilaian yang terpisah peran dan mudah diakses menyebabkan masukan karyawan mengenai lingkungan kerja serta "
               "keterlibatan pemimpin tidak terdokumentasi. Padahal, sudut pandang karyawan merupakan sumber informasi penting untuk "
               "menilai kesehatan organisasi secara lebih objektif dan menyeluruh.")
    add_p(doc, "**6. Prediksi, Notifikasi, dan Pelaporan Belum Terintegrasi secara Otomatis.** Pemanfaatan hasil asesmen masih "
               "terbatas pada pembacaan manual sehingga belum tersedia layanan prediksi yang membantu pemilik memperkirakan kondisi "
               "usaha secara cepat. Pemberitahuan hasil asesmen, monitoring berkala, dan rekapitulasi data lintas kategori juga belum "
               "berjalan otomatis dan masih dikerjakan secara terpisah. Akibatnya, informasi penting berisiko terlambat diterima oleh "
               "pihak yang berkepentingan dan proses audit data menjadi lebih sulit dilakukan.")

    # C. Batasan Masalah
    sub("C", "Batasan Masalah")
    add_p(doc, "Agar pembahasan tetap terarah dan dapat diukur, permasalahan yang diangkat dibatasi pada tiga fokus utama, yaitu "
               "keterbatasan evaluasi internal UMKM yang terukur, pemanfaatan data asesmen untuk *dashboard* dan prediksi, serta "
               "integrasi otomatisasi pelaporan dan notifikasi. Batasan operasional perancangan Health diuraikan sebagai "
               "berikut. Batasan ini menjadi acuan dalam menentukan keputusan desain, lingkup fitur, arsitektur, dan cara pengujian "
               "sistem.")
    add_p(doc, "**1. Fokus Permasalahan.** Perancangan menitikberatkan pada tiga masalah utama, yaitu pengalaman pengguna dalam "
               "mengisi asesmen kesehatan organisasi enam faktor, penyajian hasil evaluasi dalam bentuk *dashboard* dan prediksi, "
               "serta otomatisasi pelaporan, monitoring, dan notifikasi. Masalah di luar ketiga fokus tersebut, seperti analisis "
               "keuangan lanjutan dan strategi pemasaran, tidak menjadi bagian dari pembahasan. Pembatasan ini bertujuan menjaga "
               "agar setiap keputusan perancangan dapat ditelusuri secara langsung ke kebutuhan pengguna yang telah dipetakan.")
    add_p(doc, "**2. Dimensi, Responden, dan Pengguna.** Evaluasi kesehatan organisasi dibatasi pada enam faktor, yaitu nilai "
               "organisasi, sumber daya, stabilitas operasional, kinerja, lingkungan kerja, dan kepemimpinan, dengan skala penilaian "
               "1–5. Instrumen asesmen dibedakan menurut peran pengguna, yaitu Pemilik yang mengisi bagian nilai organisasi, sumber "
               "daya, stabilitas operasional, dan kinerja, serta Karyawan yang mengisi bagian nilai organisasi, kualitas lingkungan "
               "kerja, dan keterlibatan pemimpin. Data acuan yang digunakan untuk keperluan eksplorasi dan perbandingan visual "
               "berasal dari dataset internal sebanyak 428 responden, sedangkan pengumpulan data responden baru dengan kuesioner SUS "
               "tidak dilaksanakan dalam lingkup penelitian ini.")
    add_p(doc, "**3. Fitur dan Alur Sistem.** Lingkup fungsional Health mencakup halaman pendaratan, registrasi dan "
               "login, pengelolaan profil serta data usaha, asesmen berbasis peran, ringkasan hasil, grafik radar dan grafik batang, "
               "perbandingan, rekomendasi, eksplorasi dengan pembaruan otomatis setiap 15 detik, prediksi enam faktor, riwayat "
               "asesmen, pengaturan akun, serta unduh laporan PDF. Pengelolaan kata sandi dilakukan dengan penyimpanan hash di sisi "
               "server dan hash tersebut tidak ditampilkan kepada pengguna maupun dalam dokumentasi. Fitur di luar cakupan tersebut, "
               "seperti aplikasi seluler natif, integrasi akuntansi, inventaris, kasir, dan pembayaran daring, tidak dikembangkan "
               "dalam penelitian ini.")
    add_p(doc, "**4. Arsitektur dan Integrasi Otomatisasi.** Sistem dibangun dengan *front-end* React 19, Vite, Tailwind CSS, "
               "Chart.js, dan jsPDF yang mengakses API melalui satu berkas layanan `src/service/api.js`, sedangkan *back-end* PHP dan "
               "MySQL ditempatkan pada layanan hosting yang telah tersedia. Prediksi, monitoring, laporan SQL harian, dan notifikasi "
               "dikelola oleh tiga alur kerja n8n pada Docker, yaitu *workflow produksi* (`/webhook/predict`), *workflow pengujian* "
               "(`/webhook/predict-uas` dan `/webhook/assessment-saved`), serta *workflow monitoring* (monitoring setiap 10 menit dan "
               "laporan SQL harian pukul 07.00 WIB). Akses publik ke *webhook* produksi menggunakan *Cloudflare Quick Tunnel* yang "
               "alamatnya disimpan pada berkas konfigurasi dan dapat berubah ketika *tunnel* dibangun ulang, sedangkan kanal notifikasi "
               "dibatasi pada Telegram dengan akun bot yang telah ditentukan.")
    add_p(doc, "**5. Batas Evaluasi dan Kebergunaan.** Pengujian yang dilakukan mencakup verifikasi fungsional alur *webhook* pada "
               "batas nilai masukan, pemeriksaan respons HTTP 200 untuk masukan valid dan HTTP 400 untuk masukan tidak valid, "
               "pencatatan `prediksi_log`, pengiriman notifikasi Telegram, serta pengukuran waktu respons dengan target di bawah 500 ms. "
               "Pengukuran kepuasan pengguna menggunakan kuesioner *System Usability Scale* (SUS) dengan responden nyata tidak "
               "dilaksanakan pada penelitian ini. Kuesioner SUS dan data simulasi berlabel *dummy* hanya disiapkan sebagai instrumen "
               "pendukung dan tidak ditafsirkan sebagai bukti hasil uji pengguna sebenarnya.")

    # D. Rumusan Masalah
    sub("D", "Rumusan Masalah")
    add_p(doc, "Berdasarkan latar belakang, identifikasi masalah, dan batasan masalah yang telah diuraikan, rumusan masalah dalam "
               "perancangan dan pengembangan Health disusun sebagai pertanyaan yang mengarahkan seluruh kegiatan "
               "perancangan. Pertanyaan-pertanyaan tersebut mencakup aspek pengalaman pengguna, arsitektur sistem, integrasi "
               "otomatisasi, serta verifikasi fungsional dan kinerja. Setiap rumusan masalah dikaitkan langsung dengan tujuan "
               "perancangan dan manfaat yang diharapkan.")
    add_p(doc, "**1. Bagaimana merancang pengalaman pengguna dan antarmuka Health dengan pendekatan *design thinking* "
               "agar penilaian kesehatan organisasi enam faktor dapat dilakukan secara intuitif oleh pemilik dan karyawan UMKM?** "
               "Perancangan antarmuka perlu mengutamakan kemudahan pemahaman bagi pengguna dengan latar belakang literasi digital "
               "yang beragam. Rumusan ini mencakup pemetaan profil pengguna, identifikasi faktor kritis, penggalian ide, perumusan "
               "purwarupa, pemetaan eksplorasi, dan penetapan visi produk.")
    add_p(doc, "**2. Bagaimana membangun sistem informasi berbasis *web* yang mampu menyimpan data autentikasi, profil, dan "
               "asesmen secara persisten serta menyajikan *dashboard* visual, perbandingan, rekomendasi, eksplorasi, dan prediksi "
               "kesehatan organisasi UMKM?** Sistem perlu memisahkan tanggung jawab antara penyimpanan data pada PHP dan MySQL "
               "dengan pengolahan prediksi pada n8n. Rumusan ini juga mencakup penyajian visual enam faktor melalui grafik radar dan "
               "grafik batang yang mudah dibaca serta dapat diunduh dalam bentuk laporan PDF.")
    add_p(doc, "**3. Bagaimana mengintegrasikan otomatisasi *webhook* dan jadwal pada n8n untuk prediksi, monitoring, laporan SQL "
               "harian, pencatatan `prediksi_log`, dan notifikasi Telegram agar pengelolaan hasil asesmen serta prediksi berjalan "
               "efisien dan dapat diaudit?** Integrasi perlu memanfaatkan alur kerja yang terpisah agar fungsi *webhook* produksi tidak "
               "terganggu oleh penjadwalan monitoring dan pelaporan. Rumusan ini mencakup validasi masukan enam faktor, pengiriman "
               "notifikasi secara paralel, serta penyusunan ringkasan laporan agregat berdasarkan kategori dan sumber asesmen.")
    add_p(doc, "**4. Bagaimana memvalidasi kesesuaian batas masukan dan kecepatan respons alur prediksi sehingga sistem memenuhi "
               "kebutuhan fungsional dan target kinerja yang telah ditetapkan?** Validasi perlu mencakup masukan valid dan tidak "
               "valid pada ambang batas nilai yang telah ditentukan. Rumusan ini juga menegaskan batas evaluasi penelitian, yaitu "
               "pengukuran SUS dengan responden nyata tidak dilaksanakan dan data simulasi SUS tidak diperlakukan sebagai hasil "
               "evaluasi pengguna sebenarnya.")

    # E. Tujuan Perancangan
    sub("E", "Tujuan Perancangan")
    add_p(doc, "Tujuan perancangan dan pengembangan Health dirumuskan untuk menjawab setiap rumusan masalah secara terukur. "
               "Tujuan tersebut mencakup penghasilan rancangan pengalaman pengguna, pembangunan sistem informasi terintegrasi, "
               "penerapan otomatisasi alur kerja, serta verifikasi fungsional dan kinerja. Indikator keberhasilan setiap tujuan "
               "diarahkan pada tersedianya artefak rancangan, tersimpannya data secara persisten, berjalannya alur otomatisasi, dan "
               "terpenuhinya batas validasi serta target waktu respons.")
    add_p(doc, "**1. Menghasilkan rancangan pengalaman pengguna dan antarmuka Health yang mudah dipahami melalui enam "
               "instrumen *design thinking*.** Rancangan tersebut dituangkan dalam *Persona*, *Critical Items Diagram*, *Brainstorming*, "
               "*Prototype to Test*, *Exploration Map*, dan *Prototype Vision Canvas* yang saling terkait. Indikator keberhasilannya "
               "adalah tersedianya artefak rancangan yang dapat ditelusuri dari kebutuhan pengguna hingga keputusan desain purwarupa.")
    add_p(doc, "**2. Membangun sistem informasi berbasis *web* yang menyimpan data autentikasi, profil, usaha, dan asesmen secara "
               "persisten serta menyajikan hasil evaluasi dalam bentuk visual dan prediksi.** Sistem dikembangkan dengan *front-end* "
               "React dan Vite yang terhubung ke API PHP serta basis data MySQL, kemudian dilengkapi alur prediksi pada n8n. Indikator "
               "keberhasilannya adalah data profil dan asesmen tetap tersedia setelah pengguna keluar dan kembali masuk, halaman "
               "*dashboard* menampilkan ringkasan enam faktor, dan halaman prediksi menampilkan status beserta rekomendasi sesuai "
               "masukan.")
    add_p(doc, "**3. Mengimplementasikan otomatisasi prediksi, monitoring, laporan SQL harian, pencatatan log, dan notifikasi "
               "Telegram melalui alur kerja n8n yang terpisah sesuai fungsinya.** Alur kerja *workflow produksi* difungsikan untuk prediksi "
               "produksi, *workflow pengujian* untuk pengujian *webhook*, dan *workflow monitoring* untuk penjadwalan monitoring serta laporan "
               "harian. Indikator keberhasilannya adalah respons *webhook* yang sesuai, tercatatnya setiap prediksi pada "
               "`prediksi_log`, dan diterimanya notifikasi Telegram untuk prediksi, asesmen, maupun monitoring.")
    add_p(doc, "**4. Memvalidasi kesesuaian batas masukan dan kecepatan respons alur prediksi sesuai kebutuhan fungsional dan target "
               "kinerja.** Validasi dilakukan dengan menguji masukan valid dan tidak valid pada ambang nilai yang telah ditentukan serta "
               "mengukur waktu respons *webhook* pada beberapa kali percobaan. Indikator keberhasilannya adalah respons HTTP 200 untuk "
               "masukan valid, respons HTTP 400 untuk masukan tidak valid, dan rata-rata waktu respons di bawah 500 ms. Evaluasi "
               "kebergunaan dengan SUS tetap dinyatakan berada di luar capaian yang diklaim karena belum melibatkan responden nyata.")

    # F. Manfaat Perancangan
    sub("F", "Manfaat Perancangan")
    add_p(doc, "Hasil perancangan dan pengembangan Health diharapkan memberikan manfaat bagi penulis, pelaku UMKM, institusi "
               "pendidikan, serta peneliti dan pengembang aplikasi. Manfaat tersebut bersifat praktis berupa tersedianya alat diagnosis "
               "dan otomatisasi, sekaligus bersifat akademis berupa kontribusi studi kasus penerapan *design thinking* pada sistem "
               "informasi berbasis *web*. Uraian manfaat tersebut disajikan sebagai berikut.")
    add_p(doc, "**1. Bagi Penulis.** Perancangan ini menjadi sarana menerapkan pengetahuan perancangan pengalaman pengguna, rekayasa "
               "*front-end* dan *back-end*, basis data, serta integrasi otomatisasi alur kerja dalam satu proyek terpadu. Penulis juga "
               "memperoleh pengalaman memetakan kebutuhan pengguna secara sistematis melalui enam instrumen *design thinking* dan "
               "menerjemahkannya menjadi keputusan desain yang dapat diuji. Selain itu, proses pengujian fungsional dan dokumentasi "
               "batasan penelitian melatih kejujuran metodologis dalam melaporkan capaian sistem.")
    add_p(doc, "**2. Bagi Pelaku UMKM.** Pemilik usaha memperoleh alat bantu diagnosis mandiri yang membantu menilai kesehatan organisasi "
               "usaha secara lebih terstruktur pada enam faktor utama. Karyawan juga memperoleh ruang untuk memberikan penilaian terhadap "
               "nilai organisasi, kualitas lingkungan kerja, dan keterlibatan pemimpin melalui alur asesmen sesuai peran. Hasil yang "
               "disajikan dalam bentuk ringkasan, grafik, perbandingan, rekomendasi, dan prediksi diharapkan memudahkan pemilik menentukan "
               "prioritas perbaikan usaha serta mendorong pengambilan keputusan berbasis data.")
    add_p(doc, "**3. Bagi Politeknik Negeri Media Kreatif.** Perancangan ini menjadi studi kasus penerapan *design thinking* yang "
               "mengintegrasikan perancangan antarmuka, pengembangan aplikasi *web*, dan otomatisasi alur kerja pada satu proyek. Hasil "
               "dan dokumentasinya dapat dimanfaatkan sebagai bahan pembelajaran maupun rujukan bagi mahasiswa yang mengerjakan proyek "
               "sejenis. Keterkaitan antara kebutuhan pengguna, keputusan desain, implementasi teknis, dan pengujian juga memperkuat "
               "penyelarasan kegiatan akademik dengan kebutuhan dunia usaha.")
    add_p(doc, "**4. Bagi Peneliti dan Pengembang Aplikasi.** Perancangan ini memperlihatkan contoh pemisahan tanggung jawab antara "
               "lapisan penyimpanan data pada PHP dan MySQL, lapisan pengolahan prediksi serta otomatisasi pada n8n, dan lapisan "
               "penyajian pada aplikasi *front-end* modern. Pemisahan alur kerja *webhook* produksi, pengujian, dan penjadwalan harian "
               "dapat menjadi rujukan dalam merancang sistem otomatis yang mudah dipantau. Selain itu, penegasan bahwa data SUS berstatus "
               "*dummy* memberikan contoh pelaporan batas evaluasi secara transparan.")

    # G. Pendekatan Design Thinking
    sub("G", "Pendekatan Design Thinking")
    add_p(doc, "Perancangan Health menggunakan kerangka *Design Thinking for Business Growth* yang menempatkan pengguna sebagai "
               "titik awal sekaligus pusat pengujian gagasan. Kerangka tersebut menekankan pemahaman kebutuhan, pendefinisian masalah secara "
               "tepat, penggalian ide secara luas, pembuatan purwarupa, pengujian bersama pengguna, dan penyesuaian solusi secara iteratif "
               "(Lewrick, 2022). Pendekatan ini sesuai dengan konteks UMKM yang membutuhkan solusi praktis, mudah dipahami, dan dapat diuji "
               "tanpa proses pengembangan yang bertele-tele. Melalui kerangka tersebut, keputusan desain Health tidak berhenti "
               "pada asumsi pengembang, tetapi diarahkan oleh kebutuhan nyata pemilik dan karyawan UMKM.")
    add_p(doc, "Alur penerapan enam instrumen *design thinking* pada perancangan Health ditunjukkan pada Gambar 1.1. Alur "
               "tersebut dimulai dari pemetaan profil pengguna, dilanjutkan dengan pendefinisian faktor kritis, penggalian ide, pembuatan "
               "purwarupa, pengujian dan pemetaan eksplorasi, hingga penetapan visi produk. Setiap tahap saling terhubung dan hasilnya "
               "menjadi masukan bagi tahap berikutnya sehingga keputusan desain dapat ditelusuri kembali ke kebutuhan pengguna.")
    # Figure 1.1
    p_fig = doc.add_paragraph()
    fmt_para(p_fig, align=WD_ALIGN_PARAGRAPH.CENTER, first_line=None, line_spacing=1.0,
             before=6, after=4, keep_next=True)
    p_fig.add_run().add_picture(str(FIGURE_1_1), width=Cm(14.0))
    add_p(doc, GAMBAR_CAPTION, align=WD_ALIGN_PARAGRAPH.CENTER, first_line=None, line_spacing=1.0,
          after=12, keep_together=True)
    add_p(doc, "Fokus dan luaran setiap instrumen *design thinking* yang digunakan dalam perancangan Health dirangkum pada "
               "Tabel 1.1. Pemetaan tersebut memperjelas hubungan antara kebutuhan pengguna, keputusan rancangan, dan artefak yang "
               "dihasilkan. Dengan pemetaan ini, setiap instrumen tidak berdiri sendiri, melainkan saling melengkapi dalam satu alur "
               "perancangan yang utuh.")
    add_p(doc, TABEL_CAPTION, align=WD_ALIGN_PARAGRAPH.CENTER, first_line=None, line_spacing=1.0,
          before=6, after=4, keep_next=True, keep_together=True)
    rows = [
        ("Instrumen", "Fokus Utama", "Luaran"),
        ("Persona / User Profil", "Memahami profil, kebutuhan, kendala, dan skenario penggunaan pemilik serta karyawan UMKM",
         "Profil pengguna, jobs to be done, pains, gains, dan skenario penggunaan"),
        ("Critical Items Diagram", "Menentukan faktor kritis, pengalaman dan fungsi penting, serta pertanyaan How Might We",
         "Daftar prioritas kebutuhan dan pertanyaan How Might We"),
        ("Brainstorming", "Menggali alternatif fitur asesmen, visualisasi, prediksi, dan otomatisasi",
         "Klaster ide dan prioritas fitur Health"),
        ("Prototype to Test", "Menguji asumsi melalui purwarupa fungsional dan skenario pengujian",
         "Delapan varian purwarupa (3A–3H) dan purwarupa terpilih"),
        ("Exploration Map", "Memetakan tingkat kebaruan fitur dan perubahan perilaku pengguna",
         "Peta comfort, stretch, dan risk zone beserta umpan balik pengujian"),
        ("Prototype Vision Canvas", "Menetapkan arah jangka panjang produk secara konvergen",
         "Target group, needs, products, benefit, dan vision statement"),
    ]
    table = doc.add_table(rows=len(rows), cols=3)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    widths = [Cm(3.7), Cm(4.9), Cm(5.4)]
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = table.cell(ri, ci)
            cell.width = widths[ci]
            cell.vertical_alignment = 1  # center
            p = cell.paragraphs[0]
            fmt_para(p, align=WD_ALIGN_PARAGRAPH.CENTER if ri == 0 else WD_ALIGN_PARAGRAPH.LEFT,
                     first_line=None, line_spacing=1.0, before=2, after=2)
            add_runs(p, val, size=9, bold=(ri == 0))
    add_p(doc, "Sumber: Diolah dari Lewrick (2022) dan hasil perancangan Health", size=10,
          align=WD_ALIGN_PARAGRAPH.LEFT, first_line=None, line_spacing=1.0, before=4, after=12)

    # G.1 Persona
    anak(1, "Persona dan Profil Pengguna")
    add_p(doc, "Pemetaan profil pengguna menghasilkan dua persona utama, yaitu pemilik atau pengelola UMKM dan karyawan atau anggota "
               "tim. Pemilik UMKM umumnya mengelola usaha skala mikro hingga kecil dengan jumlah anggota tim terbatas, terbiasa "
               "menggunakan telepon pintar dan aplikasi pesan instan, serta belum memiliki sistem pencatatan organisasi yang baku. "
               "Karyawan merupakan anggota tim yang menjalankan operasional harian dan memiliki pengalaman langsung mengenai kualitas "
               "lingkungan kerja, kejelasan nilai organisasi, serta cara pemimpin mengambil keputusan. Kedua persona tersebut membutuhkan "
               "alur asesmen yang sederhana, peran yang jelas, dan hasil yang dapat dipahami tanpa latar belakang statistik yang mendalam.")
    add_p(doc, "Kebutuhan utama pemilik UMKM (gains) adalah memperoleh gambaran objektif mengenai kondisi organisasi usaha, mengetahui "
               "faktor yang paling lemah, serta memperoleh arahan perbaikan yang dapat ditindaklanjuti. Kendala yang dirasakan (pains) "
               "meliputi waktu yang terbatas untuk mengolah data secara manual, kesulitan menafsirkan angka mentah, dan kekhawatiran "
               "kehilangan data profil atau asesmen ketika kembali menggunakan sistem. Karyawan membutuhkan proses pengisian yang ringkas "
               "dan ruang untuk menyampaikan penilaian secara jujur tanpa harus memahami istilah teknis, sedangkan pemilik membutuhkan "
               "kemampuan memantau hasil dari waktu ke waktu serta membandingkan kondisi usaha. Kebutuhan tersebut dituangkan dalam tugas "
               "utama (jobs to be done), yaitu mengisi asesmen, memahami hasil, memantau perubahan, dan menentukan langkah perbaikan.")
    add_p(doc, "Skenario penggunaan sistem diawali dengan registrasi dan login pengguna, kemudian pengguna melengkapi profil serta data "
               "usaha yang disimpan melalui API PHP ke basis data MySQL. Pengguna memilih peran Pemilik atau Karyawan dan mengisi asesmen "
               "skala 1–5 sesuai bagian peran masing-masing, lalu sistem menyimpan jawaban dan mengirimkan notifikasi asesmen melalui "
               "*webhook* `/webhook/assessment-saved` tanpa menunggu proses notifikasi selesai. Setelah asesmen tersimpan, pengguna dapat "
               "membuka *dashboard* ringkasan, grafik radar dan grafik batang, halaman perbandingan, rekomendasi, eksplorasi yang "
               "diperbarui otomatis setiap 15 detik, serta halaman prediksi enam faktor yang dihubungkan ke *webhook* n8n. Pengguna juga "
               "dapat mengunduh laporan PDF, memeriksa riwayat asesmen, dan mengelola pengaturan akun pada halaman profil.")

    # G.2 Critical Items Diagram
    anak(2, "Critical Items Diagram")
    add_p(doc, "**What is Critical?** Faktor yang paling menentukan keberhasilan solusi adalah kejelasan instrumen asesmen enam faktor "
               "bagi pemilik dan karyawan, keandalan penyimpanan data antara *front-end* dan *back-end*, serta keterhubungan antara hasil "
               "asesmen dengan prediksi, log, dan notifikasi. Sistem harus mampu menjaga data tetap tersedia setelah pengguna keluar dan "
               "kembali masuk, sekaligus menampilkan hasil yang konsisten pada setiap halaman. Selain itu, keamanan kredensial, validasi "
               "masukan prediksi, dan keterlacakan setiap prediksi pada `prediksi_log` menjadi syarat kritis agar solusi dapat dipercaya.")
    add_p(doc, "**Findings from needfinding dan findings from benchmarking.** Kebutuhan pengguna menunjukkan bahwa proses asesmen harus "
               "ringkas, peran pengguna harus jelas, dan hasil evaluasi harus disajikan dalam bentuk visual yang mudah dipahami. Temuan "
               "dari penelusuran praktik *benchmarking* menunjukkan bahwa *dashboard* cerdas, perencanaan *business intelligence*, "
               "otomatisasi proses bisnis, dan notifikasi otomatis banyak dimanfaatkan untuk mempercepat pengambilan keputusan UMKM "
               "(Herdiana et al., 2022; Matytsyn, 2025; Okfalisa et al., 2022). Praktik tersebut juga menegaskan pentingnya pengujian "
               "kebergunaan pada aplikasi *web* yang ditujukan bagi usaha kecil dan menengah (Wardhana et al., 2022), sehingga "
               "Health perlu menyediakan mekanisme evaluasi yang transparan dan tidak melebihkan klaim hasil pengujian.")
    add_p(doc, "**Important Experiences.** Pengalaman penting yang diharapkan pengguna meliputi kemudahan memilih peran dan mengisi "
               "asesmen, kejelasan arti setiap pertanyaan skala 1–5, serta umpan balik yang cepat setelah data tersimpan. Pengguna juga "
               "membutuhkan tampilan *dashboard* yang tertata sehingga perbedaan enam faktor dapat langsung terlihat melalui grafik radar "
               "dan grafik batang. Pengalaman lainnya adalah kemudahan membandingkan kondisi usaha, membaca rekomendasi, mengamati "
               "pembaruan data eksplorasi, memahami hasil prediksi beserta rekomendasinya, dan mengunduh laporan PDF dalam satu alur yang "
               "konsisten.")
    add_p(doc, "**Important Functions.** Fungsi utama yang wajib tersedia mencakup registrasi dan login, pengelolaan profil serta data "
               "usaha, asesmen berbasis peran Pemilik dan Karyawan, penyimpanan jawaban ke basis data MySQL, dan penyajian ringkasan hasil. "
               "Sistem juga harus menyediakan grafik radar dan grafik batang, halaman perbandingan, rekomendasi, eksplorasi data 428 "
               "responden dengan pembaruan otomatis, serta halaman prediksi enam faktor dengan skala 1–5 dan total maksimum 30. Fungsi "
               "otomatisasi mencakup pemanggilan *webhook* n8n, pencatatan `prediksi_log`, pengiriman notifikasi Telegram, monitoring "
               "berkala, dan penyusunan laporan SQL harian pada pukul 07.00 WIB.")
    add_p(doc, "**Experiences and Functions in the Future.** Pengalaman dan fungsi yang akan menjadi penentu pada masa mendatang "
               "mencakup penggunaan alamat *tunnel* yang tetap agar koneksi *webhook* tidak bergantung pada *Quick Tunnel* sementara, "
               "prediksi multiperiode berbasis riwayat asesmen, serta kanal notifikasi tambahan seperti surel atau aplikasi pesan "
               "lainnya. Pengembangan berikutnya juga perlu menyediakan evaluasi kebergunaan empiris melalui SUS dengan responden nyata "
               "dan pengujian perbandingan antarpengguna. Fitur-fitur tersebut tidak diimplementasikan dalam lingkup penelitian ini, tetapi "
               "dicatat sebagai arah pengembangan yang konsisten dengan visi produk.")
    add_p(doc, "Berdasarkan temuan tersebut dirumuskan pertanyaan *How Might We* sebagai berikut. Pertama, *How Might We* membantu "
               "pemilik dan karyawan UMKM menilai enam faktor kesehatan organisasi secara intuitif melalui alur asesmen yang sesuai peran? "
               "Kedua, *How Might We* menyajikan hasil asesmen dan prediksi dalam *dashboard* yang mudah dipahami sekaligus tercatat "
               "secara otomatis? Ketiga, *How Might We* mengintegrasikan prediksi, monitoring, laporan SQL harian, dan notifikasi Telegram "
               "agar berjalan andal tanpa menghambat pengguna? Pertanyaan-pertanyaan tersebut menjadi jembatan dari tahap pemahaman "
               "menuju penggalian ide solusi.")

    # G.3 Brainstorming
    anak(3, "Brainstorming")
    add_p(doc, "Penggalian ide solusi dilakukan dengan mengelompokkan gagasan ke dalam tiga klaster utama yang saling mendukung, yaitu "
               "klaster asesmen dan pengalaman pengguna, klaster visualisasi dan rekomendasi, serta klaster prediksi, otomatisasi, dan "
               "keandalan. Setiap klaster diturunkan dari kebutuhan pengguna dan pertanyaan *How Might We* yang telah dirumuskan. Gagasan "
               "kemudian disaring berdasarkan keterkaitan dengan batasan masalah, kelayakan teknis, dan nilai manfaat bagi pemilik maupun "
               "karyawan UMKM.")
    add_p(doc, "**Klaster asesmen dan pengalaman pengguna.** Gagasan pada klaster ini berfokus pada penyederhanaan alur asesmen melalui "
               "pemisahan bagian pertanyaan berdasarkan peran, yaitu Pemilik menilai nilai organisasi, sumber daya, stabilitas operasional, "
               "dan kinerja, sedangkan Karyawan menilai nilai organisasi, kualitas lingkungan kerja, dan keterlibatan pemimpin. Skala "
               "penilaian 1–5 digunakan secara konsisten agar pengguna dapat menilai kondisi usaha secara bertahap tanpa terbebani istilah "
               "statistik. Data asesmen disimpan melalui API PHP ke basis data MySQL sehingga hasil dapat dibuka kembali setelah pengguna "
               "keluar dan masuk kembali. Selain itu, alur registrasi, login, dan pengelolaan profil dirancang terhubung dengan data usaha "
               "agar konteks penilaian pengguna selalu tersedia.")
    add_p(doc, "**Klaster visualisasi dan rekomendasi.** Gagasan visualisasi diarahkan pada penyajian enam faktor kesehatan organisasi "
               "dalam bentuk grafik radar dan grafik batang menggunakan Chart.js agar perbedaan antarfaktor mudah diamati. Halaman "
               "*dashboard* dilengkapi ringkasan hasil, halaman perbandingan, rekomendasi, dan eksplorasi data 428 responden yang "
               "diperbarui otomatis setiap 15 detik untuk menggambarkan kondisi terkini. Laporan hasil juga dapat diunduh dalam bentuk PDF "
               "menggunakan jsPDF agar pemilik usaha memiliki arsip yang dapat dibaca di luar aplikasi. Pilihan visual dan alur informasi "
               "dirancang dengan memperhatikan temuan bahwa fitur *dashboard* analitik yang interaktif memengaruhi kesadaran situasi dan "
               "kinerja tugas pengguna (Nadj et al., 2020).")
    add_p(doc, "**Klaster prediksi, otomatisasi, dan keandalan.** Gagasan prediksi diwujudkan melalui halaman prediksi enam faktor yang "
               "mengirimkan data ke *webhook* n8n dan menampilkan status, label, rekomendasi, skor per faktor, total maksimum 30, serta "
               "rata-rata maksimum 5. Alur kerja produksi *workflow produksi* ditempatkan pada `/webhook/predict`, sedangkan kebutuhan pengujian "
               "dan notifikasi asesmen ditempatkan pada alur kerja *workflow pengujian* melalui `/webhook/predict-uas` dan "
               "`/webhook/assessment-saved`. Alur kerja *workflow monitoring* menangani monitoring setiap 10 menit dan laporan SQL harian "
               "pukul 07.00 WIB yang memuat ringkasan “Asesmen terbaik” serta data per kategori, per sumber, dan tanpa asesmen. Setiap "
               "prediksi dicatat pada `prediksi_log`, dikirimkan ke Telegram secara paralel, dan akses ke API hosting yang dilindungi "
               "tantangan *cookie* AES ditangani melalui *Code node* agar permintaan otomatis tetap berhasil.")
    add_p(doc, "Hasil penyaringan gagasan menghasilkan delapan alternatif purwarupa yang diberi kode 3A hingga 3H untuk diuji pada tahap "
               "*Prototype to Test*. Prioritas diberikan pada fungsi yang secara langsung menjawab masalah pengguna, yaitu asesmen berbasis "
               "peran, *dashboard* visual, prediksi yang tervalidasi, serta otomatisasi yang dapat dipantau. Gagasan yang belum memiliki "
               "kebutuhan mendesak, seperti integrasi akuntansi dan aplikasi seluler natif, ditempatkan di luar lingkup penelitian agar "
               "pengembangan tetap fokus. Dengan demikian, *brainstorming* tidak berhenti pada daftar ide, tetapi menghasilkan keputusan "
               "prioritas yang dapat diuji.")

    # G.4 Prototype to Test
    anak(4, "Prototype to Test")
    add_p(doc, "**Preparation (What, Why, How).** Purwarupa yang dikembangkan berbentuk aplikasi *web* fungsional penuh (*high-fidelity "
               "prototype*) Health yang dijalankan pada lingkungan produksi dengan *front-end* React 19 dan Vite, API PHP dan MySQL, "
               "serta alur kerja n8n pada Docker. Pengujian diarahkan untuk memverifikasi asumsi bahwa pengguna dapat menyelesaikan asesmen "
               "sesuai peran, memahami hasil visual enam faktor, memperoleh prediksi yang tervalidasi, dan menerima notifikasi otomatis tanpa "
               "mengganggu alur kerja utama. Delapan alternatif purwarupa yang diuji mencakup 3A halaman beranda dan *dashboard* ringkasan, "
               "3B alur asesmen berbasis peran, 3C halaman prediksi enam faktor, 3D halaman eksplorasi dengan pembaruan otomatis, 3E "
               "*webhook* prediksi produksi *workflow produksi*, 3F alur kerja *workflow pengujian* dan *workflow monitoring*, 3G notifikasi Telegram, serta "
               "3H skrip otomatisasi *tunnel* dan pemeriksaan *webhook*.")
    add_p(doc, "**How.** Pengujian dilakukan melalui skenario ujung ke ujung mulai dari registrasi, pengisian profil, pengisian asesmen, "
               "pembukaan *dashboard*, hingga pengiriman prediksi dan pengecekan notifikasi. Validasi *webhook* diuji pada batas nilai "
               "masukan 12, 13, 18, 19, 24, dan 25 untuk memastikan masukan valid memperoleh respons HTTP 200 dan masukan tidak valid "
               "memperoleh respons HTTP 400, sedangkan waktu respons diukur pada beberapa kali percobaan dengan target di bawah 500 ms. "
               "Pemeriksaan juga mencakup pencatatan hasil prediksi pada `prediksi_log` dan penerimaan pesan pada akun Telegram yang telah "
               "ditentukan. Kuesioner SUS telah disiapkan sebagai instrumen pendukung, tetapi pengisian oleh responden nyata tidak "
               "dilaksanakan sehingga angka SUS yang tersedia berstatus *dummy* dan tidak dijadikan dasar simpulan.")
    add_p(doc, "**Selection and Detailing.** Berdasarkan keterkaitan dengan masalah utama dan kelayakan pengujian, dipilih purwarupa "
               "terpadu berupa aplikasi *web* fungsional Health dengan arsitektur *single-page application* pada *front-end* dan API "
               "PHP pada *back-end*. Seluruh permintaan data produksi dipusatkan melalui `src/service/api.js` untuk menjaga konsistensi alamat "
               "API, sedangkan prediksi dan otomatisasi dipisahkan ke n8n agar tanggung jawab setiap lapisan jelas. Rincian purwarupa "
               "mencakup asesmen sesuai peran, penyimpanan data profil dan asesmen yang persisten, *dashboard* radar dan batang, halaman "
               "prediksi dengan total maksimum 30, eksplorasi otomatis, log prediksi, laporan SQL harian, notifikasi Telegram, serta skrip "
               "pemantauan *tunnel* yang memeriksa koneksi *webhook* dari dalam kontainer. Kata sandi pengguna disimpan dalam bentuk hash dan "
               "tidak pernah ditampilkan kembali pada antarmuka maupun dokumentasi.")

    # G.5 Exploration Map
    anak(5, "Exploration Map")
    add_p(doc, "Pemetaan eksplorasi dilakukan dengan menempatkan fitur Health berdasarkan tingkat kebaruan teknologi dan tingkat "
               "perubahan perilaku pengguna. Pemetaan ini membantu menentukan fitur yang siap digunakan, fitur yang memerlukan pendampingan, "
               "dan fitur yang mengandung risiko teknis sehingga perlu pengujian lebih ketat. Hasil pemetaan dibagi menjadi *comfort zone*, "
               "*stretch zone*, dan *risk zone* yang masing-masing memiliki strategi implementasi berbeda.")
    add_p(doc, "**Comfort Zone.** Fitur pada *comfort zone* mencakup halaman pendaratan, registrasi, login, pengelolaan profil, formulir "
               "asesmen dengan skala 1–5, serta halaman riwayat dan pengaturan akun. Fitur-fitur tersebut termasuk pola yang sudah lazim bagi "
               "pengguna aplikasi *web* sehingga risiko kebingungan relatif rendah. Meskipun demikian, tampilan tetap disusun konsisten dan "
               "alur penyimpanan data tetap diverifikasi agar pengalaman pengguna tidak terganggu oleh kesalahan teknis.")
    add_p(doc, "**Stretch Zone.** Fitur pada *stretch zone* meliputi *dashboard* visual dengan grafik radar dan grafik batang, halaman "
               "perbandingan, rekomendasi, eksplorasi yang diperbarui otomatis setiap 15 detik, halaman prediksi enam faktor, serta unduh "
               "laporan PDF. Fitur-fitur tersebut memperkenalkan cara baru dalam membaca dan memanfaatkan data evaluasi organisasi sehingga "
               "memerlukan visualisasi yang jelas, istilah yang sederhana, dan tata letak yang konsisten. Pengguna perlu memahami hubungan "
               "antara skor enam faktor, hasil prediksi, dan rekomendasi yang ditampilkan.")
    add_p(doc, "**Risk Zone.** Fitur pada *risk zone* mencakup alur kerja n8n yang terhubung ke API hosting dengan tantangan *cookie* AES, "
               "*Cloudflare Quick Tunnel* untuk akses *webhook* publik, pengiriman notifikasi Telegram secara paralel, serta cabang laporan SQL "
               "harian pada *workflow monitoring*. Risiko terutama terletak pada perubahan alamat *tunnel*, kegagalan koneksi *webhook*, dan "
               "kesalahan pada pemrosesan data agregat. Mitigasi dilakukan melalui skrip pemeriksaan *tunnel* dari dalam kontainer, pengujian "
               "batas masukan, pencatatan `prediksi_log`, serta pemisahan alur kerja produksi, pengujian, dan penjadwalan agar kegagalan pada "
               "satu bagian tidak merusak bagian lain.")
    add_p(doc, "**Findings and Feedback.** Hasil pengujian awal menunjukkan bahwa validasi *webhook* berjalan konsisten dengan respons HTTP "
               "200 untuk masukan valid dan HTTP 400 untuk masukan tidak valid pada ambang nilai yang diuji. Rata-rata waktu respons *webhook* "
               "tercatat 125,0 ms pada 10 kali pengujian dan 93,5 ms pada 5 kali pengujian sehingga memenuhi target di bawah 500 ms, serta pesan "
               "notifikasi Telegram dan pencatatan `prediksi_log` diterima sesuai harapan. Kuesioner SUS dan dataset simulasi dengan rata-rata "
               "81,5 telah disiapkan, tetapi belum diisi responden nyata sehingga angka tersebut berstatus *dummy* dan tidak digunakan sebagai "
               "simpulan kebergunaan. Umpan balik yang perlu ditindaklanjuti pada pengembangan berikutnya adalah pelaksanaan evaluasi SUS dengan "
               "pengguna sebenarnya, penggunaan alamat *webhook* yang tetap, dan pengujian beban pada jumlah pengguna yang lebih besar.")

    # G.6 Prototype Vision Canvas
    anak(6, "Prototype Vision Canvas")
    add_p(doc, "**Target Group.** Pengguna sasaran Health adalah pemilik dan pengelola UMKM skala mikro hingga kecil yang ingin "
               "mengevaluasi kesehatan organisasi usahanya secara lebih terukur. Sasaran lainnya adalah karyawan atau anggota tim yang "
               "membutuhkan wadah untuk menilai kualitas lingkungan kerja, keterlibatan pemimpin, dan nilai organisasi sesuai pengalaman "
               "sehari-hari. Guru, konsultan, atau pendamping UMKM juga dapat memanfaatkan sistem sebagai alat bantu diskusi ketika mendampingi "
               "pelaku usaha, meskipun perancangan utama tetap berpusat pada pemilik dan karyawan.")
    add_p(doc, "**Needs.** Kebutuhan utama pengguna adalah proses asesmen yang sederhana dan sesuai peran, hasil evaluasi yang tersaji "
               "secara visual, serta informasi yang dapat diterjemahkan menjadi langkah perbaikan. Pengguna membutuhkan sistem yang menjaga "
               "keberlanjutan data profil dan asesmen, menyediakan prediksi yang tervalidasi, dan memberi notifikasi otomatis agar informasi "
               "penting tidak terlewat. Kebutuhan lain adalah transparansi batas kemampuan sistem, termasuk kejelasan bahwa evaluasi "
               "kebergunaan empiris belum dilaksanakan dengan responden nyata.")
    add_p(doc, "**Products.** Produk yang dikembangkan berupa aplikasi *web* Health yang menyatukan asesmen enam faktor, "
               "*dashboard* ringkasan dengan grafik radar dan grafik batang, perbandingan, rekomendasi, eksplorasi otomatis, prediksi n8n, "
               "riwayat asesmen, pengaturan akun, dan unduh laporan PDF. Produk didukung API PHP dan MySQL untuk penyimpanan data autentikasi, "
               "profil, usaha, serta asesmen, dan memanfaatkan n8n untuk prediksi, monitoring, laporan SQL harian, pencatatan `prediksi_log`, "
               "serta notifikasi Telegram. Dengan konfigurasi tersebut, produk tidak hanya menampilkan hasil evaluasi, tetapi juga "
               "menghubungkan pengalaman pengguna dengan proses otomatisasi yang dapat diaudit.")
    add_p(doc, "**Benefit.** Manfaat utama bagi pengguna adalah kemudahan memperoleh gambaran kondisi organisasi usaha secara lebih "
               "objektif dan terstruktur. Pemilik dapat menentukan prioritas perbaikan berdasarkan data, sedangkan karyawan memperoleh "
               "kesempatan untuk menyampaikan penilaian secara terukur melalui peran yang sesuai. Pada tingkat yang lebih luas,Health/SI "
               "SEHAT diharapkan mendorong budaya pengambilan keputusan berbasis data dan memperkuat tata kelola internal UMKM yang sehat, "
               "mandiri, dan berkelanjutan.")
    add_p(doc, "**Vision Statement.** Visi Health dirumuskan sebagai berikut: \u201cMenjadi platform diagnosis kesehatan organisasi "
               "UMKM berbasis *web* yang mudah digunakan, terukur, dan terintegrasi dengan otomatisasi pelaporan sehingga mendorong tata "
               "kelola usaha yang sehat, mandiri, dan berkelanjutan.\u201d Pernyataan visi tersebut menegaskan komitmen pada kemudahan "
               "penggunaan, ketepatan pengukuran, dan keterhubungan alur informasi. Implementasi visi diwujudkan melalui enam instrumen "
               "*design thinking* yang memandu perancangan hingga purwarupa fungsional, sekaligus membuka ruang pengembangan lanjutan seperti "
               "evaluasi kebergunaan empiris, prediksi multiperiode, dan layanan *webhook* yang lebih stabil.")


def add_daftar_pustaka(doc):
    add_p(doc, "DAFTAR PUSTAKA", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, first_line=None,
          line_spacing=1.5, page_break_before=True, after=6, keep_next=True)
    for entry in DAFTAR_PUSTAKA:
        add_p(doc, entry, align=WD_ALIGN_PARAGRAPH.LEFT, first_line=Cm(-1.27), left=Cm(1.27),
              line_spacing=1.0, after=12)


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------
def build(pages, out_docx):
    doc = Document()
    # Normal style
    st = doc.styles["Normal"]
    st.font.name = TNR
    st.font.size = Pt(12)
    rpr = st.element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts"); rpr.insert(0, rf)
    for att in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rf.set(qn(att), TNR)
    lang = rpr.find(qn("w:lang"))
    if lang is None:
        lang = OxmlElement("w:lang"); rpr.append(lang)
    lang.set(qn("w:val"), "id-ID")
    st.paragraph_format.line_spacing = 2.0
    st.paragraph_format.space_before = Pt(0)
    st.paragraph_format.space_after = Pt(0)

    # Section 0: Sampul Luar
    sec0 = doc.sections[0]
    setup_section(sec0)
    add_cover(doc)

    # Section 1: Prakata + Front Matter (roman, langsung tanpa sampul dalam)
    sec1 = doc.add_section(WD_SECTION.NEW_PAGE)
    setup_section(sec1)
    set_pgnum(sec1, "lowerRoman", 1)
    make_footer_number(sec1, WD_ALIGN_PARAGRAPH.CENTER)
    add_prakata(doc)
    add_ringkasan(doc)
    add_daftar_isi(doc, pages)
    add_daftar_tabel(doc, pages)
    add_daftar_gambar(doc, pages)

    # Section 2: BAB I + Daftar Pustaka (arab, chapter first page centered)
    sec2 = doc.add_section(WD_SECTION.NEW_PAGE)
    setup_section(sec2)
    set_pgnum(sec2, "decimal", 1)
    sec2.different_first_page_header_footer = True
    make_footer_number(sec2, WD_ALIGN_PARAGRAPH.CENTER, first_page=True)
    make_footer_number(sec2, WD_ALIGN_PARAGRAPH.RIGHT, first_page=False)
    add_bab1(doc)
    add_daftar_pustaka(doc)

    doc.save(str(out_docx))
    print("saved:", out_docx)


if __name__ == "__main__":
    make_figure()
    pages_json = Path(r"C:\Users\USER\AppData\Local\Temp\opencode\dip_pages.json")
    pages = {}
    if len(sys.argv) > 1 and Path(sys.argv[1]).exists():
        pages = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    out = LAP / "Laporan_DIP_Health_SI_SEHAT_Bab_I.docx"
    build(pages, out)
    pages_json.write_text(json.dumps(pages, ensure_ascii=False, indent=2), encoding="utf-8")
