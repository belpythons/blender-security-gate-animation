# 03. Kebutuhan Setup: Cahaya, Material, Tekstur & Ambient

Dokumen ini mengatur seluruh tampilan visual agar 100% dibuat dari nol di **Blender 3.6.23.0** tanpa aset eksternal, tetap setia pada palet warna referensi, serta kompatibel saat di-export ke `.fbx`.

---

## 1. Palet Material Prosedural (`Principled BSDF` — API Blender 3.6)

> **Catatan Penting Blender 3.6:** Selalu gunakan nama socket versi 3.6: `'Base Color'`, `'Metallic'`, `'Specular'`, `'Roughness'`, `'Clearcoat'`, `'Emission'`, dan `'Emission Strength'`.

| Nama Material | Objek Target | HEX | Parameter Principled BSDF |
| :--- | :--- | :--- | :--- |
| `Mat_Car_Cream` | Bodi mobil sedan | `#DDD2BE` | Roughness `0.25`, Specular `0.60`, Clearcoat `0.50` |
| `Mat_Car_Glass` | Kaca mobil (gelap) | `#1B2228` | Roughness `0.06`, Specular `0.90`, Metallic `0.15` |
| `Mat_Car_Bumper` | Bumper & trim mobil | `#5C554E` | Roughness `0.65`, Specular `0.35` |
| `Mat_Car_Tire` | Ban karet | `#202224` | Roughness `0.85`, Specular `0.20` |
| `Mat_Car_Rim` | Velg & reflektor | `#BFC4C8` | Metallic `0.75`, Roughness `0.25` |
| `Mat_Car_Headlight` | Lampu depan mobil | `#FFF7D6` | Emission `#FFF7D6`, Emission Strength `1.5` |
| `Mat_Booth_Cream` | Dinding pos jaga | `#E6DCC8` | Roughness `0.55`, Specular `0.30` |
| `Mat_Booth_Glass` | Kaca jendela pos jaga | `#36464D` | Roughness `0.10`, Specular `0.80`, Alpha `0.55` (`BLEND`) |
| `Mat_Green_Dark` | Atap/lis pos, celana, topi, dasi | `#274D35` | Roughness `0.60`, Specular `0.25` |
| `Mat_Guard_Shirt` | Kemeja seragam satpam | `#D6CBB3` | Roughness `0.75`, Specular `0.20` |
| `Mat_Guard_Skin` | Wajah & tangan satpam | `#DBA882` | Roughness `0.60`, Specular `0.25` |
| `Mat_Guard_Leather` | Sabuk, sepatu, HT | `#3B281E` | Roughness `0.45`, Specular `0.40` |
| `Mat_Guard_Gold` | Lencana & gesper | `#D4AF37` | Metallic `0.90`, Roughness `0.20` |
| `Mat_Road_Asphalt` | Permukaan jalan | `#494C52` | Roughness `0.85`, + *Noise Texture* ringan ke `Bump` |
| `Mat_Concrete` | Trotoar & boks palang | `#C9BFA9` | Roughness `0.75`, Specular `0.25` |
| `Mat_Fence_Metal` | Pagar besi | `#7A7F78` | Metallic `0.60`, Roughness `0.45` |
| `Mat_Foliage_Light` | Semak & tajuk pohon | `#6B8C4F` | Roughness `0.80`, Specular `0.15` |
| `Mat_Foliage_Dark` | Variasi semak | `#4E6E3B` | Roughness `0.85`, Specular `0.15` |
| `Mat_Light_Status` | Lampu indikator palang | `#E62828` → `#24E652` | Emission Strength `6.0` (di-keyframe merah ke hijau) |

---

## 2. Tekstur PNG Prosedural (Dibuat via Python `bpy.data.images.new`)

Untuk elemen yang membutuhkan pola grafis sekaligus tetap terbaca saat export `.fbx` ke Unity, buat 2 file gambar PNG langsung lewat kode Python dan simpan ke `exports\textures\`:

1. **`barrier_stripes.png` (`512 × 128` px):** Pola garis diagonal/blok merah (`#C8372D`) dan putih (`#F2F2F2`) untuk batang palang portal.
2. **`road_stop_mark.png` (`512 × 256` px):** Garis batas putih solid dan teks `STOP` berwarna putih pudar di atas latar transparan untuk dipasang pada plane tipis (`Z = 0.01 m`) di `Y = +1.8 m`.

---

## 3. Setup Pencahayaan (Lighting) & World Ambient

Nuansa visual yang ditargetkan adalah **sore hangat (*Golden/Warm Afternoon*)** dengan bayangan lembut dan konsisten:

* **World Shader (Pengganti HDRI Eksternal):**
  * Gunakan node `ShaderNodeTexSky` dengan `sky_type = 'NISHITA'`.
  * `sun_elevation`: `~18° – 22°` (cahaya sore hangat keemasan).
  * `sun_rotation`: Diarahkan menyamping agar bayangan pos jaga dan mobil jatuh diagonal ke arah jalan (tidak menutupi wajah satpam).
  * `strength`: `0.45` agar ambient terang lembut tanpa *overexposed*.
* **Primary Light (`Sun_Warm`):**
  * Tipe: `SUN`, warna `#FFE6C2`, Energy `3.0`, Angle `2.5°` (menghasilkan pinggiran bayangan halus).
* **Fill Light (`Area_Fill` — Opsional Lembut):**
  * Tipe: `AREA` ukuran `6 m × 6 m` dari arah berlawanan matahari, warna `#DCE8FF`, Energy `40 W`, tanpa bayangan (*Shadow Off*) untuk mengangkat area gelap pada sisi pintu mobil.

---

## 4. Konfigurasi Render EEVEE & Color Management

* **Color Management:** `View Transform = 'Filmic'`, `Look = 'Medium Contrast'`, `Exposure = 0.0`.
* **EEVEE Settings:**
  * `use_gtao = True` (Ambient Occlusion, distance `0.6 m`) agar lekukan low-poly terlihat berdimensi.
  * `use_bloom = True` (threshold `1.2`, intensity `0.08`) agar lampu palang merah/hijau berpendar lembut.
  * `use_soft_shadows = True`, Cube Size `1024 px`, Cascade Size `2048 px`.
  * `taa_render_samples = 64` (final) / `16` (preview).