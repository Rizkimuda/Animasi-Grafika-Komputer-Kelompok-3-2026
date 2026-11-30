#include <glut.h>
#include <stdlib.h>
#include <stdio.h>
#include <math.h>
#include <iostream>
#include <vector>

using namespace std;

const float PI = 3.14159265358979323846f;

// =========================================================================
// STRUKTUR DATA & VARIABEL GLOBAL
// =========================================================================

struct Titik3D {
    float x, y, z;
};

struct Face {
    int indeks[4];   // indeks vertex (3 untuk segitiga, 4 untuk quad)
    int jumlahTitik; // jumlah titik pada face (3 atau 4)
    Titik3D normal;  // vektor normal permukaan mengarah ke luar
    Titik3D centroid;// titik tengah face
};

// Koordinat Kamera (sesuai Modul 7.1)
float fx = 0.0f, fy = 2.5f, fz = 5.5f; // koordinat posisi yang memandang (from where)
float tx = 0.0f, ty = 0.0f, tz = 0.0f; // koordinat tujuan pandang (to where)

// Ukuran Jendela
int lebarLayar = 900;
int tinggiLayar = 700;

// Parameter Geometri Bola 
int jumlahFlat = 100;  // N yang diminta pengguna
int jumlahRing = 7;    // R (latitude rings)
int jumlahSegmen = 15; // S (longitude segments)
int totalFace = 105;   // jumlah face aktual (S * R)
float jariJari = 1.4f;

vector<Titik3D> daftarVertex;
vector<Face> daftarFace;

// Variabel Animasi Putaran Objek (Kelompok 3)
float rotX = 20.0f;
float rotY = 0.0f;
float kecepatanPutar = 1.0f;
bool putarObjek = true;

// Variabel Animasi Orbit Sumber Cahaya (Kelompok 3)
float sudutCahaya = 0.0f;
float kecepatanCahaya = 0.025f;
float jarakCahaya = 3.6f;
float tinggiCahaya = 1.8f;
bool putarCahaya = true;

// Status Model Pencahayaan & Tampilan
// 1 = Flat Shading, 2 = Lambert, 3 = Phong, 4 = Blinn-Phong
int modeShading = 1;
bool tampilWireframe = true;
float kd = 0.8f;      // koefisien pantulan difusi (Lambert)
float iLight = 1.0f;  // intensitas sumber cahaya

// Variabel Kontrol Drag Mouse
bool sedangDrag = false;
int mouseXTerakhir = 0;
int mouseYTerakhir = 0;

// =========================================================================
// FUNGSI BANTU VEKTOR & GEOMETRI BOLA (KELOMPOK 1)
// =========================================================================

Titik3D buatTitik(float x, float y, float z) {
    Titik3D t;
    t.x = x;
    t.y = y;
    t.z = z;
    return t;
}

Titik3D kurangTitik(Titik3D a, Titik3D b) {
    return buatTitik(a.x - b.x, a.y - b.y, a.z - b.z);
}

float hitungDot(Titik3D a, Titik3D b) {
    return a.x * b.x + a.y * b.y + a.z * b.z;
}

Titik3D hitungCross(Titik3D a, Titik3D b) {
    return buatTitik(
        a.y * b.z - a.z * b.y,
        a.z * b.x - a.x * b.z,
        a.x * b.y - a.y * b.x
    );
}

Titik3D normalisasi(Titik3D v) {
    float panjang = sqrtf(v.x * v.x + v.y * v.y + v.z * v.z);
    if (panjang < 0.000001f) return buatTitik(0.0f, 0.0f, 0.0f);
    return buatTitik(v.x / panjang, v.y / panjang, v.z / panjang);
}

