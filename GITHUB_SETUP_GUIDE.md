# Panduan Setup Profil GitHub (SEO & Reach-Out)

Seluruh aset dan kode profil sudah siap di folder `PandhuPrayogo/`. Ikuti 4 langkah singkat ini agar profil `https://github.com/PandhuPrayogo` tampil interaktif, mudah ditemukan rekruter, dan otomatis terbarui setiap hari.

## 1. Upload Foto Profil Designer Baru
1. Buka `https://github.com/settings/profile`.
2. Klik **Edit** pada foto profil, lalu upload file `assets/avatar_github.png`.
3. Posisi wajah dan bahu sudah dikalibrasi khusus untuk bingkai lingkaran GitHub (mode gelap dan terang).

## 2. Isi Sidebar GitHub untuk SEO & Reach-Out Cepat
Salin persis data berikut ke `https://github.com/settings/profile` (mengikuti pola `gedearyarp` dan `cassidoo` agar mudah muncul di pencarian rekruter):

- **Name:** `Muhammad Pandhu Prayogo`
- **Bio (134 karakter, ramah SEO engineering):**
  `Informatics @ UM (3.87 GPA) | Building Python AI Agents, Read-Only SQL Assistants & Data Pipelines | Open to Remote Internships`
- **Company:** `Universitas Negeri Malang`
- **Location:** `Malang, Indonesia (Open to Remote)`
- **Public Email:** `mpandhuprayogo@gmail.com`
- **Website:** `https://www.linkedin.com/in/muhammadpandhuprayogo/`
- **Social Accounts:**
  - `https://www.linkedin.com/in/muhammadpandhuprayogo/`

## 3. Push Repositori Profil & Aktifkan Bento-Wrapped Otomatis
1. Buat repositori publik baru di GitHub dengan nama persis sama seperti username Anda: **`PandhuPrayogo`** (kosongkan tanpa README bawaan).
2. Jalankan perintah berikut dari dalam folder `PandhuPrayogo/`:
   ```bash
   git init
   git add .
   git commit -m "feat: add designer hero card and automated GitHub Wrapped bento"
   git branch -M main
   git remote add origin https://github.com/PandhuPrayogo/PandhuPrayogo.git
   git push -u origin main
   ```
3. Buka tab **Actions** di repositori `PandhuPrayogo/PandhuPrayogo`, pilih **Update GitHub Wrapped Bento SVG**, lalu klik **Run workflow**.
4. Dalam ~20 detik, kartu `assets/wrapped_bento.svg` akan terisi otomatis dengan angka kontribusi, *longest streak*, *best month*, *best day*, *stars*, dan *top languages* asli dari akun GitHub Anda, lalu terbarui setiap malam otomatis.

## 4. Pin Repositori Unggulan (Pola `sindresorhus`)
Klik **Customize your pins** di halaman profil Anda dan pin 3 repositori terkuat:
1. `Tally` (deskripsi singkat: `Python data cleaning pipeline & read-only AI SQL assistant with Pydantic guardrails`)
2. `socmed-buddy` (deskripsi singkat: `Automated multi-platform trend & engagement collector (YouTube, TikTok, Instagram)`)
3. Repositori AI/Engineering terbaik ke-3 Anda (misalnya `hf-gaia-agent` atau `retailops-sql-copilot`).
