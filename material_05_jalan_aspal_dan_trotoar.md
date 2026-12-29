# Object Specification: Jalan Aspal, Marka STOP & Trotoar (`OBJ_Jalan_Trotoar`)

- **Collection:** `COL_Environment`
- **Referensi Visual:** `refs/ref_environment_pos_palang.png`, `refs/ref_storyboard_1_6.png`

## 1. Komponen Mesh
1. **Jalan Aspal (`OBJ_Jalan`):**
   - Bidang datar (`Z = 0.0 m`) dengan 2 jalur (jalur masuk di kiri Pos Jaga, jalur keluar di kanan Pos Jaga).
   - Lebar masing-masing jalur `3.5 m`, panjang total `45.0 m` (dari `Y = -20.0 m` hingga `Y = +25.0 m`).
2. **Marka Jalan (`OBJ_Marka_STOP`):**
   - Garis putih melintang + tulisan **"STOP"** besar warna putih (`#F0F0F0`) pada `Y = -0.5 m` (tepat di depan garis palang) di kedua jalur.
   - Diletakkan pada ketinggian `Z = 0.005 m` (atau menggunakan UV texture langsung pada aspal) agar tidak terjadi *Z-fighting*.
3. **Trotoar & Pulau Jalan (`OBJ_Trotoar`):**
   - **Pulau Jalan Tengah:** Bentuk kapsul/oval memanjang dengan tinggi `0.15 m` dan tepi *bevel* halus sebagai landasan Pos Jaga dan Tiang Palang.
   - **Trotoar Tepi:** Berada di sisi kiri dan kanan terluar jalan (`Z = 0.15 m`), lebar `1.5 m`.

## 2. Material PBR
- **Aspal:** Base Color `#3A3D40`, `Roughness: 0.8`, ditambahkan procedural *Noise Texture* skala halus ke *Bump* (`Strength: 0.05`) dan variasi *Roughness*.
- **Beton Trotoar:** Base Color `#B8B4AC`, `Roughness: 0.85`.
- **Marka Putih:** Base Color `#EFEFEF`, `Roughness: 0.7`.