# 04. Breakdown Target per Frame, Kamera & Audio Cue Sheet

Durasi total terkunci pada **16 detik @ 24 fps = 384 frame**. Perpindahan 6 kamera dilakukan otomatis di dalam satu scene Blender menggunakan **Timeline Markers** (`bind_camera_to_marker`).

---

## 1. Timeline Animasi & Multi-Camera (Frame 1 – 384)

| Segmen & Waktu | Rentang Frame | Kamera & Marker | Aksi Mobil (`Car_Root`) | Aksi Satpam (`Guard_Rig`) | Aksi Portal (`Barrier`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Mobil Datang & Berhenti** *(0.0 – 3.0 dtk)* | `1 – 72` | **Cam_01** *(Marker `F1`)* Wide Shot depan portal menghadap `+Y`. | Melaju lurus dari `Y = +18.0 m` ke `Y = +3.8 m`. Keempat roda berputar sesuai jarak. Kurva *Ease Out* berhenti tepat di `Frame 72`. | Berdiri siaga di samping pintu pos jaga (`X = +2.5, Y = +0.2`). | Palang tertutup (`0°`). Lampu `Barrier_Light` menyala **Merah**. |
| **2. Satpam Muncul & Salam** *(3.0 – 6.0 dtk)* | `73 – 144` | **Cam_02** *(Marker `F73`)* Medium Shot sisi kanan mobil & pos jaga. | Diam di garis `STOP`. | Berjalan dari `(2.5, 0.2)` ke `(1.35, 3.6)` dengan *walk cycle* (`F73–F110`), berputar menghadap `-X`, lalu mengangkat tangan kanan melakukan **salam/hormat** (`F112–F144`). | Tetap tertutup, lampu **Merah**. |
| **3. Inspeksi Buka Pintu** *(6.0 – 9.0 dtk)* | `145 – 216` | **Cam_03** *(Marker `F145`)* Medium Close-Up interaksi pintu sisi `+X`. | Pintu `Car_Door_RightSide` terbuka `0° → +55°` (`F158–F178`), tahan terbuka (`F178–F194`), lalu menutup `+55° → 0°` (`F195–F216`). | Menurunkan hormat, menjulurkan tangan ke gagang pintu (`F145–F158`), sedikit menundukkan kepala mengecek kabin gelap (`F178–F194`), lalu mendorong pintu tutup. | Tetap tertutup, lampu **Merah**. |
| **4. Buka Palang & Persilakan** *(9.0 – 11.5 dtk)* | `217 – 276` | **Cam_04** *(Marker `F217`)* Medium Shot boks palang & satpam. | Diam menunggu palang naik. | Mundur ke dekat boks palang (`X = +1.9, Y = +1.4`, `F217–F238`), menyentuh boks (`F240`), lalu mengayunkan tangan mempersilakan jalan & sikap hormat akhir (`F255–F276`). | Di `F240` lampu berubah **Merah → Hijau**. Palang naik `0° → 80°` (`F240–F264`). |
| **5. Mobil Melewati Portal** *(11.5 – 13.5 dtk)* | `277 – 324` | **Cam_05** *(Marker `F277`)* Wide Shot 3/4 dari sisi dalam portal. | Berakselerasi halus (*Ease In*) dari `Y = +3.8 m` melewati bawah palang ke `Y = -3.0 m`. Roda berputar kembali. | Tetap berdiri rapi memberi hormat di sebelah pos jaga. | Palang terbuka penuh (`80°`), lampu **Hijau**. |
| **6. Belok Menjauh dari Frame** *(13.5 – 16.0 dtk)* | `325 – 384` | **Cam_06** *(Marker `F325`)* Wide Establishing jalur belok keluar. | Berbelok mulus mengikuti kurva jalan dari `(0, -3.0)` ke `(11.0, -9.5)` hingga keluar sisi frame. Roda depan berbelok sesuai kurva. | Terlihat mengecil di latar belakang bersama pos jaga. | Palang mulai turun perlahan `80° → 0°` di `F360–F384`. |

---

## 2. Prompt Audio Generatif Gemini (File Terpisah)

### A. Prompt BGM Santai (`bgm_santai.mp3`)
> "Create an instrumental background music track, 16 to 20 seconds long, with a relaxed, cheerful, cozy slice-of-life lo-fi acoustic vibe suitable for a cute 3D low-poly stylized animation of a friendly neighborhood security gate in warm late afternoon sunlight. Use warm electric piano chords, gentle acoustic guitar plucks, soft brushed snare groove, and a light bouncy bassline around 95 BPM. Clean mix, no vocals, smooth gentle fade-out at the end."

### B. Cue Sheet SFX Sinkron (`sfx_portal_full.mp3`)
Gunakan acuan waktu berikut saat menyusun atau men-generate SFX terpisah:
* **`0.0 – 3.0 dtk` (`F1–F72`):** Mesin mobil sedan lembut mendekat + suara ban berhenti halus di `2.8 dtk`.
* **`3.0 – 5.8 dtk` (`F73–F144`):** 5–6 langkah sepatu bot ritmis di aspal (`3.0–4.6 dtk`) + gesekan kain halus saat gestur hormat.
* **`6.0 – 9.0 dtk` (`F145–F216`):** Klik gagang & engsel pintu mobil terbuka (`6.6 dtk`), ambient sore/burung lembut (`7.4–8.1 dtk`), lalu suara pintu ditutup lembut (`8.8 dtk`).
* **`9.0 – 11.5 dtk` (`F217–F276`):** Bunyi *beep* ramah (`10.0 dtk`) + dengung motor listrik pendek saat palang naik (`10.0–11.0 dtk`).
* **`11.5 – 16.0 dtk` (`F277–F384`):** Akselerasi mesin mobil halus melewati portal lalu *fade out* menjauh ke kanan.

### C. Penggabungan Akhir (Blender VSE)
Di akhir proyek, gabungkan `portal_visual_only.mp4` + `bgm_santai.mp3` (volume `0.35`) + `sfx_portal_full.mp3` (volume `0.85`) melalui *Video Sequence Editor* Blender untuk menghasilkan `portal_final.mp4` tanpa menghapus file audio terpisahnya.