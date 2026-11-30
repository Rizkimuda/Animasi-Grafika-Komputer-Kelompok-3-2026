import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

def set_cell_background(cell, hex_color):
    tcPr = cell._element.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_color)
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._element.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def add_heading_styled(doc, text, level):
    h = doc.add_heading(text, level=level)
    h.paragraph_format.keep_with_next = True
    h.paragraph_format.space_before = Pt(14)
    h.paragraph_format.space_after = Pt(6)
    for run in h.runs:
        if level == 1:
            run.font.color.rgb = RGBColor(16, 44, 87) # Deep Blue
            run.font.size = Pt(18)
            run.bold = True
        elif level == 2:
            run.font.color.rgb = RGBColor(53, 95, 142) # Slate Blue
            run.font.size = Pt(14)
            run.bold = True
        elif level == 3:
            run.font.color.rgb = RGBColor(33, 33, 33)
            run.font.size = Pt(12)
            run.bold = True
    return h

def add_callout(doc, text, title="CATATAN PENTING"):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    
    cell = table.cell(0, 0)
    cell.width = Inches(6.5)
    set_cell_background(cell, "F0F4F8") # soft blue gray
    set_cell_margins(cell, top=140, bottom=140, left=200, right=200)
    
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    r_title = p.add_run(f"[{title}] ")
    r_title.bold = True
    r_title.font.color.rgb = RGBColor(16, 44, 87)
    r_title.font.size = Pt(10)
    
    r_text = p.add_run(text)
    r_text.font.size = Pt(10)
    r_text.font.italic = True
    r_text.font.color.rgb = RGBColor(50, 50, 50)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)

doc = docx.Document()

# Page Setup
for section in doc.sections:
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)

# Set base style font
style = doc.styles['Normal']
style.font.name = 'Calibri'
style.font.size = Pt(11)
style.font.color.rgb = RGBColor(40, 40, 40)
style.paragraph_format.line_spacing = 1.15
style.paragraph_format.space_after = Pt(6)

# ==============================================================================
# TITLE / COVER SECTION
# ==============================================================================
p_title = doc.add_paragraph()
p_title.paragraph_format.space_before = Pt(20)
p_title.paragraph_format.space_after = Pt(4)
p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
r_title = p_title.add_run("DOKUMENTASI SISTEM & LAPORAN TEKNIS\nAPLIKASI GRAFIKA KOMPUTER 3D")
r_title.font.size = Pt(22)
r_title.bold = True
r_title.font.color.rgb = RGBColor(16, 44, 87)

p_sub = doc.add_paragraph()
p_sub.paragraph_format.space_after = Pt(18)
p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
r_sub = p_sub.add_run("Implementasi Model Pencahayaan (Flat Shading, Lambert, Phong, Blinn-Phong)\n& Sistem Animasi Transformasi 3D Berdasarkan Modul 9")
r_sub.font.size = Pt(13)
r_sub.font.italic = True
r_sub.font.color.rgb = RGBColor(100, 110, 120)

p_meta = doc.add_paragraph()
p_meta.paragraph_format.space_after = Pt(24)
p_meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
r_meta = p_meta.add_run("Mata Kuliah: Grafika Komputer | Kolaborasi: Kumpulan 1 & Kumpulan 3\nTeknologi: C++, OpenGL Utility Toolkit (freeglut), Visual Studio 2022")
r_meta.font.size = Pt(10)
r_meta.bold = True
r_meta.font.color.rgb = RGBColor(53, 95, 142)

doc.add_paragraph().paragraph_format.space_after = Pt(12)

# ==============================================================================
# BAB 1: PENDAHULUAN & SEJARAH EVOLUSI PENCAHAYAAN (MODUL 9)
# ==============================================================================
add_heading_styled(doc, "BAB 1: Latar Belakang & Sejarah Evolusi Pencahayaan (Modul 9)", level=1)

doc.add_paragraph(
    "Pencahayaan (illumination) dan pembayangan (shading) merupakan inti utama dalam grafika komputer 3D "
    "untuk merekayasa objek datar poligon agar memiliki kedalaman, bentuk spasial, dan karakteristik material seperti di dunia nyata. "
    "Berdasarkan Modul 9 ('Model Pencahayaan: Lambert, Phong, PBR'), sejarah perkembangan teknik rendering telah melalui lima era penting:"
)