// Menghitung centroid dan normal permukaan yang menghadap ke luar bola
void hitungNormalFace() {
    for (int i = 0; i < (int)daftarFace.size(); i++) {
        Face& f = daftarFace[i];

        // 1. Hitung centroid (rata-rata koordinat titik pada face)
        float sx = 0.0f, sy = 0.0f, sz = 0.0f;
        for (int k = 0; k < f.jumlahTitik; k++) {
            Titik3D v = daftarVertex[f.indeks[k]];
            sx += v.x;
            sy += v.y;
            sz += v.z;
        }
        f.centroid = buatTitik(sx / f.jumlahTitik, sy / f.jumlahTitik, sz / f.jumlahTitik);

        // 2. Hitung normal menggunakan cross product: (v1 - v0) x (v2 - v0)
        Titik3D v0 = daftarVertex[f.indeks[0]];
        Titik3D v1 = daftarVertex[f.indeks[1]];
        Titik3D v2 = daftarVertex[f.indeks[2]];

        Titik3D sisi1 = kurangTitik(v1, v0);
        Titik3D sisi2 = kurangTitik(v2, v0);
        Titik3D norm = normalisasi(hitungCross(sisi1, sisi2));

        // 3. Pastikan normal mengarah ke luar (jika dot(N, C) < 0, balik arah)
        if (hitungDot(norm, f.centroid) < 0.0f) {
            norm.x = -norm.x;
            norm.y = -norm.y;
            norm.z = -norm.z;
        }
        f.normal = norm;
    }
}

// Membentuk geometri bola UV berdasarkan segmen (S) dan cincin (R)
void buatBolaSR(int S, int R) {
    jumlahSegmen = S;
    jumlahRing = R;
    totalFace = S * R;

    daftarVertex.clear();
    daftarFace.clear();

    // 1. Kutub Utara (indeks 0)
    int kutubUtara = 0;
    daftarVertex.push_back(buatTitik(0.0f, jariJari, 0.0f));

    // 2. Cincin tengah (r = 1 sampai R - 1)
    vector<vector<int>> indeksCincin;
    for (int r = 1; r < R; r++) {
        float phi = (r * PI) / (float)R;
        float y = cosf(phi);
        float radiusCincin = sinf(phi);

        vector<int> cincin;
        for (int s = 0; s < S; s++) {
            float theta = (s * 2.0f * PI) / (float)S;
            float x = radiusCincin * sinf(theta);
            float z = radiusCincin * cosf(theta);

            int idx = (int)daftarVertex.size();
            daftarVertex.push_back(buatTitik(x * jariJari, y * jariJari, z * jariJari));
            cincin.push_back(idx);
        }
        indeksCincin.push_back(cincin);
    }

    // 3. Kutub Selatan (indeks terakhir)
    int kutubSelatan = (int)daftarVertex.size();
    daftarVertex.push_back(buatTitik(0.0f, -jariJari, 0.0f));

    // 4. Susun face poligon (total S * R face)
    // Cincin atas: S buah segitiga pada Kutub Utara
    for (int s = 0; s < S; s++) {
        int nextS = (s + 1) % S;
        Face f;
        f.jumlahTitik = 3;
        f.indeks[0] = kutubUtara;
        f.indeks[1] = indeksCincin[0][s];
        f.indeks[2] = indeksCincin[0][nextS];
        f.indeks[3] = 0;
        daftarFace.push_back(f);
    }

    // Cincin tengah: S * (R - 2) buah quad
    for (int r = 0; r < R - 2; r++) {
        for (int s = 0; s < S; s++) {
            int nextS = (s + 1) % S;
            Face f;
            f.jumlahTitik = 4;
            f.indeks[0] = indeksCincin[r][s];
            f.indeks[1] = indeksCincin[r + 1][s];
            f.indeks[2] = indeksCincin[r + 1][nextS];
            f.indeks[3] = indeksCincin[r][nextS];
            daftarFace.push_back(f);
        }
    }

    // Cincin bawah: S buah segitiga pada Kutub Selatan
    vector<int>& cincinTerakhir = indeksCincin[R - 2];
    for (int s = 0; s < S; s++) {
        int nextS = (s + 1) % S;
        Face f;
        f.jumlahTitik = 3;
        f.indeks[0] = cincinTerakhir[s];
        f.indeks[1] = kutubSelatan;
        f.indeks[2] = cincinTerakhir[nextS];
        f.indeks[3] = 0;
        daftarFace.push_back(f);
    }

    hitungNormalFace();
}

// Rumus Dosen: menghitung R dan S dari jumlah flat (N)
void buatBola(int N) {
    int R = (int)roundf(sqrtf(N / 2.0f));
    if (R < 2) R = 2;

    int S = (int)ceilf((float)N / (float)R);
    if (S < 3) S = 3;

    buatBolaSR(S, R);
}

// =========================================================================
// FUNGSI TULISAN (SESUAI MODUL 2.5)
// =========================================================================

