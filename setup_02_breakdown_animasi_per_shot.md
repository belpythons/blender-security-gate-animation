# Setup 02: Breakdown Lengkap Timeline (Intro, Shot 1–6, Rolling Credits & Ending)

- **Lokasi File (Root Directory):** Simpan sebagai `08_breakdown_per_shot.md` di root workspace.
- **Format Output:** `1920 x 1080` (Full HD 16:9), `24 fps`.
- **Struktur Susunan Video Final (di Blender Video Sequencer / VSE):**
  1. **SECTION 0 — Video Intro Kampus:** File video intro di root (durasi ~`5 detik` / `~120 frame`, otomatis mengikuti durasi asli video).
  2. **SECTION 1 — Animasi 3D Utama (Shot 1–6):** `340 Frame` (`14.17 detik` @ `24 fps`) di Scene 3D (`Frame 1–340`).
  3. **SECTION 2 — Rolling Credits (Vertical Scroll):** `240 Frame` (`10.0 detik` @ `24 fps`) — teks credit bergulir vertikal dari bawah ke atas dengan interpolasi *Linear*.
  4. **SECTION 3 — Video Ending / Outro Kampus:** *Hard Cut* langsung dari Rolling Credits ke file video ending di root (durasi ~`8 detik` / `~192 frame`, otomatis mengikuti durasi asli video).
- **Manajemen Kamera 3D:** Semua kamera (`CAM_01` s.d. `CAM_06`) dimasukkan ke `COL_Cameras` dan di-binding otomatis menggunakan **Timeline Markers** (`Bind Camera to Markers`) pada Scene 3D.

---

## SECTION 0 — VIDEO INTRO (Sebelum Animasi 3D Dimulai)
- **Sumber Aset:** File video intro kampus di root (logo STITEK / USTB — *"The Knowledgeable and Virtue Campus"*, durasi ~5 detik).
- **Setup VSE:** Diletakkan di paling awal timeline VSE (`Start Frame: 1`), lengkap dengan track audio bawaannya (jika ada). Setelah frame terakhir video intro selesai, langsung transisi bersih (*Cut* atau *Crossfade* singkat 6 frame) masuk ke Shot 1 animasi 3D.

---

## SECTION 1 — ANIMASI 3D UTAMA (`Scene_3D`: Frame `1 – 340`)

### SHOT 1 — Mobil Datang ke Depan Portal (Panel 1)
- **Frame Range (Scene 3D):** `1 – 60` (`2.5 detik`)
- **Kamera & Framing:** `CAM_01_WideIn` | Focal Length `35 mm` | Posisi `(-1.5, -10.5, 2.2)` | **Wide Shot** menampilkan jalan aspal, marka STOP di bagian bawah, mobil sedan datang dari tengah, palang tertutup, dan Pos Jaga di sisi kanan.
- **Animasi per Objek:**
  - `OBJ_Mobil_Sedan`: `CAR_ROOT` melaju dari `Y = -14.0 m` ke `Y = -1.5 m` (frame `1–55`, interpolasi *Ease Out*). Keempat roda berputar sinkron. Pada frame `50–58`, `CAR_BODY` menunduk ringan (`Pitch +1.5°` -> `0°`) untuk efek suspensi rem.
  - `OBJ_Palang_Portal`: Tertutup `0°`, lampu indikator menyala **Merah**.
  - `OBJ_Satpam`: Pose *Idle* berdiri tenang di samping Pos Jaga.

### SHOT 2 — Satpam Menghampiri Mobil (Panel 2)
- **Frame Range (Scene 3D):** `61 – 120` (`2.5 detik`)
- **Kamera & Framing:** `CAM_02_Interact` | Focal Length `50 mm` | Posisi `(-2.5, 1.8, 1.5)` | **Medium Shot** dengan batang palang merah-putih sebagai *foreground framing*, fokus ke pintu mobil yang terbuka dan Satpam yang menghampiri.
- **Animasi per Objek:**
  - `OBJ_Mobil_Sedan`: `Door_Driver` berotasi membuka `0°` -> `50°` (frame `65–80`), bertahan terbuka saat interaksi, lalu menutup kembali ke `0°` (frame `108–120`).
  - `OBJ_Satpam`: Berjalan mendekati pintu mobil (frame `61–85`), badan sedikit membungkuk ramah (`Spine Pitch +10°`, Shape Key `Smile: 0.7`), lalu mundur kembali ke sisi pos jaga (frame `95–120`).
  - `OBJ_Palang_Portal`: Tetap tertutup `0°`, lampu **Merah**.

### SHOT 3 — Satpam Membuka Palang Portal (Panel 3)
- **Frame Range (Scene 3D):** `121 – 170` (`2.08 detik`)
- **Kamera & Framing:** `CAM_03_Barrier` | Focal Length `40 mm` | Posisi `(-2.2, -3.5, 1.7)` | **Medium Shot** dari sudut samping-belakang kap mobil (*over-the-hood*), menyorot palang yang terangkat dan Satpam berdiri tegap di samping tiang.
- **Animasi per Objek:**
  - `OBJ_Palang_Portal`: Frame `126`, lampu indikator berubah dari Merah ke **Hijau**. Frame `126–155`, `Palang_Arm` berotasi mulus `0°` -> `90°` dengan sedikit *overshoot* halus di akhir.
  - `OBJ_Satpam`: Berdiri tegap di samping tiang palang, tangan kiri melakukan gestur menekan tombol/mempersilakan.
  - `OBJ_Mobil_Sedan`: Diam (*idle*).