era_data = [
    ("1. Era 1960-an: Flat Shading & Grafika Poligonal Awal",
     "Dipopulerkan seiring riset sistem Sketchpad oleh Ivan Sutherland (1963) di MIT. Objek 3D direpresentasikan dengan jaring poligon sederhana (low-poly). "
     "Setiap bidang datar (face) hanya diberi satu warna konstan tanpa perhitungan interaksi cahaya antar-titik bucu, sehingga menghasilkan visualisasi yang kaku, patah-patah, dan bersudut tajam."),
    
    ("2. Era 1970-an Awal: Model Lambertian (Diffuse Reflection)",
     "Diadaptasi dari hukum fotometri klasik Johann Heinrich Lambert melalui bukunya Photometria (1760). Model ini mensimulasikan permukaan kasar/matte (seperti kertas atau kapur) "
     "yang memantulkan cahaya merata ke segala arah (diffuse). Kecerahan dihitung secara matematis menggunakan perkalian titik antara vektor normal dan arah cahaya (N . L)."),
    
    ("3. Era 1970-an Akhir - 1980-an: Model Phong & Blinn-Phong (Specular Shading)",
     "Bui Tuong Phong (1973/1975, Univ. of Utah) merevolusi grafika 3D dengan memperkenalkan interpolasi normal (Phong Shading) dan refleksi empiris yang menggabungkan Ambient, Diffuse, dan Specular. "
     "Jim Blinn (1977, NASA/JPL) menyempurnakan efisiensi komputasi model Phong dengan memanfaatkan Halfway Vector (H), yang dikenal luas sebagai Blinn-Phong Model. Pada era yang sama, Henri Gouraud (1971) memperkenalkan Gouraud Shading untuk interpolasi warna pada tingkat vertex."),
    
    ("4. Era 1980-an: Ray Tracing & The Rendering Equation",
     "Transisi dari pencahayaan lokal (local illumination) ke pencahayaan global (global illumination). Turner Whitted (1979/1980) memperkenalkan Whitted Ray Tracing untuk pantulan cermin dan pembiasan rekursif. "
     "James Kajiya (1986) merumuskan The Rendering Equation, persamaan integral komprehensif yang merangkum seluruh hukum fisik perpindahan energi cahaya."),
    
    ("5. Era 2010-an - Sekarang: Physically Based Rendering (PBR)",
     "Standar modern yang meninggalkan rumus empiris dan berpedoman pada hukum fisika nyata, mencakup teori mikro-permukaan (Microfacet Theory) dan Prinsip Konservasi Energi (Energi Pantulan <= Energi Datang). "
     "Dipelopori oleh Walt Disney Animation Studios (Brent Burley, SIGGRAPH 2012) melalui Principled BRDF, yang kini diadopsi oleh game engine modern seperti Unreal Engine dan Unity serta didukung akselerasi ray tracing GPU RTX.")
]

for title, desc in era_data:
    p = doc.add_paragraph()
    r = p.add_run(f"• {title}: ")
    r.bold = True
    r.font.color.rgb = RGBColor(16, 44, 87)
    p.add_run(desc)

add_callout(doc, 
    "Projek ini berfokus pada 'Kasus Projek 1: Reverse Evolution of 3D Rendering Techniques: Complexity Reduction' "
    "seperti yang tercantum pada Slide 26 Modul 9, yaitu merekonstruksi dan memvisualisasikan transisi komparatif dari "
    "Stage 1 (Flat Shading) -> Stage 2 (Lambertian Diffuse) -> Stage 3 (Phong/Blinn-Phong Specular).", 
    title="RELEVANSI DENGAN KASUS PROJEK 1")

# ==============================================================================
# BAB 2: LANDASAN TEORI & FORMULA MATEMATIS PENCAHAYAAN
# ==============================================================================
add_heading_styled(doc, "BAB 2: Landasan Teori & Formula Matematis Pencahayaan", level=1)

