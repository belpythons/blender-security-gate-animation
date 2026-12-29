# Object Specification: Pagar, Vegetasi & Bangunan Latar (`OBJ_Supporting`)

- **Collection:** `COL_Environment`
- **Referensi Visual:** `refs/ref_environment_pos_palang.png`, `refs/ref_storyboard_1_6.png`

## 1. Komponen Mesh
1. **Pagar Besi Modular (`OBJ_Pagar`):**
   - 1 modul lebar `2.0 m`, tinggi `1.3 m` (~80 tris/modul), terdiri dari tiang samping, rel atas-bawah, dan jeruji vertikal.
   - Diduplikasi memanjang ke kiri dan kanan area gerbang menggunakan *Array Modifier* agar ringan.
2. **Vegetasi Stylized (`OBJ_Vegetasi`):**
   - **Semak-semak (`Bush_Modular`):** Kumpulan bentuk organik/icosphere halus (tinggi `0.6 m – 0.9 m`), diletakkan berjajar di sepanjang area rumput/trotoar tepi kiri dan kanan.
   - **Pohon Tipe A (`Tree_Stylized`):** Batang silinder ramping + tajuk bulat/oval *stylized* (tinggi `3.5 m`), ditempatkan di beberapa titik luar pagar.
3. **Lahan Rumput Tepi (`OBJ_Rumput`):**
   - Bidang hijau lembut di luar trotoar kiri dan kanan tempat semak dan pohon berdiri.
4. **Bangunan Latar (`OBJ_BG_Buildings`):**
   - 2–3 blok bangunan kotak putih/krem polos berukuran besar di kejauhan (`Y = 18.0 m` s.d. `35.0 m`) untuk menutup garis horizon dan menjaga fokus visual tetap pada area portal (sesuai Panel 1–6).

## 2. Material PBR
- **Pagar Besi:** Base Color `#4A554E`, `Metallic: 0.6`, `Roughness: 0.45`.
- **Semak & Tajuk Pohon:** Variasi warna hijau zaitun hangat (`#5E7A47` dan `#738F58`), `Roughness: 0.85`.
- **Batang Pohon:** Base Color `#5C4636`, `Roughness: 0.9`.
- **Bangunan Latar:** Base Color `#EDE9E0`, `Roughness: 0.9`.