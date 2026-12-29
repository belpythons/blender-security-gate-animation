# Object Specification: Mobil Sedan Krem + Pengemudi (`OBJ_Mobil_Sedan`)

- **Collection:** `COL_Hero`
- **Referensi Visual:** `refs/ref_mobil.png` (PDF Slide 10 - Kanan: Mobil Sedan Krem & Exploded Views)
- **Dimensi:** Panjang `4.0 m`, Lebar `1.7 m`, Tinggi `1.45 m` (ban menyentuh aspal di `Z = 0.0 m`).
- **Gaya Visual:** Stylized Sedan Kompak membulat (bersih, ramah, tidak kaku).

## 1. Komponen Mesh
1. **Eksterior Utama (`CAR_BODY`):**
   - Bodi sedan membulat warna krem hangat (`#E6D5B8`).
   - Kaca depan (*windshield*), kaca belakang, dan kaca jendela samping transparan.
   - Bemper depan & belakang warna abu-abu kecokelatan (`#5A5650`).
   - Grille depan gelap, lampu depan (putih hangat), lampu sein (oranye lembut), lampu belakang (merah), spion kiri & kanan.
   - *Catatan Optimasi:* Kap mesin dan bagasi menyatu dengan bodi (tidak perlu dianimasikan terbuka karena tidak ada di storyboard).
2. **Pintu Interaktif (`Door_Driver`):**
   - Pintu depan sisi yang menghadap Pos Jaga dipisahkan dari mesh bodi utama.
   - **Pivot / Origin Point** wajib berada tepat di engsel depan pintu agar dapat berotasi membuka `0°` s.d. `50°` pada sumbu Z lokal di Shot 2.
3. **4 Roda Terpisah (`Wheel_FL`, `Wheel_FR`, `Wheel_RL`, `Wheel_RR`):**
   - Terdiri dari ban karet hitam doff, velg silver metalik, dan hub tengah.
   - Origin diletakkan tepat di pusat poros masing-masing roda agar putaran gelinding presisi dan tidak oleng.
4. **Interior Sederhana & Karakter Pengemudi (`OBJ_Driver_Dummy`):**
   - Dashboard gelap, setir, 2 jok depan & 1 jok belakang warna krem tua (`#B8A68A`).
   - `OBJ_Driver_Dummy`: Karakter low-poly (kepala, torso, kedua lengan memegang setir) duduk di kursi pengemudi agar mobil tidak terlihat berjalan sendiri pada Shot 3 & 6.

## 2. Material PBR (Principled BSDF)
- **Cat Bodi Krem:** Base Color `#E6D5B8`, `Metallic: 0.1`, `Roughness: 0.25`, `Coat Weight: 0.4`, `Coat Roughness: 0.1`.
- **Kaca Mobil:** Base Color `#22282B`, `Transmission Weight: 0.85`, `Roughness: 0.05`, `IOR: 1.45`.
- **Ban Karet:** Base Color `#1E1E1E`, `Roughness: 0.85`.
- **Velg Metal:** Base Color `#C8CCD0`, `Metallic: 0.85`, `Roughness: 0.3`.
- **Lampu Depan / Belakang:** Sedikit `Emission Strength: 0.5` agar tampak hidup saat sore hari.

## 3. Hirarki Rigging
- `CAR_ROOT` (Empty/Bone utama untuk translasi sepanjang jalan & belok ringan)
  - `CAR_BODY` (untuk animasi *pitching*/suspensi saat mengerem & berakselerasi)
    - `Door_Driver` (rotasi buka/tutup pintu pada sumbu Z)
    - `OBJ_Driver_Dummy`
  - `Wheel_FL`, `Wheel_FR`, `Wheel_RL`, `Wheel_RR` (rotasi lokal X sinkron dengan jarak tempuh mobil).