doc.add_paragraph(
    "Aplikasi yang dibangun mengimplementasikan perhitungan matematis pencahayaan secara bertahap "
    "sesuai materi dan latihan yang tercantum dalam Modul 9."
)

add_heading_styled(doc, "2.1 Flat Shading (Stage 1)", level=2)
doc.add_paragraph(
    "Pada model Flat Shading, pencahayaan dihitung satu kali per bidang datar poligon (face). "
    "Vektor normal dihitung seragam untuk seluruh permukaan poligon menggunakan perkalian silang (cross product) dari dua rusuk segitiga:\n"
    "    N = normalize((v1 - v0) x (v2 - v0))\n"
    "Seluruh piksel pada faset tersebut diberi warna yang seragam. Karena tidak ada interpolasi normal pada tepian poligon, "
    "objek tampak bersegi (faceted / low-poly) sesuai representasi awal komputer grafik era 1960-an."
)

add_heading_styled(doc, "2.2 Model Lambertian / Diffuse Reflection (Stage 2)", level=2)
doc.add_paragraph(
    "Model Lambert mengasumsikan permukaan bersifat baur (matte), di mana cahaya yang masuk dipantulkan kembali sama kuat ke segala arah. "
    "Intensitas pantulan baur (Idiffuse) dirumuskan melalui Hukum Cosinus Lambert:"
)

p_eq1 = doc.add_paragraph()
p_eq1.alignment = WD_ALIGN_PARAGRAPH.CENTER
r_eq1 = p_eq1.add_run("Idiffuse = kd * Ilight * max(0, N . L)")
r_eq1.bold = True
r_eq1.font.size = Pt(13)
r_eq1.font.color.rgb = RGBColor(16, 44, 87)

doc.add_paragraph(
    "Penjelasan Parameter Berdasarkan Modul 9:\n"
    "• kd (Koefisien Refleksi Baur): Bernilai antara 0.0 hingga 1.0 (0% - 100%). Nilai 0.0 menyerap seluruh cahaya (hitam pekat), sedangkan 1.0 memantulkan 100% cahaya.\n"
    "• Ilight (Intensitas Sumber Cahaya): Nilai ternormalisasi 0.0 (mati) hingga 1.0 (penuh).\n"
    "• N . L (Dot Product Normal dan Arah Cahaya): Merepresentasikan cos(theta). Bernilai 1 saat tegak lurus (theta = 0°), dan bernilai 0 saat sudut >= 90° (tidak terkena sinar).\n"
    "• Konversi Warna RGB: Hasil Idiffuse dikalikan dengan 255 (R = G = B = round(Idiffuse * 255))."
)

add_callout(doc,
    "Sesuai Slide 13 Modul 9: Diketahui kd = 0.8, Ilight = 1.0, dan (N . L) = 0.707.\n"
    "Idiffuse = 0.8 * 1.0 * 0.707 = 0.5656.\n"
    "Konversi ke skala RGB: R = G = B = 0.5656 * 255 = 144.228 -> 144.\n"
    "Dan pembahasan Latihan 1: Jika N = [0, 1, 0], L = [0, 1, 0], kd = 0.5, Ilight = 1.0, maka N . L = 1.0, menghasilkan Idiffuse = 0.5 * 1.0 * 1.0 = 0.5.",
    title="CONTOH SOAL & LATIHAN 1 MODUL 9")

add_heading_styled(doc, "2.3 Model Refleksi Phong & Blinn-Phong (Stage 3)", level=2)
doc.add_paragraph(
    "Untuk memodelkan permukaan mengilap (seperti plastik licin atau logam halus), komponen kilau spekular (specular highlight) "
    "ditambahkan ke model Lambert. Total intensitas cahaya (Itotal) merupakan superposisi tiga komponen:"
)

p_eq2 = doc.add_paragraph()
p_eq2.alignment = WD_ALIGN_PARAGRAPH.CENTER
r_eq2 = p_eq2.add_run("Itotal = Iambient + Idiffuse + ks * Ilight * (N . H)^n")
r_eq2.bold = True
r_eq2.font.size = Pt(13)
r_eq2.font.color.rgb = RGBColor(16, 44, 87)

