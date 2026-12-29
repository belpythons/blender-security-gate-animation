# Object Specification: Pos Jaga / Kios Modular (`OBJ_Pos_Jaga`)

- **Collection:** `COL_Environment`
- **Referensi Visual:** `refs/ref_environment_pos_palang.png` (PDF Slide 11 - Kanan: Komponen Kios Jaga Modular)
- **Dimensi:** Panjang `3.0 m`, Lebar `2.2 m`, Tinggi `2.6 m` (berdiri di atas pulau jalan `Z = 0.15 m`, estimasi ~450 tris).

## 1. Komponen Mesh Modular
1. **Atap Hijau (`Pos_Atap`):**
   - Bentuk oval/persegi panjang bersudut melengkung tebal, warna hijau tua (`#2B4C3B`).
   - Lis pondasi bagian bawah (plint) dengan bentuk dan warna hijau tua yang senada.
2. **Badan Dinding (`Pos_Dinding`):**
   - Dinding melengkung bagian bawah dan lis atas warna krem (`#E8DEC8`).
3. **Panel Jendela Melengkung (`Pos_Jendela`):**
   - Kaca transparan melengkung mengelilingi sisi depan dan samping pos.
   - Bingkai dan tiang pembagi (*mullion*) warna hijau tua (`#2B4C3B`).
4. **Pintu Pos (`Pos_Pintu`):**
   - Terletak di sisi kiri pos (menghadap jalur mobil masuk), memiliki panel kaca di bagian atas, gagang pintu metal kecil, dan bingkai hijau tua.
5. **Interior Siluet (`Pos_Interior`):**
   - 1 meja jaga sederhana dan 1 kursi gelap di dalam pos agar ruangan tidak terlihat kosong dari balik kaca transparan.

## 2. Material PBR
- **Atap, Pondasi & Bingkai Hijau:** Base Color `#2B4C3B`, `Roughness: 0.55`.
- **Dinding Krem:** Base Color `#E8DEC8`, `Roughness: 0.75`.
- **Kaca Pos:** `Transmission Weight: 0.8`, `Roughness: 0.08`, sedikit tint hijau gelap (`#C8D6CE`).