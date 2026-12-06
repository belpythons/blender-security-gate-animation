# 02. Deskripsi Modeling, Koordinat & Rigging

Dokumen ini menjadi *blueprint* geometri, skala meter nyata, posisi koordinat, dan struktur rig untuk seluruh aset 3D yang dibangun dari nol di Blender 3.6.23.

---

## 1. Sistem Koordinat & Skala Global (1 Unit = 1 Meter)

Semua script modeling dan animasi **wajib** mengacu pada sistem sumbu berikut agar tidak terjadi tabrakan (*clipping*) antar objek:

* **Sumbu Jalan (`Y`):** Jalan lurus membentang dari `Y = +25.0 m` menuju `Y = -14.0 m`. Mobil datang dari `+Y` melaju ke arah `-Y`.
* **Jalur Belok Keluar (`+X`):** Setelah melewati portal (`Y = -3.5 m`), jalan melengkung halus ke arah `+X` menuju `X = +12.0 m, Y = -10.0 m`.
* **Garis Portal (`Y = +0.5 m`):** Boks motor palang berada di sisi kanan jalur (`X = +2.1 m, Y = +0.5 m`), tiang penyangga di sisi kiri (`X = -2.1 m, Y = +0.5 m`).
* **Garis Berhenti (`Y = +1.8 m`):** Marka `STOP` diletakkan di `Y = +1.8 m`. Mobil berhenti dengan titik pusat di `X = 0.0 m, Y = +3.8 m` (moncong mobil berhenti tepat di `Y = +1.8 m`).
* **Pos Jaga (`X = +3.6 m, Y = 0.0 m`):** Berdiri di atas pulau trotoar tengah, dengan pintu posko menghadap ke `-X` (langsung ke jalur mobil).

---

## 2. Breakdown Aset Environment (`Env_Jalan` & `Env_PosPortal`)

Target total poligon lingkungan: **~1.200 – 1.800 tris**.

| Aset | Dimensi (P × L × T) | Detail Geometri Low-Poly | Catatan Pivot / Animasi |
| :--- | :--- | :--- | :--- |
| **Jalan Aspal & Belokan** | Lebar `4.2 m`, Tebal `0.05 m` | Bidang jalan lurus + segmen kurva belok ke `+X`, lengkap dengan plane tipis marka `STOP`. | Statis |
| **Trotoar & Pulau Posko** | Tinggi `0.15 m` | Bevel tepi halus di kiri jalan dan pulau lonjong di tengah untuk dudukan pos jaga. | Statis |
| **Pos Jaga Modular** | `2.8 m × 1.8 m × 2.5 m` | Dinding krem berujung melengkung, lis bawah & atap hijau tua, kaca jendela depan melengkung, pintu menghadap `-X`. | Statis |
| **Boks & Palang Portal** | Boks `0.4 × 0.4 × 1.0 m`, Palang `4.0 m` | Boks motor krem, lampu indikator (`Barrier_Light`) menempel di boks, batang silinder/kotak palang (`Barrier_Arm`). | **Wajib:** Origin `Barrier_Arm` di pangkal kanan `(2.1, 0.5, 0.9)` untuk rotasi sumbu `Y` (`0° → 80°`). |
| **Pagar Besi Modular** | Tinggi `1.3 m` | Tiang vertikal berulang di kiri dan kanan area portal. | Statis |
| **Vegetasi & Latar** | Pohon `~3.2 m`, Semak `~0.8 m` | Pohon low-poly (batang silinder + tajuk icosphere), semak bergerombol, dan blok bangunan latar sederhana. | Statis |

---

## 3. Breakdown Aset Mobil Sedan (`Asset_Mobil`)

Target poligon: **~1.200 – 1.500 tris**. Dimensi: Panjang `4.0 m`, Lebar `1.7 m`, Tinggi `1.4 m`.

### Hierarki Rigging (Empty-Based, Stabil & Siap FBX)
* `Car_Root` *(Empty di `Z = 0.0`, pusat mobil — mengontrol translasi & rotasi belok mobil)*
  * `Car_Body` *(Bodi sedan krem, bumper, lampu depan/belakang, grille, spion, kaca depan/belakang/kiri gelap tinted, serta siluet kursi & setir sederhana di dalam)*
  * `Car_Door_RightSide` *(Pintu depan sisi `+X` yang menghadap posko, lengkap dengan kaca gelapnya. **Origin wajib tepat di engsel pilar A** agar rotasi lokal `Z` sebesar `+55°` membuka pintu keluar dengan rapi)*
  * `Steer_FL` & `Steer_FR` *(Empty di pusat roda depan untuk rotasi belok sumbu `Z`)*
    * `Wheel_FL` & `Wheel_FR` *(Mesh ban + velg, Origin di pusat ban untuk rotasi gelinding sumbu `X`)*
  * `Wheel_RL` & `Wheel_RR` *(Mesh ban + velg belakang, Origin di pusat ban untuk rotasi gelinding sumbu `X`)*

---

## 4. Breakdown Karakter Satpam (`Asset_Satpam`)

Target poligon: **~1.000 – 1.500 tris**. Tinggi karakter: **`1.72 m`**.

### Pendekatan *Stylized Segmented Low-Poly*
Untuk menghindari kegagalan *weight painting* saat dibuat lewat kode Python MCP, karakter dibangun dari segmen tubuh terpisah yang rapi, lalu di-parent langsung ke tulang (`BONE` parenting).

* **Bagian Mesh:**
  * Kepala, leher, mata/alis sederhana, topi pet hijau tua + lencana emas.
  * Torso (kemeja krem, kerah, dasi hijau tua, saku dada), panggul, sabuk kulit + gesper emas + radio HT kecil di pinggang.
  * Lengan atas (L/R), lengan bawah (L/R), tangan (L/R).
  * Paha celana hijau (L/R), betis celana hijau (L/R), sepatu bot kulit gelap (L/R).
* **Struktur Armature (`Guard_Rig` — 17 Tulang):**
  * `Root` → `Pelvis` → `Spine` → `Chest` → `Head`
  * `Chest` → `UpperArm.L/R` → `LowerArm.L/R` → `Hand.L/R`
  * `Pelvis` → `Thigh.L/R` → `Shin.L/R` → `Foot.L/R`

---

## 5. Manajemen Outliner (Collection)
Agar scene mudah dikelola dan di-export:
* `Env_Jalan`
* `Env_PosPortal`
* `Asset_Mobil`
* `Asset_Satpam`
* `Cameras`
* `Lights`