doc.add_paragraph(
    "Karakteristik Komponen:\n"
    "1. Ambient (Iambient): Cahaya latar belakang konstan agar area yang tidak tersorot langsung tidak hitam legam (misal bernilai 0.2).\n"
    "2. Diffuse (Idiffuse): Komponen pantulan baur Lambertian.\n"
    "3. Specular Peak: Titik pantulan kilau terarah. Model Blinn-Phong menggunakan Halfway Vector (H):\n"
    "       H = normalize(L + V)\n"
    "   di mana L adalah arah cahaya dan V adalah arah pandang kamera menuju titik permukaan.\n"
    "4. n (Shininess): Eksponen kekilapan. Semakin besar nilai n, semakin kecil dan tajam titik kilau pantulannya."
)

add_callout(doc,
    "Jawaban Latihan 2 Modul 9: Mengapa model Blinn-Phong lebih disukai dibanding Phong klasik dalam komputasi real-time?\n"
    "Jawaban: Pada Phong klasik, engine harus menghitung vektor pantul murni R = 2(N.L)N - L yang membutuhkan operasi perkalian vektor dan dot product berulang di setiap titik. "
    "Sedangkan pada Blinn-Phong, Halfway Vector H = normalize(L + V) hanya memerlukan penjumlahan dan normalisasi sederhana. "
    "Bahkan jika sumber cahaya terarah dan kamera ortografis/jauh, H bernilai konstan untuk seluruh objek sehingga menghemat siklus instruksi GPU secara signifikan.",
    title="PEMBAHASAN LATIHAN 2 MODUL 9: EFISIENSI HALFWAY VECTOR")

add_heading_styled(doc, "2.4 Konsep Physically Based Rendering (PBR) & Konservasi Energi", level=2)
doc.add_paragraph(
    "Slide 22-25 Modul 9 menjelaskan standar PBR yang berlandaskan fungsi BRDF Cook-Torrance:\n"
    "    fr(l, v) = (D(h) * F(v, h) * G(v, l)) / (4 * (n . l) * (n . v))\n"
    "di mana D adalah distribusi orientasi microfacets, F adalah efek Fresnel, dan G adalah geometri bayangan diri (self-shadowing). "
    "Prinsip fundamental PBR adalah Konservasi Energi: Reflected Energy <= Incident Energy."
)

add_callout(doc,
    "Jawaban Latihan 3 Modul 9: Perbedaan mendasar Phong dan PBR ditinjau dari aspek Konservasi Energi:\n"
    "Pada model empiris Phong/Blinn-Phong, intensitas ambient, diffuse, dan specular dijumlahkan secara bebas tanpa pembatas fisik. "
    "Seperti contoh pada Slide 20 Modul 9, hasil penjumlahan menghasilkan Itotal = 0.2 + 0.5 + 0.4 = 1.1 (> 1.0), yang secara fisika mustahil karena objek menghasilkan energi lebih besar daripada cahaya datang. "
    "Sebaliknya, PBR menjamin bahwa proporsi cahaya yang dipantulkan secara spekular dan difus tidak pernah melebihi 100% dari total energi yang diserap.",
    title="PEMBAHASAN LATIHAN 3 MODUL 9: KONSERVASI ENERGI")

# ==============================================================================
# BAB 3: IMPLEMENTASI PROGRAM & INTEGRASI KUMPULAN 1 & 3
# ==============================================================================
add_heading_styled(doc, "BAB 3: Implementasi Program C++ & Integrasi Antar-Kelompok", level=1)

doc.add_paragraph(
    "Aplikasi grafika komputer yang dibangun dalam folder kerja projek mengintegrasikan tugas dua kelompok: "
    "Kumpulan 1 (Matematika Geometri & Pembentukan Sfera Prosedural) dan Kumpulan 3 (Sistem Animasi, Pencahayaan OpenGL, dan Interaktivitas)."
)

add_heading_styled(doc, "3.1 Integrasi Logik Geometri Sfera (Kumpulan 1)", level=2)
doc.add_paragraph(
    "Mengacu pada Slide 27 Modul 9 mengenai 'Formula Geometri Prosedural' serta implementasi web yang diserahkan Kumpulan 1 "
    "(fail index (1).html), program C++ mengimplementasikan pembagian grid bola UV berdasarkan input N dari pengguna:"
)