void write(float x, float y, float z, void* font, const char* string) {
    const char* c;
    glRasterPos3f(x, y, z);
    for (c = string; *c != '\0'; c++) {
        glutBitmapCharacter(font, *c);
    }
}

// =========================================================================
// FUNGSI KAMERA & PENCAHAYAAN (SESUAI MODUL 7.1)
// =========================================================================

void LV() {
    gluLookAt(fx, fy, fz, // melihat dari mana
              tx, ty, tz, // melihat ke mana
              0, 1, 0);   // up vector

    // Posisi sumber cahaya yang mengorbit di World Space
    float lx = jarakCahaya * cosf(sudutCahaya);
    float ly = tinggiCahaya;
    float lz = jarakCahaya * sinf(sudutCahaya);

    GLfloat light_position[] = { lx, ly, lz, 1.0f };
    GLfloat light_ambient[]  = { 0.2f, 0.2f, 0.2f, 1.0f };
    GLfloat light_diffuse[]  = { iLight * 0.9f, iLight * 0.9f, iLight * 0.9f, 1.0f };
    GLfloat light_specular[] = { 1.0f, 1.0f, 1.0f, 1.0f };

    glLightfv(GL_LIGHT0, GL_POSITION, light_position);
    glLightfv(GL_LIGHT0, GL_AMBIENT, light_ambient);
    glLightfv(GL_LIGHT0, GL_DIFFUSE, light_diffuse);
    glLightfv(GL_LIGHT0, GL_SPECULAR, light_specular);

    glEnable(GL_LIGHTING);   // pencahayaan
    glEnable(GL_LIGHT0);     // lampu 0
    glEnable(GL_DEPTH_TEST); // efek 3d
    glEnable(GL_NORMALIZE);  // normalisasi vektor

    // Pengaturan warna dasar material bola
    GLfloat mat_ambient[] = { 0.15f, 0.25f, 0.40f, 1.0f };
    GLfloat mat_diffuse[] = { 0.32f * kd, 0.58f * kd, 1.0f * kd, 1.0f };
    glMaterialfv(GL_FRONT, GL_AMBIENT, mat_ambient);
    glMaterialfv(GL_FRONT, GL_DIFFUSE, mat_diffuse);

    // Pengaturan 4 Model Pencahayaan
    switch (modeShading) {
        case 1: {
            // Flat Shading: warna rata per face
            glShadeModel(GL_FLAT);
            glLightModeli(GL_LIGHT_MODEL_LOCAL_VIEWER, GL_FALSE);
            GLfloat mat_spec[] = { 0.3f, 0.3f, 0.3f, 1.0f };
            GLfloat mat_shin[] = { 8.0f };
            glMaterialfv(GL_FRONT, GL_SPECULAR, mat_spec);
            glMaterialfv(GL_FRONT, GL_SHININESS, mat_shin);
            break;
        }
        case 2: {
            // Lambert: diffuse murni tanpa pantulan specular
            glShadeModel(GL_SMOOTH);
            glLightModeli(GL_LIGHT_MODEL_LOCAL_VIEWER, GL_FALSE);
            GLfloat mat_spec[] = { 0.0f, 0.0f, 0.0f, 1.0f };
            GLfloat mat_shin[] = { 0.0f };
            glMaterialfv(GL_FRONT, GL_SPECULAR, mat_spec);
            glMaterialfv(GL_FRONT, GL_SHININESS, mat_shin);
            break;
        }
        case 3: {
            // Phong: kilauan specular lembut
            glShadeModel(GL_SMOOTH);
            glLightModeli(GL_LIGHT_MODEL_LOCAL_VIEWER, GL_FALSE);
            GLfloat mat_spec[] = { 0.85f, 0.85f, 0.85f, 1.0f };
            GLfloat mat_shin[] = { 25.0f };
            glMaterialfv(GL_FRONT, GL_SPECULAR, mat_spec);
            glMaterialfv(GL_FRONT, GL_SHININESS, mat_shin);
            break;
        }
        case 4: {
            // Blinn-Phong: Halfway Vector & Local Viewer (specular tajam)
            glShadeModel(GL_SMOOTH);
            glLightModeli(GL_LIGHT_MODEL_LOCAL_VIEWER, GL_TRUE);
            GLfloat mat_spec[] = { 1.0f, 1.0f, 1.0f, 1.0f };
            GLfloat mat_shin[] = { 90.0f };
            glMaterialfv(GL_FRONT, GL_SPECULAR, mat_spec);
            glMaterialfv(GL_FRONT, GL_SHININESS, mat_shin);
            break;
        }
    }
}

