# -*- coding: utf-8 -*-
"""Mengisi canvas Prototype to Test berdasarkan BAB I bagian G (Health)."""
from pathlib import Path
import pymupdf
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Cm
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT=Path(__file__).resolve().parent.parent
TEMPLATE=ROOT/'acuan'/'9.Prototpye_to_Test_Basic_EN.pdf'
OUT=ROOT/'laporan'/'canvas'; OUT.mkdir(parents=True, exist_ok=True)
PNG=OUT/'Prototype_to_Test_Health_filled.png'
DOCX=ROOT/'acuan'/'9.Prototpye_to_Test_Health.docx'
SCALE=2.4
BLUE=(28,78,155); DARK=(22,62,126)
FONT_DIR=Path(r'C:\Windows\Fonts')
def font(name,size,bold=False):
    names=['arialbd.ttf','arial.ttf'] if bold else ['arial.ttf']
    for n in names:
        p=FONT_DIR/n
        if p.exists(): return ImageFont.truetype(str(p),size)
    return ImageFont.load_default()
def wrap(draw,text,f,w):
    out=[]
    for para in text.split('\n'):
        cur=''
        for word in para.split():
            trial=(cur+' '+word).strip()
            if not cur or draw.textlength(trial,font=f)<=w: cur=trial
            else: out.append(cur); cur=word
        if cur: out.append(cur)
    return out
def block(draw,x,y,w,text,size=7,fill=BLUE,lh=1.15,bold=False):
    f=font('arial.ttf',round(size*SCALE),bold); yy=round(y*SCALE)
    for line in wrap(draw,text,f,w*SCALE):
        draw.text((round(x*SCALE),yy),line,font=f,fill=fill); yy+=round(size*lh*SCALE)
def main():
    pdf=pymupdf.open(str(TEMPLATE)); pix=pdf[0].get_pixmap(matrix=pymupdf.Matrix(SCALE,SCALE),alpha=False)
    im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples); d=ImageDraw.Draw(im)
    
    # Project metadata - fill Project, Team, Version & Date fields (top-left)
    block(d,8,4,52,'Health',5.5,DARK,1.0,True)
    block(d,8,11,52,'Ipan Ramadan',5.5,DARK,1.0,True)
    block(d,8,18,52,'v1.0, 15 Desember 2026',5.5,DARK,1.0,True)
    
    # Preparation: isi hanya pada ruang kosong di bawah label template.
    block(d,22,116,118,'High-fidelity web Health: asesmen peran, dashboard enam faktor, prediksi, riwayat, rekomendasi, laporan SQL, dan Telegram.',4.8,BLUE,1.05)
    block(d,22,278,118,'Memastikan Owner dan Karyawan memahami hasil, memperoleh status yang tepat, dan menerima tindak lanjut.',4.8,BLUE,1.05)
    block(d,22,439,118,'Uji registrasi → profil → asesmen → dashboard → prediksi. Valid: HTTP 200; tidak valid: HTTP 400; target <500 ms.',4.8,BLUE,1.05)
    
    # Alternatives 3A-3H in 4 columns x 2 rows grid
    items=[
      ('3A','Beranda & dashboard\nringkasan','Akses cepat ke status, grafik, dan ringkasan enam faktor.'),
      ('3B','Asesmen berbasis peran','Owner dan Karyawan mengisi pertanyaan sesuai tanggung jawabnya.'),
      ('3C','Prediksi enam faktor','Kirim skor; tampilkan total maksimal 30, status, label, dan rekomendasi.'),
      ('3D','Eksplorasi otomatis','Pantau data dan pembaruan eksplorasi secara berkala setiap 15 detik.'),
      ('3E','Webhook produksi','Workflow produksi menerima data, memvalidasi, menghitung, dan mengembalikan prediksi.'),
      ('3F','Pengujian & monitoring','Workflow pengujian dan workflow monitoring memeriksa alur serta kesehatan layanan.'),
      ('3G','Notifikasi Telegram','Kirim informasi hasil prediksi dan laporan otomatis kepada penerima yang ditentukan.'),
      ('3H','Tunnel & pemeriksaan','Skrip membangun Cloudflare Quick Tunnel dan memeriksa koneksi webhook.'),
    ]
    
    # Grid positions matching template structure
    coords=[
        (170,135),(308,135),(446,135),(584,135),  # row 1: 3A, 3B, 3C, 3D
        (170,273),(308,273),(446,273),(584,273)   # row 2: 3E, 3F, 3G, 3H
    ]
    
    for (code,title,desc),(x,y) in zip(items,coords):
        block(d,x+5,y+5,125,code,7.5,DARK,1,True)
        block(d,x+5,y+23,125,title,4.8,BLUE,1.03,True)
        block(d,x+5,y+52,125,desc,4.45,BLUE,1.03)
    # Selection and Detailing: berada di bawah label, tidak menutup judul template.
    block(d,208,499,590,'Dipilih: purwarupa terpadu Health—asesmen peran, dashboard, prediksi, rekomendasi, riwayat, dan notifikasi.',4.8,BLUE,1.04)
    block(d,208,516,590,'Uji: registrasi hingga Telegram; batas 12/13/18/19/24/25; HTTP 200/400; target <500 ms; cek prediksi_log. SUS adalah data simulasi/dummy.',4.8,BLUE,1.04)
    
    im.save(PNG,optimize=True)
    doc=Document(); sec=doc.sections[0]; sec.orientation=WD_ORIENT.LANDSCAPE; sec.page_width=Cm(29.7); sec.page_height=Cm(21); sec.top_margin=sec.bottom_margin=sec.left_margin=sec.right_margin=Cm(0)
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after=0; p.paragraph_format.line_spacing=1
    p.add_run().add_picture(str(PNG),width=Cm(29.7),height=Cm(21))
    doc.core_properties.title='Prototype to Test – Health'; doc.core_properties.author='Ipan Ramadan'; doc.save(DOCX)
    print(PNG); print(DOCX)
if __name__=='__main__': main()
