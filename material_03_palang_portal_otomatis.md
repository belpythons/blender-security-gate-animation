# Object Specification: Palang Portal Otomatis (`OBJ_Palang_Portal`)

- **Collection:** `COL_Props`
- **Referensi Visual:** `refs/ref_environment_pos_palang.png` (PDF Slide 11 - Kanan: Komponen Palang Otomatis Modular)
- **Dimensi:** Base tiang `0.35 m x 0.35 m x 1.05 m`, panjang batang palang `3.2 m` (estimasi ~310 tris).

## 1. Komponen Mesh
1. **Base Tiang (`Palang_Base`):**
   - Kotak vertikal dengan sudut *bevel* halus, warna krem batu (`#CBBBA0`), berdiri di atas pulau jalan (`Z = 0.15 m`).
2. **Batang Palang (`Palang_Arm`):**
   - Balok/silinder pipih panjang `3.2 m` bermotif garis belang putih (`#F2F2F2`) dan merah (`#D93829`).
   - **Wajib (Pivot Point):** Origin/Pivot harus diletakkan tepat di poros engsel pangkal palang (`X = +1.85 m, Z = 0.95 m`) agar rotasi lokal `0°` (horizontal/tertutup) menuju `90°` (vertikal/terbuka) berjalan akurat.
3. **Lampu Indikator (`Palang_Light`):**
   - Modul lampu bulat/kotak di sisi depan tiang base tepat di poros engsel.
4. **Tiang Penyangga Ujung (`Palang_Rest`):**
   - Tiang pendek di sisi kiri jalur (`X = -1.55 m`) dengan bantalan kecil sebagai dudukan ujung palang saat tertutup (sesuai Panel 1 & 5).

## 2. Material PBR & Shader Animatable
- **Base Tiang:** Base Color `#CBBBA0`, `Roughness: 0.7`.
- **Batang Palang:** Tekstur garis merah-putih bergantian, `Roughness: 0.35`.
- **Lampu Indikator (`MAT_Indicator_Light`):**
  - Menggunakan `Principled BSDF` dengan `Emission Strength: 5.0`.
  - Nilai `Emission Color` di-keyframe:
    - **Tertutup (Shot 1–2):** Merah (`#FF2200`)
    - **Terbuka (Shot 3–6):** Hijau (`#00FF44`)