// =========================================================================
// FUNGSI MENGGAMBAR OBJEK 3D (SESUAI MODUL 7.1)
// =========================================================================

// Penanda visual posisi sumber cahaya (bola kuning kecil)
void sumberCahaya() {
    float lx = jarakCahaya * cosf(sudutCahaya);
    float ly = tinggiCahaya;
    float lz = jarakCahaya * sinf(sudutCahaya);

    glDisable(GL_LIGHTING);
    glPushMatrix();
        glTranslatef(lx, ly, lz);
        glColor3f(1.0f, 0.95f, 0.1f);
        glutSolidSphere(0.1, 16, 16);
    glPopMatrix();
    glEnable(GL_LIGHTING);
}

// Menggambar objek bola 3D dari data face Kelompok 1 + wireframe opsional
void Gambar() {
    // 1. Gambar permukaan solid bola
    for (int i = 0; i < (int)daftarFace.size(); i++) {
        Face& f = daftarFace[i];

        if (modeShading == 1) {
            // Mode Flat: 1 normal permukaan untuk seluruh titik face
            glNormal3f(f.normal.x, f.normal.y, f.normal.z);
            glBegin(f.jumlahTitik == 3 ? GL_TRIANGLES : GL_QUADS);
            for (int k = 0; k < f.jumlahTitik; k++) {
                Titik3D v = daftarVertex[f.indeks[k]];
                glVertex3f(v.x, v.y, v.z);
            }
            glEnd();
        }
        else {
            // Mode Smooth (Lambert / Phong / Blinn): normal per vertex
            glBegin(f.jumlahTitik == 3 ? GL_TRIANGLES : GL_QUADS);
            for (int k = 0; k < f.jumlahTitik; k++) {
                Titik3D v = daftarVertex[f.indeks[k]];
                Titik3D vn = normalisasi(v);
                glNormal3f(vn.x, vn.y, vn.z);
                glVertex3f(v.x, v.y, v.z);
            }
            glEnd();
        }
    }

    // 2. Gambar garis wireframe hitam (opsional, tombol W)
    if (tampilWireframe) {
        glDisable(GL_LIGHTING);
        glEnable(GL_POLYGON_OFFSET_LINE);
        glPolygonOffset(-1.0f, -1.0f);
        glPolygonMode(GL_FRONT_AND_BACK, GL_LINE);

        glColor3f(0.05f, 0.05f, 0.05f);
        glLineWidth(1.2f);

        for (int i = 0; i < (int)daftarFace.size(); i++) {
            Face& f = daftarFace[i];
            glBegin(GL_LINE_LOOP);
            for (int k = 0; k < f.jumlahTitik; k++) {
                Titik3D v = daftarVertex[f.indeks[k]];
                glVertex3f(v.x, v.y, v.z);
            }
            glEnd();
        }

        glPolygonMode(GL_FRONT_AND_BACK, GL_FILL);
        glDisable(GL_POLYGON_OFFSET_LINE);
        glEnable(GL_LIGHTING);
    }
}

