# 01. Target & Gambaran Umum Proyek — Animasi Portal

Dokumen ini mengunci visi, spesifikasi teknis utama, struktur folder, serta daftar *deliverable* proyek **Animasi Portal** (Projek UAS Matkul VA) yang dikerjakan penuh melalui **Antigravity + Blender 3.6.23.0 MCP**.

---

## 1. Tujuan & Konsep Utama
Membuat animasi 3D *low-poly stylized* berdurasi **16 detik** yang menampilkan momen inspeksi mobil sedan di sebuah portal gerbang oleh satpam penjaga dalam suasana sore yang hangat dan santai.

### Alur Cerita Terkunci (Sesuai Prompt)
1. **Kedatangan:** Mobil sedan krem melaju mendekati portal gerbang dan berhenti di depan palang tertutup (lampu merah).
2. **Salam:** Satpam muncul dari pos jaga, menghampiri sisi mobil, dan memberikan salam/hormat kepada pengemudi.
3. **Inspeksi:** Satpam membuka pintu depan mobil (kaca gelap, tanpa model pengemudi), memeriksa singkat, lalu menutup pintu kembali.
4. **Pembukaan Portal:** Satpam menuju boks palang, membuka palang gerbang (lampu berubah merah ke hijau), dan mempersilakan mobil lewat sebagai tanda inspeksi selesai.
5. **Keberangkatan:** Mobil melaju melewati portal lalu berbelok menjauh keluar dari frame, meninggalkan satpam dan pos jaga di latar belakang.

---

## 2. Spesifikasi Teknis Terkunci

| Parameter | Nilai Terkunci |
| :--- | :--- |
| **Durasi Total** | 16 detik |
| **Frame Rate** | 24 fps (`Frame 1` s.d. `Frame 384`) |
| **Resolusi Final** | `1920 x 1080` px (Aspek Rasio 16:9) |
| **Resolusi Preview** | `960 x 540` px (untuk uji coba cepat) |
| **Render Engine** | `BLENDER_EEVEE` (Blender 3.6.23.0 LTS) |
| **Gaya Visual** | Low-Poly Stylized, warna hangat & bersih sesuai palet referensi |
| **Aturan Aset** | 100% dibuat dari nol via Python (`bpy`) tanpa mengimpor model/HDRI/tekstur eksternal |

---

## 3. Daftar Deliverable Wajib

| Deliverable | Nama File | Keterangan |
| :--- | :--- | :--- |
| **File Master 3D** | `portal_animation_master.blend` | Berisi seluruh scene, rig, material prosedural, 6 kamera, dan animasi 384 frame. |
| **Aset Ekspor Unity** | `portal_assets.fbx` + folder `textures/` | Model, rig, tekstur ter-embed/terpisah, dan animasi hasil *bake* siap pakai di Unity. |
| **Video Final** | `portal_final.mp4` | Video 16 detik 1080p (H.264) lengkap dengan BGM dan SFX. |
| **Video Tanpa Audio** | `portal_visual_only.mp4` | Video hasil render mentah sebelum penggabungan audio di VSE. |
| **Audio BGM Terpisah** | `bgm_santai.mp3` | Musik latar santai nuansa *lo-fi acoustic* sore (generatif Gemini). |
| **Audio SFX Terpisah** | `sfx_portal_full.mp3` | Efek suara sinkron 16 detik (mesin mobil, langkah kaki, pintu, palang). |

---

## 4. Struktur Direktori Workspace

Seluruh file proyek disimpan di dalam `d:\gim\blender\portal_project\` agar tidak bercampur dengan instalasi portable Blender:

```text
d:\gim\blender\portal_project\
├── docs\
│   ├── 01_target_and_overview.md
│   ├── 02_modeling_and_rigging.md
│   ├── 03_lighting_materials_ambient.md
│   ├── 04_frame_by_frame_and_audio.md
│   └── 05_skills_constraints_and_mcp_workflow.md
├── blends\
│   ├── 01_env_materials.blend
│   ├── 02_car_rigged.blend
│   ├── 03_guard_rigged.blend
│   └── portal_animation_master.blend
├── exports\
│   ├── portal_assets.fbx
│   └── textures\
│       ├── road_stop_mark.png
│       └── barrier_stripes.png
├── audio\
│   ├── bgm_santai.mp3
│   └── sfx_portal_full.mp3
├── render\
│   ├── portal_visual_only.mp4
│   └── portal_final.mp4
└── scripts\
    └── (arsip script bpy per tahap)
```