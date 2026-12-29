# Setup 01: Environment Layout, HDRI Lighting & Color Grading

- **Software Target:** `Blender 5.3`
- **Lokasi File (Root Directory):** Simpan sebagai `07_environment_dan_lighting.md` di root workspace.

## 1. Peta Koordinat Dunia (Satuan: Meter, Z-Up)
- **Titik Pusat `(0, 0, 0)`:** Tengah jalur masuk tepat pada area marka **STOP**.
- **Sumbu Gerak Mobil:** Melaju lurus sepanjang sumbu Y:
  - Titik Awal: `Y = -14.0 m`
  - Titik Berhenti (Depan Palang): `Y = -1.5 m`
  - Titik Akhir (Meninggalkan Pos): `Y = +18.0 m`
- **Pos Jaga (`OBJ_Pos_Jaga`):** Berada di pulau jalan kanan pada `X = +3.2 m, Y = 0.0 m, Z = 0.15 m`.
- **Tiang Palang (`OBJ_Palang_Portal`):** Berada pada `X = +1.85 m, Y = +0.5 m, Z = 0.15 m` (ujung palang melintang ke kiri hingga `X = -1.35 m`).
- **Satpam (`OBJ_Satpam`):** Posisi awal berdiri pada `X = +2.1 m, Y = -0.8 m, Z = 0.15 m`.

## 2. World HDRI Setup (File Lokal di Root — Poly Haven CC0)
Gunakan file HDRI lokal yang sudah tersedia langsung di **root directory** workspace (tidak perlu mengunduh ulang dari internet):

- **Nama Aset:** `Kloofendal 48d Partly Cloudy (Pure Sky)` — Poly Haven (CC0)
- **File Lokal di Root:** Deteksi otomatis file `.hdr` di root (contoh: `kloofendal_48d_partly_cloudy_puresky_4k.hdr` atau `*.hdr` di root).

### Pengaturan World Shader & Sun Light
1. **World Node Setup:**
   - `Texture Coordinate (Generated)` -> `Mapping` (`Rotation Z: 45°` agar arah matahari jatuh dari sisi kanan-belakang membentuk bayangan panjang yang estetik) -> `Environment Texture (HDRI lokal di root)` -> `Background (Strength: 1.0)` -> `World Output`.
2. **Sun Light Pendamping (`Sun_KeyLight`):**
   - Tipe: `SUN`
   - Color: `#FFE2BD` (Warm Afternoon / Golden Touch agar tetap hangat menyatu dengan langit *partly cloudy*)
   - Energy: `2.5` (EEVEE Next) / `3.0` (Cycles)
   - Angle: `2.0°` (bayangan lembut natural)
   - Rotation: `X: 60°, Y: 0°, Z: -40°` (diselaraskan dengan arah cahaya utama HDRI).

## 3. Render Settings & Color Grading
- **Resolusi & Frame Rate:** `1920 x 1080` (Full HD 16:9), `24 fps`.
- **Color Management:**
  - View Transform: `AgX`
  - Look: `AgX - Medium High Contrast`
  - Exposure: `0.10` | Gamma: `1.0`
- **Compositor (Warm Afternoon LookDev):**
  - `Render Layers` -> `Color Balance (Lift/Gamma/Gain)`:
    - **Lift (Shadows):** `(0.98, 0.99, 1.02)` (kedalaman bayangan natural)
    - **Gamma (Midtones):** `(1.02, 1.00, 0.97)` (hangat lembut)
    - **Gain (Highlights):** `(1.04, 1.01, 0.95)` (highlight cerah hangat)
  - `Glare` (`Fog Glow`, `Threshold: 1.5`, `Mix: -0.8`) -> `Composite` (memberi kilau halus pada lampu indikator palang dan bodi mobil).