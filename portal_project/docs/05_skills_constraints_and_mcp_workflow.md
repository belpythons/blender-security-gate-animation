# 05. Skill, Batasan Teknis & Alur Kerja MCP (Blender 3.6.23)

Dokumen ini merangkum kompetensi yang dibutuhkan, batasan teknis lingkungan **Blender 3.6.23.0 + MCP (`mcp-for-blender` v2.5.0)**, serta protokol kerja agar eksekusi efisien dan bebas error.

---

## 1. Skill & Pembagian Peran
Meskipun eksekusi teknis dilakukan melalui Antigravity + Blender MCP, peran manusia tetap krusial sebagai pengarah dan validator:

* **Prompt & Technical Directing (3D Modeler / Animator):** Memecah perintah menjadi modul kecil, memverifikasi hasil visual melalui tool `look`, serta mengoreksi koordinat jika terjadi *clipping*.
* **Quality Assurance & Unit Testing:** Memeriksa integritas file `.blend` checkpoint, memastikan export `.fbx` terbaca utuh di Unity (skala, tekstur, animasi), dan mengecek sinkronisasi frame.
* **Audio & Compositing (Sound Assistor):** Men-generate `bgm_santai.mp3` dan `sfx_portal_full.mp3`, lalu memverifikasi keseimbangan volume saat digabungkan ke `portal_final.mp4`.

---

## 2. Batasan Teknis Wajib Dipatuhi

| Batasan | Penyebab | Aturan / Solusi Wajib |
| :--- | :--- | :--- |
| **Versi API Blender 3.6 LTS** | Blender 4.x mengubah nama socket `Principled BSDF` dan engine `EEVEE_NEXT`. | Wajib gunakan API Blender 3.6 (`Specular`, `Emission`, `Clearcoat`, `BLENDER_EEVEE`). Selalu buka Blender lewat `launch_blender_3.6.23.bat`. |
| **Mode GUI vs Headless** | Addon MCP berjalan di event loop UI (`bpy.app.timers`). | Untuk perintah MCP interaktif, Blender **wajib mode GUI**. Mode headless (`-b`) hanya untuk render CLI di akhir. |
| **Timeout MCP (180 Detik)** | Render 384 frame lewat `execute_blender_code` akan memutus koneksi MCP. | **Dilarang** render animasi penuh lewat MCP. Render final wajib lewat terminal Windows (CLI). |
| **Deformasi Organik via Kode** | *Weight painting* & *facial rig* murni lewat Python sangat rawan rusak. | Gunakan karakter *Stylized Segmented Low-Poly* dengan *Bone Parenting* kaku dan kaca mobil gelap tanpa pengemudi. |
| **Aturan 100% Dari Nol** | Tidak boleh memakai aset 3D, HDRI, atau gambar eksternal. | Semua shader memakai `Principled BSDF`, langit memakai `ShaderNodeTexSky (NISHITA)`, dan pola grafis dibuat via `bpy.data.images.new`. |

---

## 3. Alur Eksekusi Bertahap (6 Checkpoint)

Jangan pernah menggabungkan semua tahap dalam satu prompt. Jalankan berurutan dan selalu panggil tool `look` sebelum lanjut ke tahap berikutnya:

1. **Tahap 1 — Setup, Material & Lighting:** Bersihkan scene, set 24 fps (1–384), buat Material Library, generate 2 tekstur PNG prosedural, atur Nishita Sky + Sun Light → Simpan `01_env_materials.blend`.
2. **Tahap 2 — Environment & Portal:** Bangun jalan + belokan, trotoar, marka STOP, pos jaga, pagar, vegetasi, dan palang (Origin di pangkal kanan) → Cek `look(mode="angles")` → Simpan `01_env_materials.blend`.
3. **Tahap 3 — Mobil Sedan Low-Poly:** Bangun mobil di `(0, 3.8, 0)` dengan hierarki `Car_Root`, pintu `+X` berengsel pilar A, dan 4 roda terpisah → Cek `look` close-up → Simpan `02_car_rigged.blend`.
4. **Tahap 4 — Satpam Segmented Low-Poly:** Bangun segmen tubuh + `Guard_Rig` (17 tulang) dengan *Bone Parenting* di `(2.5, 0.2, 0)` → Cek `look` close-up → Simpan `03_guard_rigged.blend`.
5. **Tahap 5 — Animasi 384 Frame & 6 Kamera:** Pasang keyframe 6 tahap, bind 6 kamera ke Timeline Markers (`1, 73, 145, 217, 277, 325`) → Cek `look(mode="frames")` pada `[30, 125, 175, 255, 300, 360]` → Simpan `portal_animation_master.blend`.
6. **Tahap 6 — Export FBX & Render Final CLI:**
   * Export FBX via MCP (`path_mode='COPY'`, `embed_textures=True`, `bake_anim=True`, `add_leaf_bones=False`).
   * Render MP4 via Command Prompt / PowerShell di `d:\gim\blender\`:
     ```bat
     .\.blender_setup\blender-3.6.23-windows-x64\blender.exe -b .\portal_project\blends\portal_animation_master.blend -o .\portal_project\render\portal_visual_only.mp4 -F FFMPEG -a
     ```
   * Gabungkan `portal_visual_only.mp4` + `bgm_santai.mp3` + `sfx_portal_full.mp3` di Blender VSE menjadi `portal_final.mp4`.