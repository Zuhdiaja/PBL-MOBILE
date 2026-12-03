# LinkGuard Mobile

Aplikasi pemeriksa tautan berbasis Flutter. Sesi, pemindaian, riwayat, statistik tujuh hari WIB, dan koreksi laporan terhubung ke API LinkGuard. Prediksi dijalankan oleh model aktif pada backend. Notifikasi di dalam aplikasi membaca status laporan dari API. Pengiriman push Android membutuhkan worker Firebase pada deployment web.

## Halaman

- Onboarding satu kali per instalasi, masuk, dan daftar
- Beranda, pindai hingga lima URL, kamera QR, dan Bagikan ke LinkGuard
- Hasil pindai, detail skor margin, koreksi, dan riwayat berpaginasi
- Statistik tujuh hari, profil, status laporan, notifikasi, dan pengaturan

## Menjalankan

Jalankan backend Docker sesuai [panduan web](../Web/README.md). Gunakan Flutter 3.50.1 dan Android SDK API 37. Jalankan `flutter pub get`, lalu pilih perintah sesuai platform di bawah.

Build debug memakai `flutter build apk --debug`. Untuk menandatangani build release, isi `LINKGUARD_KEYSTORE`, `LINKGUARD_STORE_PASSWORD`, `LINKGUARD_KEY_ALIAS`, dan `LINKGUARD_KEY_PASSWORD` dari secret CI atau shell lokal sebelum menjalankan build release.

### Client ID OAuth proyek ini

Nilai berikut bukan rahasia dan sengaja ditulis di sini supaya perintah bisa
disalin langsung. Yang rahasia adalah *client secret* di Google Cloud Console;
jangan pernah menyalinnya ke repository atau chat.

| Jenis | Client ID |
| --- | --- |
| Web application | `855765000526-dcagltlb62fkdpqv0bkhhceu8a57ssps.apps.googleusercontent.com` |
| Android (`com.linkguard.indonesiacemas`) | `855765000526-ddnjpq4vi0pd97a6qfs3jvk42essmpu.apps.googleusercontent.com` |
| Android lama (`com.example.pbl_semester5`) | `855765000526-ghe5ee2om1llevphi01hcik8pg9ttriv.apps.googleusercontent.com` |

Client Android dicocokkan Google lewat package name
`com.linkguard.indonesiacemas` dan SHA-1 debug keystore mesin yang menjalankan
aplikasi, jadi client Android tidak pernah ditulis di perintah; yang selalu
dipakai di perintah adalah client **Web** (sebagai `serverClientId` agar Google
mengeluarkan ID token).

Setiap anggota tim menandatangani build debug dengan keystore laptopnya sendiri,
jadi SHA-1 tiap mesin harus didaftarkan pada client Android yang sama atau dibuat
client terpisah. SHA-1 debug keystore yang sudah terdaftar:
`96:23:BE:40:5F:5A:AD:4F:FA:AA:43:63:EC:96:38:33:CE:5C:97:82`. Client Android
lama dibiarkan aktif sampai semua build pindah ke package baru. Untuk build
release, daftarkan juga SHA-1 keystore release yang dipakai CI.

Client ID Android yang baru juga perlu ditambahkan ke `GOOGLE_MOBILE_CLIENT_IDS`
pada `App/Web/.env` agar `aud` token Google diterima API.

### Perintah siap salin per platform

Chrome (browser):

```sh
flutter run -d chrome --web-port 8080 --dart-define=GOOGLE_WEB_CLIENT_ID=855765000526-dcagltlb62fkdpqv0bkhhceu8a57ssps.apps.googleusercontent.com
```

Emulator Android:

```sh
flutter run --dart-define=GOOGLE_WEB_CLIENT_ID=855765000526-dcagltlb62fkdpqv0bkhhceu8a57ssps.apps.googleusercontent.com
```

HP fisik Android (ganti `192.168.1.10` dengan IP laptop di jaringan yang sama):

