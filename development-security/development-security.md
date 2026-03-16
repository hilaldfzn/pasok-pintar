# AI Development Security Best Practices

---

## 1. Don't Leave CORS Wide Open

* **The Problem:** AI sering kali mengatur CORS ke `*` (mengizinkan semua domain). Hacker dapat memanggil API Anda dari situs berbahaya mereka.
* **The Fix:** Beritahu AI: "Konfigurasikan CORS untuk hanya mengizinkan permintaan dari domain produksi saya: `myapp.com`"
* **Why it matters:** CORS terbuka = Siapa pun dapat mencuri data pengguna Anda melalui browser mereka.

---

## 2. Validate Your Redirects

* **The Problem:** Jika halaman login Anda memiliki `?redirect=/dashboard`, penyerang dapat mengubahnya menjadi `?redirect=evil.com/phishing`.
* **The Fix:** Minta AI: "Pastikan semua URL redirect divalidasi berdasarkan allowlist sebelum mengalihkan pengguna."
* **Why it matters:** Open redirect adalah cara nomor satu pengguna terkena phishing setelah melakukan login.

---

## 3. Lock Down Your Storage

* **The Problem:** Saat Anda membuat kode unggah file (vibe code), AI sering kali membuat seluruh *bucket* menjadi publik secara default.
* **The Fix:** Di Supabase Storage, atur kebijakan RLS. Prompt: "Buat kebijakan penyimpanan sehingga pengguna hanya dapat mengakses file yang mereka unggah."
* **Why it matters:** Satu *bucket* publik = Semua file pengguna terekspos ke pencarian Google.

---

## 4. Remove Debug Statements

* **The Problem:** AI senang menambahkan `console.log(userData)` untuk membantu Anda melakukan debug. Data tersebut muncul di konsol browser produksi.
* **The Fix:** Sebelum melakukan deploy, jalankan perintah: "Hapus semua pernyataan console.log dan ganti dengan logging error yang tepat."
* **Why it matters:** Data sensitif di konsol = Siapa pun yang memiliki DevTools dapat melihatnya.

---

## 5. Always Verify Webhooks

* **The Problem:** Jika Anda menerima webhook Stripe/pembayaran, siapa pun dapat mengirimkan data palsu (POST) ke endpoint tersebut.
* **The Fix:** Katakan secara eksplisit kepada AI: "Verifikasi tanda tangan (signature) webhook menggunakan SDK Stripe sebelum memproses data pembayaran apa pun."
* **Why it matters:** Webhook yang tidak diverifikasi = Pesan "pembayaran berhasil" palsu.

---

## 6. Check Permissions Server-Side

* **The Problem:** Menyembunyikan tombol "Hapus Semua" di UI tidak menghentikan seseorang untuk memanggil API secara langsung.
* **The Fix:** Setiap rute yang diproteksi membutuhkan: "Periksa apakah `user.role === 'admin'` di sisi server sebelum mengeksekusi."
* **Why it matters:** Keamanan UI = Tidak ada keamanan. Siapa pun dapat memanggil API Anda menggunakan `curl`.

---

## 7. Update Your Dependencies

* **The Problem:** AI mungkin membuat kerangka kode (scaffold) dengan paket dari tahun 2022. Versi lama = Eksploitasi yang sudah diketahui.
* **The Fix:** Setelah membangun, jalankan `npm audit fix` dan tanya AI: "Apakah ada perubahan besar (breaking changes) pada versi terbaru yang harus saya ketahui?"
* **Why it matters:** 80% pelanggaran keamanan mengeksploitasi kerentanan yang sudah diketahui pada paket lama.

---

## 8. Add Rate Limit Reset Requests

* **The Problem:** Penyerang membanjiri endpoint "lupa kata sandi" untuk membombardir email seseorang atau menebak token.
* **The Fix:** "Tambahkan rate limiting pada rute reset kata sandi: maksimal 3 permintaan per email per jam."
* **Why it matters:** Reset tanpa batas = Email bombing dan brute-forcing token.

---

## 9. Never Show Raw Errors

* **The Problem:** Saat terjadi kesalahan, AI sering mengembalikan *stack trace* lengkap kepada pengguna. Ini memberitahu hacker tentang struktur file Anda.
* **The Fix:** Prompt: "Tangkap semua error dan kembalikan pesan generik kepada pengguna. Catat (log) error detail hanya di sisi server."
* **Why it matters:** Stack trace mengungkapkan tumpukan teknologi (tech stack) dan jalur file Anda kepada penyerang.

---

## 10. Set Session Expiration

* **The Problem:** Autentikasi default dari AI sering kali membiarkan pengguna tetap masuk selamanya. Cookie yang dicuri = Akses permanen.
* **The Fix:** Beritahu AI: "Atur kedaluwarsa JWT menjadi 7 hari dan terapkan rotasi refresh token."
* **Why it matters:** Sesi permanen = Satu cookie yang dicuri berarti akses selamanya.
