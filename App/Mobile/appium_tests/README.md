# Appium E2E Tests (Flutter + Python)

Pengujian end-to-end aplikasi Mobile LinkGuard menggunakan **`appium-flutter-integration-driver`** dan **Python (`pytest` + `Appium-Python-Client`)**.

## Daftar Test Suite

| File | Fitur | Jumlah Test Case |
| :--- | :--- | :---: |
| `test_auth.py` | Login gagal, Login & Logout, Register akun baru | 3 |
| `test_url_prediction.py` | Validasi URL salah, Prediksi 1 URL, Prediksi batch (multiple URL) | 3 |
| `test_report_prediction.py` | Detail hasil, validasi catatan wajib, kirim laporan koreksi prediksi | 2 |
| `test_history_and_notifications.py` | Riwayat & filter kategori, Notifikasi (tandai dibaca), Status & linimasa laporan | 3 |

## 1. Prasyarat (Sekali Setup)

1. **Node.js & Appium:**
   ```powershell
   npm install -g appium
   appium driver install --source npm appium-flutter-integration-driver
   ```
2. **Android Emulator / HP fisik** terhubung dan terdeteksi `adb devices`.
3. **Python dependencies:**
   ```powershell
   cd "D:\college\semester 5\PBL-MOBILE\App\Mobile\appium_tests"
   pip install -r requirements.txt
   ```

## 2. Build APK Target Appium

Dari folder `Mobile`:

* **Mode Demo / Offline (default, tidak butuh backend menyala):**
  ```powershell
  cd "D:\college\semester 5\PBL-MOBILE\App\Mobile"
  flutter build apk --debug --target=integration_test/appium_test.dart
  ```
* **Mode Live API (terhubung ke backend Flask lokal di emulator Android):**
  ```powershell
  flutter build apk --debug --target=integration_test/appium_test.dart --dart-define=APPIUM_DEMO_MODE=false --dart-define=API_BASE_URL=http://10.0.2.2:5000
  ```

## 3. Jalankan Appium Server & Pytest

**Terminal 1 — Jalankan Appium Server:**
```powershell
appium
```

**Terminal 2 — Jalankan Test:**
```powershell
cd "D:\college\semester 5\PBL-MOBILE\App\Mobile\appium_tests"

# Jalankan semua suite (11 test case)
pytest

# Atau jalankan per fitur:
pytest test_auth.py
pytest test_url_prediction.py
pytest test_report_prediction.py
pytest test_history_and_notifications.py
```

### Variabel Environment Opsional
| Variabel | Default | Keterangan |
| :--- | :--- | :--- |
| `APPIUM_SERVER_URL` | `http://127.0.0.1:4723` | URL Appium server |
| `APPIUM_APP_PATH` | `../build/app/outputs/flutter-apk/app-debug.apk` | Lokasi APK hasil build |
| `APPIUM_DEVICE_NAME` | `Android` | Nama emulator/perangkat |
| `APPIUM_UDID` | *(kosong)* | ID device dari `adb devices` (opsional jika lebih dari 1 device) |
| `APPIUM_EMAIL` | `nadia@gmail.com` | Email login untuk mode demo/live |
| `APPIUM_PASSWORD` | `123456` | Password login untuk mode demo/live |