```sh
flutter run --dart-define=API_BASE_URL=http://192.168.1.10:3000 --dart-define=GOOGLE_WEB_CLIENT_ID=855765000526-dcagltlb62fkdpqv0bkhhceu8a57ssps.apps.googleusercontent.com
```

### Kenapa `--dart-define` wajib dan apa akibatnya kalau terlupa

`GOOGLE_WEB_CLIENT_ID` dibaca saat **kompilasi**, bukan saat aplikasi berjalan.
Akibatnya:

- Tanpa define itu, tombol Google dinonaktifkan dan keterangan
  "Login Google belum terhubung." ditampilkan. Ini perilaku sengaja, bukan bug.
- Menekan **R** (hot restart) tidak menambahkan define ke sesi yang sudah
  berjalan. Aplikasi harus dihentikan (`q` atau Ctrl+C) lalu dijalankan ulang
  dengan perintah lengkap.
- Menyalin placeholder seperti `<web-client-id>` apa adanya membuat shell
  menolak perintah karena tanda `<` dibaca sebagai redirect. Salin nilai
  client ID yang utuh dari tabel di atas.

### Catatan per platform

- **Chrome**: alamat harus persis `http://localhost:8080` karena origin itu
  yang terdaftar di `MOBILE_CORS_ORIGINS` pada `App/Web/.env`. Tanpa
  `--web-port 8080`, Flutter memakai port acak dan browser akan membuang
  respons API dengan pesan "Tidak dapat terhubung ke server.". Di Chrome,
  Google mengirim **access token** (bukan ID token) dan API memverifikasinya
  lewat endpoint `tokeninfo` + `userinfo`.
- **Device Mode di DevTools bukan HP sungguhan.** Meniru iPhone/Android di
  DevTools tetap menjalankan Flutter web, sehingga yang berlaku client Web dan
  aturan CORS. Untuk merasakan aplikasi mobile, pakai emulator atau HP fisik.
- **Emulator Android**: alamat API default `http://10.0.2.2:3000` sudah benar;
  Google mengirim ID token.
- **HP fisik Android**: HP dan laptop satu jaringan Wi-Fi, firewall Windows
  mengizinkan port 3000, dan SHA-1 debug keystore laptop harus sama dengan yang
  terdaftar pada OAuth client Android di Google Cloud. Google mengirim ID
  token.

### Arti pesan error dan solusinya

| Pesan di aplikasi | Penyebab | Solusi |
| --- | --- | --- |
| "Login Google belum terhubung." | Define `GOOGLE_WEB_CLIENT_ID` tidak ikut saat kompilasi | Hentikan aplikasi dan jalankan kembali dengan perintah lengkap |
| "Tidak dapat terhubung ke server. Periksa koneksi Anda." | Origin browser tidak terdaftar di CORS, atau stack Docker belum jalan | Pakai `--web-port 8080`, pastikan `docker compose up` aktif |
| "Login Google gagal: popup tertutup tanpa akun" | Popup Google tertutup sebelum selesai, atau akun bukan test user saat status masih Testing | Selesaikan popup sampai tuntas; tambah akun di Audience → Test users, atau publish aplikasi |
| "Login Google dibatalkan." | Popup ditutup pengguna, atau Google menolak lalu menutup popup | Coba lagi; periksa isi popup |
| "OAuth client was not found / invalid_client" di popup | Nilai client ID yang terkirim salah atau tertukar dengan client Android | Salin client Web dari tabel di atas |
| "People API has not been used in project ..." | API People belum diaktifkan di project Google Cloud | Aktifkan People API di console, tunggu beberapa menit |

### Memastikan akun benar-benar tercatat

Setelah daftar atau login Google di aplikasi, akun muncul di dashboard web:
masuk sebagai admin di `http://localhost:3000`, buka menu **Pengguna** → tab
**Pengguna mobile**. Akun yang tertaut ditandai dengan metode masuk **Google SSO**.

Pengecekan: `flutter analyze --no-pub --no-fatal-infos` dan `flutter test --no-pub`.