### SHOT 4 — Satpam Memberikan Hormat (Panel 4)
- **Frame Range (Scene 3D):** `171 – 220` (`2.08 detik`)
- **Kamera & Framing:** `CAM_04_Salute` | Focal Length `65 mm` (aktifkan *Depth of Field* f/4.0 fokus ke wajah Satpam) | Posisi `(1.2, -2.5, 1.6)` | **Medium Close-Up** Satpam di sisi kanan frame dengan mobil krem dan palang terbuka di latar belakang kiri.
- **Animasi per Objek:**
  - `OBJ_Satpam`: Frame `171–185`, lengan kanan diangkat rapi menuju pelipis topi (pose **Hormat / Salute**), mata berkedip ringan (`Blink` di frame `195–200`), pose hormat ditahan tegap.
  - `OBJ_Mobil_Sedan` & `OBJ_Palang_Portal`: Diam, palang tetap terbuka `90°`.

### SHOT 5 — Mobil Beranjak Pergi (Panel 5)
- **Frame Range (Scene 3D):** `221 – 280` (`2.5 detik`)
- **Kamera & Framing:** `CAM_05_Depart` | Focal Length `35 mm` | Posisi `(-2.8, 4.5, 2.0)` | **Wide Shot** dari depan-kiri jalur, memperlihatkan mobil mulai melaju melewati portal sementara Satpam mempertahankan hormat di sisi kanan.
- **Animasi per Objek:**
  - `OBJ_Mobil_Sedan`: Frame `225–280`, `CAR_ROOT` berakselerasi (*Ease In*) dari `Y = -1.5 m` menuju `Y = +5.5 m`. Keempat roda berputar sinkron.
  - `OBJ_Satpam`: Menahan pose hormat hingga frame `265`, lalu menurunkan tangan kanan kembali ke posisi *Idle* (frame `266–280`).
  - `OBJ_Palang_Portal`: Tetap terbuka `90°`, lampu **Hijau**.

### SHOT 6 — Mobil Meninggalkan Pos Portal (Panel 6)
- **Frame Range (Scene 3D):** `281 – 340` (`2.5 detik`)
- **Kamera & Framing:** `CAM_06_Outro` | Focal Length `35 mm` | Posisi `(4.5, 11.0, 2.8)` | **Distant / Tracking Shot** dari kejauhan; mobil melintas ke arah kanan bawah frame meninggalkan Pos Jaga dan Satpam yang tampak kecil di latar belakang.
- **Animasi per Objek:**
  - `OBJ_Mobil_Sedan`: Melaju dari `Y = +5.5 m` menuju `Y = +18.0 m` (sedikit berbelok kanan lembut), siluet `OBJ_Driver_Dummy` terlihat dari balik kaca.
  - `OBJ_Palang_Portal`: Frame `310–340`, palang mulai turun perlahan kembali ke `0°`.
  - `OBJ_Satpam`: Berdiri *Idle* di depan Pos Jaga.

---

## SECTION 2 — ROLLING CREDITS (`Scene_Credits`: `240 Frame` / `10.0 detik`)
- **Gaya & Animasi:**
  - Latar belakang gelap solid (`#0A0D12`) agar elegan dan mudah dibaca, menyambung mulus dengan warna dasar Video Ending.
  - Teks warna putih bersih (`#F5F5F5`) dengan judul bagian berwarna emas hangat (`#E8C574`) atau putih tebal, menggunakan font *Sans-Serif* / *Monospace* yang rapi (rata tengah untuk judul & kolom rapi sejajar kiri-kanan untuk peran dan nama).
  - **Animasi Rolling:** Teks bergulir vertikal secara konstan (**Linear Interpolation**) dari bawah luar layar hingga seluruh teks naik melewati bagian atas layar selama `240 frame` (`10 detik`).
- **Teks Lengkap Rolling Credits (Wajib Sama Persis):**

```text
                PORTAL GATE ANIMATION
     Sekolah Tinggi Teknologi Bontang (STITEK)



                   PRODUCTION CREDITS

Concept Creator & Creative Direction    Muhammad Ammar Alfarabi (202312056)
Visual & Material Research              Muhammad Ammar Alfarabi (202312056)
Cinematography Concept                  Muhammad Ammar Alfarabi (202312056)

Production Planning                     Rivaldi (202312050)
Scene Layout & Asset Specification      Rivaldi (202312050)

Lead 3D Modeling & Environment          Belva Pranama Sriwibowo (202312066)
Character Rigging & 3D Animation        Belva Pranama Sriwibowo (202312066)
HDRI Lighting & PBR LookDev             Belva Pranama Sriwibowo (202312066)
Camera, Audio SFX, VSE & Final Render   Belva Pranama Sriwibowo (202312066)



                    ACADEMIC CONTEXT

Course                  MUL751 — Visualisasi dan Animasi (2026/2027)
Lecturer                Zelli Ghea Mardi A, M.Kom
Department              Informatics Engineering — USTB



                    TOOLS & ASSETS

3D Software             Blender 5.3
HDRI Environment        Kloofendal 48d Partly Cloudy (Pure Sky) — Poly Haven (CC0)
Brand & Logo            Universitas Sains dan Teknologi Bontang (USTB)
Audio & SFX             Procedural Audio / Custom SFX

           STITEK Bontang
             "The Knowledgeable and Virtue Campus"
```

---

## SECTION 3 — VIDEO ENDING / OUTRO (Cut Langsung dari Rolling Credits)
- **Sumber Aset:** File video ending kampus di root (animasi logo Universitas Sains dan Teknologi Bontang / USTB berlatar gelap, durasi ~8 detik).
- **Transisi:** **Hard Cut** tepat setelah teks terakhir Rolling Credits keluar dari layar (atau tepat setelah tagline *"The Knowledgeable and Virtue Campus"* selesai melintas), langsung masuk ke frame pertama Video Ending hingga selesai.