// Menampilkan teks status & kontrol pada layar (proyeksi 2D HUD)
void tampilHUD() {
    glDisable(GL_LIGHTING);
    glDisable(GL_DEPTH_TEST);

    glMatrixMode(GL_PROJECTION);
    glPushMatrix();
    glLoadIdentity();
    gluOrtho2D(0, lebarLayar, 0, tinggiLayar);

    glMatrixMode(GL_MODELVIEW);
    glPushMatrix();
    glLoadIdentity();

    char teks[160];

    const char* namaMode = "";
    if (modeShading == 1)      namaMode = "[1] FLAT SHADING (Warna Rata per Face)";
    else if (modeShading == 2) namaMode = "[2] LAMBERT (Diffuse Murni / Matte)";
    else if (modeShading == 3) namaMode = "[3] PHONG (Specular Lembut)";
    else if (modeShading == 4) namaMode = "[4] BLINN-PHONG (Specular Tajam / Berkilat)";

    glColor3f(0.3f, 1.0f, 0.4f);
    snprintf(teks, sizeof(teks), "MODE: %s", namaMode);
    write(20.0f, (float)tinggiLayar - 30.0f, 0.0f, GLUT_BITMAP_HELVETICA_18, teks);

    glColor3f(0.9f, 0.9f, 1.0f);
    snprintf(teks, sizeof(teks), "Geometri: Grid %d x %d (S x R) | Flat Diminta: %d -> Flat Aktual: %d face",
             jumlahSegmen, jumlahRing, jumlahFlat, totalFace);
    write(20.0f, (float)tinggiLayar - 55.0f, 0.0f, GLUT_BITMAP_9_BY_15, teks);

    glColor3f(1.0f, 1.0f, 1.0f);
    snprintf(teks, sizeof(teks), "Rotasi Objek [Space]: %s (%.1fx) | Cahaya [L]: %s | Wireframe [W]: %s",
             putarObjek ? "AKTIF" : "JEDA", kecepatanPutar,
             putarCahaya ? "ORBIT" : "JEDA",
             tampilWireframe ? "AKTIF" : "MATI");
    write(20.0f, (float)tinggiLayar - 75.0f, 0.0f, GLUT_BITMAP_9_BY_15, teks);

    glColor3f(0.95f, 0.85f, 0.4f);
    write(20.0f, 20.0f, 0.0f, GLUT_BITMAP_9_BY_15,
          "KONTROL: [1-4] Mode | [Space] Rotasi | [L] Orbit Cahaya | [W] Wireframe | [P] Preset N | [+/-] Kecepatan | [R] Reset | [Panah/Mouse] Sudut");

    glPopMatrix();
    glMatrixMode(GL_PROJECTION);
    glPopMatrix();
    glMatrixMode(GL_MODELVIEW);

    glEnable(GL_DEPTH_TEST);
    glEnable(GL_LIGHTING);
}

// =========================================================================
// FUNGSI CALLBACK GLUT (SESUAI MODUL 4 & MODUL 7)
// =========================================================================

void tampil() {
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);
    glLoadIdentity();

    LV();
    sumberCahaya();

    glPushMatrix();
        glRotatef(rotX, 1.0f, 0.0f, 0.0f);
        glRotatef(rotY, 0.0f, 1.0f, 0.0f);
        Gambar();
    glPopMatrix();

    tampilHUD();

    glutSwapBuffers();
}

void reshape(int w, int h) {
    if (h == 0) h = 1;
    lebarLayar = w;
    tinggiLayar = h;

    glViewport(0, 0, (GLsizei)w, (GLsizei)h);
    glMatrixMode(GL_PROJECTION);
    glLoadIdentity();
    gluPerspective(45.0f, (float)w / (float)h, 0.1f, 100.0f);
    glMatrixMode(GL_MODELVIEW);
}

void timer(int value) {
    // 1. Putaran otomatis objek
    if (putarObjek) {
        rotY += kecepatanPutar;
        if (rotY >= 360.0f) rotY -= 360.0f;
        if (rotY < 0.0f)    rotY += 360.0f;
    }

    // 2. Pergerakan orbit sumber cahaya
    if (putarCahaya) {
        sudutCahaya += kecepatanCahaya;
        if (sudutCahaya >= 2.0f * PI) {
            sudutCahaya -= 2.0f * PI;
        }
    }

    glutPostRedisplay();
    glutTimerFunc(16, timer, 0); // ~60 fps
}

