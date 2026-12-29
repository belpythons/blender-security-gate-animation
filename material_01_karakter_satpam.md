# Object Specification: Karakter Security / Satpam (`OBJ_Satpam`)

- **Collection:** `COL_Hero`
- **Referensi Visual:** `refs/ref_satpam.png` (PDF Slide 10 - Kiri: Orthographic T-Pose, Saluting Pose, Aksesoris)
- **Dimensi:** Tinggi total `1.75 m` (berdiri di atas permukaan trotoar `Z = 0.15 m`).
- **Gaya Visual:** Stylized Low-Mid Poly (~10k–15k tris), topologi *quad* bersih khususnya di area persendian (bahu, siku, pergelangan tangan, lutut) agar deformasi saat pose hormat tidak pecah.

## 1. Komponen Mesh & Proporsi
1. **Kepala & Wajah:**
   - Proporsi kepala sedikit *stylized* (bersih, tanpa detail pori).
   - Rambut pendek rapi warna cokelat gelap (`#2B211B`).
   - Mata bulat gelap, alis tegas, hidung dan mulut sederhana.
2. **Seragam Utama:**
   - **Kemeja:** Lengan panjang warna krem (`#D8CFAF`), kerah lipat rapi, saku dada kiri-kanan dengan penutup hijau tua.
   - **Dasi & Pangkat Bahu:** Warna hijau tua (`#2B4C3B`).
   - **Celana:** Celana panjang rapi warna hijau tua (`#244032`).
   - **Sepatu Bot:** Cokelat tua/hitam (`#2E2018`) dengan sol sedikit tebal.
3. **Aksesoris Terpisah (Modular — di-parent ke Bone terkait):**
   - `Acc_Topi_Pet`: Topi pet hijau tua dengan visor gelap, lis emas, dan badge depan (parent ke `Bone_Head`).
   - `Acc_Lencana_Dada`: Lencana perisai emas di dada kiri (parent ke `Bone_Chest`).
   - `Acc_Sabuk_HT`: Ikat pinggang cokelat dengan gesper emas + HT/Radio kecil berantena di pinggang kiri (parent ke `Bone_Pelvis`).

## 2. Material PBR (Principled BSDF)
- **Kain Seragam (Krem & Hijau):** `Roughness: 0.85`, `Specular IOR Level: 0.2`, `Sheen Weight: 0.1`.
- **Kulit Wajah & Tangan:** Base Color `#E2B49A`, `Roughness: 0.65`, `Subsurface Weight: 0.1`.
- **Logam Lencana/Gesper:** Base Color `#D4AF37`, `Metallic: 0.9`, `Roughness: 0.25`.
- **Sepatu & Sabuk:** `Roughness: 0.45`, `Specular IOR Level: 0.4`.

## 3. Sistem Rigging & Shape Keys
- **Armature (`RIG_Satpam`):** Dibangun dalam posisi **T-Pose**.
  - Hirarki tulang: `Root` -> `Pelvis` -> `Spine` -> `Chest` -> `Neck` -> `Head`; `Shoulder/UpperArm/Forearm/Hand` (L & R); `Thigh/Shin/Foot` (L & R).
  - **Kontrol IK/FK Lengan Kanan (Wajib):** Memastikan tangan kanan dapat diangkat presisi menyentuh pelipis topi untuk pose **Hormat (Salute)** di Shot 4 & 5.
- **Shape Keys (Prioritas Efisien):**
  - `Basis` (Netral)
  - `Smile` (Senyum ramah saat menghampiri mobil di Shot 2)
  - `Blink` (Kedipan mata natural di Shot 4)