table_geo = doc.add_table(rows=4, cols=2)
table_geo.alignment = WD_TABLE_ALIGNMENT.CENTER
table_geo.autofit = False

headers = ["Komponen Rumus", "Formula Matematis & Implementasi C++"]
data_geo = [
    ("Latitude Rings (R)", "R = max(2, round(sqrt(N / 2)))\nMenentukan jumlah pembagian cincin vertikal dari kutub utara ke selatan."),
    ("Longitude Segments (S)", "S = max(3, ceil(N / R))\nMenentukan jumlah irisan melingkar horizontal pada setiap garis lintang."),
    ("Total Flat Sebenar", "Actual Faces = S * R\nContoh acuan modul: N = 42 -> S = 14, R = 3 (42 faset: 21 depan, 21 belakang).")
]

for col_idx, h in enumerate(headers):
    cell = table_geo.cell(0, col_idx)
    set_cell_background(cell, "102C57")
    p = cell.paragraphs[0]
    r = p.add_run(h)
    r.bold = True
    r.font.color.rgb = RGBColor(255, 255, 255)

for row_idx, (c1, c2) in enumerate(data_geo, start=1):
    cell1 = table_geo.cell(row_idx, 0)
    cell2 = table_geo.cell(row_idx, 1)
    cell1.width = Inches(2.2)
    cell2.width = Inches(4.3)
    set_cell_background(cell1, "F8FAFC" if row_idx % 2 == 1 else "FFFFFF")
    set_cell_background(cell2, "F8FAFC" if row_idx % 2 == 1 else "FFFFFF")
    cell1.paragraphs[0].add_run(c1).bold = True
    cell2.paragraphs[0].add_run(c2)

doc.add_paragraph().paragraph_format.space_after = Pt(6)

doc.add_paragraph(
    "Algoritma Orientasi Normal Menghadap Keluar:\n"
    "Kumpulan 1 menyertakan verifikasi arah normal di mana jika dot(N, Centroid) < 0, tanda vektor normal dibalik secara otomatis "
    "(N = -N). Hal ini memastikan pencahayaan selalu memantul ke luar bola dan tidak terbalik ke dalam rongga bola."
)

add_heading_styled(doc, "3.2 Sistem Animasi & Transformasi 3D (Kumpulan 3)", level=2)
doc.add_paragraph(
    "Kumpulan 3 bertanggung jawab mengelola loop animasi dan koordinat pencahayaan dinamis:\n"
    "1. Loop Animasi Stabil 60 FPS (glutTimerFunc):\n"
    "   Menggunakan glutTimerFunc(16, timerCallback, 0) untuk menghasilkan tick konstan ~16 milidetik per frame, "
    "   menghindari fluktuasi kecepatan animasi yang umum terjadi pada glutIdleFunc.\n"
    "2. Animasi Rotasi Otomatis Objek:\n"
    "   Objek bola diputar secara berkesinambungan mengelilingi sumbu Y menggunakan glRotatef(g_objRotY, 0, 1, 0) "
    "   dengan kecepatan yang dapat ditingkatkan atau diturunkan interaktif via keyboard (+ / -).\n"
    "3. Animasi Orbit Sumber Cahaya (Dynamic Light Source):\n"
    "   Sumber cahaya GL_LIGHT0 dianimasikan mengelilingi bola dalam lintasan sirkular parametrik:\n"
    "       x = r * cos(theta),  z = r * sin(theta),  y = height\n"
    "   Pencahayaan dipasang pada World Space sebelum transformasi matriks objek, sehingga cahaya berputar bebas "
    "   mengelilingi objek dan menghasilkan dinamika kilau spekular yang jelas terlihat bergerak melintasi faset bola.\n"
    "4. Penanda Visual Cahaya (Light Marker):\n"
    "   Bebola kuning kecil digambar pada posisi sumber cahaya agar pengguna dapat melacak letak lampu secara visual."
)