void tombol(unsigned char key, int x, int y) {
    switch (key) {
        case ' ': // Jeda/lanjutkan putaran objek
            putarObjek = !putarObjek;
            break;
        case 'l':
        case 'L': // Jeda/lanjutkan orbit cahaya
            putarCahaya = !putarCahaya;
            break;
        case 'w':
        case 'W': // Nyalakan/matikan garis wireframe
            tampilWireframe = !tampilWireframe;
            break;
        case '+':
        case '=': // Tambah kecepatan putar
            kecepatanPutar += 0.5f;
            break;
        case '-':
        case '_': // Kurangi kecepatan putar
            if (kecepatanPutar > 0.5f) kecepatanPutar -= 0.5f;
            break;
        case '1':
            modeShading = 1;
            cout << "[Mode Shading]: Flat Shading aktif." << endl;
            break;
        case '2':
            modeShading = 2;
            cout << "[Mode Shading]: Lambert aktif (Diffuse Murni)." << endl;
            break;
        case '3':
            modeShading = 3;
            cout << "[Mode Shading]: Phong aktif." << endl;
            break;
        case '4':
            modeShading = 4;
            cout << "[Mode Shading]: Blinn-Phong aktif." << endl;
            break;
        case 'p':
        case 'P': // Ganti preset N dosen (42, 100, 200, 400)
            if (jumlahFlat == 42)       jumlahFlat = 100;
            else if (jumlahFlat == 100) jumlahFlat = 200;
            else if (jumlahFlat == 200) jumlahFlat = 400;
            else                        jumlahFlat = 42;

            buatBola(jumlahFlat);
            cout << "[Preset]: N = " << jumlahFlat
                 << " -> Grid " << jumlahSegmen << " x " << jumlahRing
                 << " (" << totalFace << " face)" << endl;
            break;
        case 'r':
        case 'R': // Reset rotasi & posisi cahaya
            rotX = 20.0f;
            rotY = 0.0f;
            kecepatanPutar = 1.0f;
            sudutCahaya = 0.0f;
            break;
        case 27: // Tombol ESC untuk keluar
            exit(0);
            break;
    }
    glutPostRedisplay();
}

void specialKey(int key, int x, int y) {
    switch (key) {
        case GLUT_KEY_LEFT:
            rotY -= 5.0f;
            break;
        case GLUT_KEY_RIGHT:
            rotY += 5.0f;
            break;
        case GLUT_KEY_UP:
            rotX -= 5.0f;
            break;
        case GLUT_KEY_DOWN:
            rotX += 5.0f;
            break;
    }
    glutPostRedisplay();
}

void mouse(int button, int state, int x, int y) {
    if (button == GLUT_LEFT_BUTTON) {
        if (state == GLUT_DOWN) {
            sedangDrag = true;
            mouseXTerakhir = x;
            mouseYTerakhir = y;
        }
        else if (state == GLUT_UP) {
            sedangDrag = false;
        }
    }
}

void motion(int x, int y) {
    if (sedangDrag) {
        rotY += (float)(x - mouseXTerakhir) * 0.5f;
        rotX += (float)(y - mouseYTerakhir) * 0.5f;
        mouseXTerakhir = x;
        mouseYTerakhir = y;
        glutPostRedisplay();
    }
}

int main(int argc, char* argv[]) {
    cout << "========================================================" << endl;
    cout << "  TUGAS GRAFIKA KOMPUTER: ANIMASI & MODEL PENCAHAYAAN   " << endl;
    cout << "========================================================" << endl;
    cout << "Masukkan jumlah flat (N) [Contoh: 42, 100, 200]: ";
    cin >> jumlahFlat;

    if (jumlahFlat < 4) {
        cout << "Nilai terlalu kecil, disesuaikan ke minimum 4." << endl;
        jumlahFlat = 4;
    }

    buatBola(jumlahFlat);

    cout << "\n[Hasil Perhitungan Geometri Bola]:" << endl;
    cout << " - Cincin Latitude (R)  : " << jumlahRing << endl;
    cout << " - Segmen Longitude (S) : " << jumlahSegmen << endl;
    cout << " - Total Face Aktual    : " << totalFace << " face (S x R)" << endl;
    cout << "\nKlik jendela OpenGL untuk menggunakan kontrol keyboard & mouse." << endl;

    glutInit(&argc, argv);
    glutInitDisplayMode(GLUT_DEPTH | GLUT_DOUBLE | GLUT_RGBA);
    glutInitWindowPosition(100, 100);
    glutInitWindowSize(lebarLayar, tinggiLayar);
    glutCreateWindow("Tugas Grafkom: Flat, Lambert, Phong & Blinn-Phong");

    glClearColor(0.06f, 0.07f, 0.10f, 1.0f);

    glutDisplayFunc(tampil);
    glutReshapeFunc(reshape);
    glutKeyboardFunc(tombol);
    glutSpecialFunc(specialKey);
    glutMouseFunc(mouse);
    glutMotionFunc(motion);
    glutTimerFunc(16, timer, 0);

    glutMainLoop();
    return 0;
}
