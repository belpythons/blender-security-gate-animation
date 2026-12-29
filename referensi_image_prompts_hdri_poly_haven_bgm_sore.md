# 09. Checklist Root Directory, Referensi Image Prompts, HDRI Lokal & Audio

## 1. Checklist Lengkap File di Root Directory (Siap Eksekusi Antigravity)
Pastikan seluruh file spesifikasi, referensi, HDRI lokal, serta video intro & ending berada di **root directory** workspace sebelum menjalankan Antigravity:

### A. Dokumen Spesifikasi (Markdown — Root)
- `01_obj_satpam.md`
- `02_obj_mobil_sedan.md`
- `03_obj_palang_portal.md`
- `04_obj_pos_jaga.md`
- `05_obj_jalan_trotoar.md`
- `06_obj_pagar_vegetasi_bg.md`
- `07_environment_dan_lighting.md`
- `08_breakdown_per_shot.md`
- `09_referensi_image_hdri_audio.md` *(file ini)*
- `prompt_eksekusi_antigravity.md`

### B. Aset Media & HDRI Lokal (Root — Dipisah dari NotebookLM)
- **HDRI Lokal:** `kloofendal_48d_partly_cloudy_puresky_4k.hdr` *(atau file `.hdr` Kloofendal yang sudah kamu simpan di root)*
- **Video Intro:** `intro_stitek.mp4` *(rename file video intro 5 detik menjadi nama yang jelas seperti `intro_stitek.mp4` di root agar mudah dikenali Antigravity)*
- **Video Ending:** `ending_ustb.mp4` *(rename file video ending 8 detik menjadi nama yang jelas seperti `ending_ustb.mp4` di root agar mudah dikenali Antigravity)*
- **Folder Referensi Gambar (Opsional):** `refs/`
- **Audio / SFX (Opsional):** Procedural Audio / Custom SFX di `assets/audio/` atau di-generate secara prosedural via Python jika belum ada file `.wav/.mp3`.

---

## 2. Informasi HDRI Aktif (Lokal — Poly Haven CC0)
- **Nama Aset:** `Kloofendal 48d Partly Cloudy (Pure Sky)`
- **Lisensi:** CC0 (Public Domain — Poly Haven)
- **Status:** Sudah tersedia secara lokal di root directory (Antigravity langsung memuat file `.hdr` lokal tanpa download ulang).

---

## 3. Prompt Generate Image Referensi (Opsional — jika ingin membuat gambar referensi tambahan ke folder `refs/`)

### Gambar 1 — Karakter Satpam (`refs/ref_satpam.png`)
> `3D stylized character turnaround sheet of a friendly Indonesian male security guard in T-pose (front view, side view, back view) plus a small inset showing him doing a neat right-hand salute. Wearing a clean cream long-sleeve uniform shirt with dark forest green tie and shoulder epaulets, dark green trousers, dark brown boots, dark green peaked cap with gold trim and badge, gold chest badge, and brown belt with a small black walkie-talkie radio. Clean Pixar-inspired low-mid poly Blender 3D aesthetic, smooth matte clay-like PBR materials, neutral studio lighting on a light gray grid background, sharp details, orthographic view, 4k.`

### Gambar 2 — Mobil Sedan Krem + Pengemudi (`refs/ref_mobil.png`)
> `3D stylized compact sedan car model reference sheet in soft warm cream paint color, rounded friendly proportions, clean Blender 3D render style. Show 3/4 front perspective view, front view, side view with driver door slightly open, and top view. Features clear tinted glass windows, simple dark interior with seats and steering wheel, a stylized low-poly driver silhouette sitting inside holding the steering wheel, dark gray bumpers, silver metallic wheel rims with matte black tires. Clean studio lighting on light neutral background, stylized animated short film asset style, 4k.`

### Gambar 3 — Palang Portal Otomatis (`refs/ref_palang_portal.png`)
> `3D stylized modular automatic boom barrier gate asset sheet for Blender. Showing two states side by side: closed horizontal barrier with glowing red round indicator light, and open 90-degree vertical barrier with glowing bright green indicator light. Cream stone-colored rectangular base pillar with beveled edges, long white and red striped barrier arm, and a small matching rest post on the opposite end. Clean stylized 3D PBR materials, soft studio lighting, light gray background, isometric 3/4 view, 4k.`

### Gambar 4 — Pos Jaga / Kios Modular (`refs/ref_pos_jaga.png`)
> `3D stylized modern security guard booth kiosk asset, 3/4 isometric view. Rounded capsule-shaped architecture with thick dark forest green curved roof and matching green base trim, warm cream plaster walls, wide curved transparent glass windows with dark green frames, and a side door with glass panel. Simple desk and chair silhouette visible inside through the glass. Clean Blender 3D stylized aesthetic, smooth PBR shaders, neutral light background, 4k.`

---

## 4. Audio & SFX (Procedural Audio / Custom SFX)
Sesuai daftar **TOOLS & ASSETS** pada credit:
- Jika file audio custom belum tersedia di `assets/audio/`, Antigravity dapat membuatkan **Procedural Audio / Custom SFX** (menggunakan Python `wave`/`numpy` untuk efek bunyi mesin sedan lembut, rem, pintu mobil, *beep* + motor palang portal naik, dan *ambience* angin lembut) lalu menyinkronkannya pada timeline VSE di bagian Animasi 3D (Shot 1–6) tanpa mengganggu audio asli pada Video Intro dan Video Ending.