add_heading_styled(doc, "3.3 Visualisasi Empat Model Shading pada Program", level=2)

table_shade = doc.add_table(rows=5, cols=3)
table_shade.alignment = WD_TABLE_ALIGNMENT.CENTER
table_shade.autofit = False

headers_shade = ["Modus Shading", "Konfigurasi Pipeline OpenGL", "Karakteristik Visual & Relevansi Modul"]
data_shade = [
    ("1. Flat Shading", 
     "glShadeModel(GL_FLAT);\n1 Normal per poligon satah.", 
     "Warna konstan per faset. Objek tampak bersegi kaku (low-poly), merepresentasikan era 1960-an (Stage 1)."),
    
    ("2. Lambert Shading", 
     "glShadeModel(GL_SMOOTH);\nmatSpecular = {0, 0, 0, 1};\nVertex normal dinormalkan.", 
     "Permukaan halus tetapi murni difus tanpa kilauan spekular sama sekali (matte/kapur), sesuai hukum Lambert (Stage 2)."),
    
    ("3. Phong Shading", 
     "glShadeModel(GL_SMOOTH);\nmatSpecular = {0.85, 0.85, 0.85};\nShininess = 25.0.", 
     "Permukaan tampak mengilap dengan sorotan kilau spekular bergradasi lembut, merepresentasikan model Phong klasik (Stage 3)."),
    
    ("4. Blinn-Phong", 
     "glShadeModel(GL_SMOOTH);\nGL_LIGHT_MODEL_LOCAL_VIEWER = TRUE;\nmatSpecular = {1.0, 1.0, 1.0};\nShininess = 90.0.", 
     "Menggunakan kalkulasi Halfway Vector H. Kilauan spekular tampak jauh lebih tajam, fokus, dan intensitas refleksi tinggi.")
]

for col_idx, h in enumerate(headers_shade):
    cell = table_shade.cell(0, col_idx)
    set_cell_background(cell, "102C57")
    p = cell.paragraphs[0]
    r = p.add_run(h)
    r.bold = True
    r.font.color.rgb = RGBColor(255, 255, 255)

for row_idx, (c1, c2, c3) in enumerate(data_shade, start=1):
    cell1 = table_shade.cell(row_idx, 0)
    cell2 = table_shade.cell(row_idx, 1)
    cell3 = table_shade.cell(row_idx, 2)
    cell1.width = Inches(1.5)
    cell2.width = Inches(2.3)
    cell3.width = Inches(2.7)
    bg = "F8FAFC" if row_idx % 2 == 1 else "FFFFFF"
    set_cell_background(cell1, bg)
    set_cell_background(cell2, bg)
    set_cell_background(cell3, bg)
    cell1.paragraphs[0].add_run(c1).bold = True
    cell2.paragraphs[0].add_run(c2)
    cell3.paragraphs[0].add_run(c3)

doc.add_paragraph().paragraph_format.space_after = Pt(8)

add_heading_styled(doc, "3.4 Fitur Tambahan & Desain Antarmuka (Neobrutalism)", level=2)
doc.add_paragraph(
    "1. On-Screen Display (HUD 2D):\n"
    "   Teks bitmap ditampilkan langsung di layar OpenGL menggunakan glRasterPos2f dan glutBitmapCharacter. "
    "   Menampilkan status modus pencahayaan aktif, jumlah cincin (R), segmen (S), total faset aktual, status rotasi objek, dan orbit lampu.\n"
    "2. Toggle Wireframe Hitam (Kekunci 'W'):\n"
    "   Sesuai desain neobrutalisme pada fail HTML Kumpulan 1, pengguna dapat mengaktifkan kisi-kisi tepi hitam tegas "
    "   menggunakan glPolygonMode(GL_FRONT_AND_BACK, GL_LINE) dan glPolygonOffset untuk mempertegas batas antar-faset.\n"
    "3. Navigasi Fleksibel (Mouse Drag & Arrow Keys):\n"
    "   Selain rotasi otomatis, pengguna dapat menahan tombol kiri tetikus dan menyeretnya untuk memeriksa objek dari sudut mana pun."
)

# ==============================================================================
# BAB 4: PANDUAN PENGUJIAN & KONTROL SISTEM
# ==============================================================================
add_heading_styled(doc, "BAB 4: Panduan Operasional & Tabel Kontrol Keyboard", level=1)

data_ctrl = [
    ("Kekunci '1'", "Mengaktifkan Flat Shading (Stage 1: Faset bersegi, warna rata)."),
    ("Kekunci '2'", "Mengaktifkan Lambert Shading (Stage 2: Permukaan halus difus, tanpa kilau)."),
    ("Kekunci '3'", "Mengaktifkan Phong Shading (Stage 3: Kilauan spekular lembut)."),
    ("Kekunci '4'", "Mengaktifkan Blinn-Phong Shading (Stage 3: Kilauan spekular tajam dengan Halfway Vector)."),
    ("Kekunci [Space]", "Jeda (Pause) atau Lanjutkan rotasi otomatis objek bola."),
    ("Kekunci 'L'", "Jeda atau Lanjutkan pergerakan orbit sumber cahaya."),
    ("Kekunci 'W'", "Menyalakan / Mematikan garis kisi-kisi Wireframe hitam."),
    ("Kekunci 'P'", "Mengganti nilai Preset N Dosen secara sirkular (42 -> 100 -> 200 -> 400)."),
    ("Kekunci '+' / '-'", "Mempercepat atau memperlambat laju putaran objek bola."),
    ("Panah / Drag Tetikus", "Mengontrol rotasi sudut pandang kamera 3D secara manual.")
]

table_ctrl = doc.add_table(rows=len(data_ctrl) + 1, cols=2)
table_ctrl.alignment = WD_TABLE_ALIGNMENT.CENTER
table_ctrl.autofit = False

headers_ctrl = ["Tombol / Aksi Input", "Fungsi Operasional Program"]

for col_idx, h in enumerate(headers_ctrl):
    cell = table_ctrl.cell(0, col_idx)
    set_cell_background(cell, "102C57")
    p = cell.paragraphs[0]
    r = p.add_run(h)
    r.bold = True
    r.font.color.rgb = RGBColor(255, 255, 255)

for row_idx, (c1, c2) in enumerate(data_ctrl, start=1):
    cell1 = table_ctrl.cell(row_idx, 0)
    cell2 = table_ctrl.cell(row_idx, 1)
    cell1.width = Inches(2.2)
    cell2.width = Inches(4.3)
    bg = "F8FAFC" if row_idx % 2 == 1 else "FFFFFF"
    set_cell_background(cell1, bg)
    set_cell_background(cell2, bg)
    cell1.paragraphs[0].add_run(c1).bold = True
    cell2.paragraphs[0].add_run(c2)

doc.add_paragraph().paragraph_format.space_after = Pt(12)

# ==============================================================================
# BAB 5: KESIMPULAN
# ==============================================================================
add_heading_styled(doc, "BAB 5: Kesimpulan", level=1)

doc.add_paragraph(
    "Aplikasi grafika komputer 3D yang dikembangkan telah berhasil menggabungkan dasar teoritis Modul 9 "
    "dengan implementasi praktis C++ OpenGL (freeglut). Kolaborasi antara Kumpulan 1 dan Kumpulan 3 berhasil "
    "menghadirkan sistem visualisasi yang tidak hanya akurat secara matematis dalam membentuk geometri sfera prosedural (S x R), "
    "tetapi juga dinamis dan interaktif melalui sistem animasi rotasi objek serta pergerakan orbit sumber cahaya.\n\n"
    "Pengguna dapat mengamati secara langsung bagaimana karakteristik penyerapan dan pemantulan cahaya berubah secara drastis "
    "saat berpindah antara Flat Shading (1960-an), Lambertian Diffuse (1760/1970-an), hingga Phong dan Blinn-Phong (1970-1980-an), "
    "menjadikannya media pembelajaran dan demonstrasi yang sangat representatif untuk topik pencahayaan komputer grafik."
)

output_path = r"D:\tugas kelompok grafkom\Penjelasan_Program_Pencahayaan_Grafkom.docx"
doc.save(output_path)
print(f"File successfully created at: {output_path}")
