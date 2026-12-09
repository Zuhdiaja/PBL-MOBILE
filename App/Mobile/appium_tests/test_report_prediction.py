from __future__ import annotations

from appium import webdriver

from conftest import FlutterBy, tap_if_present, wait_for


def _scan_and_open_detail(driver: webdriver.Remote, url: str) -> None:
    wait_for(driver, FlutterBy.TEXT, "Mulai pindai", timeout=15.0).click()
    wait_for(driver, FlutterBy.TEXT, "Pindai URL", timeout=10.0)

    wait_for(driver, FlutterBy.KEY, "scan-url-input-0", timeout=10.0).send_keys(url)
    wait_for(driver, FlutterBy.TEXT, "Periksa URL", timeout=10.0).click()

    wait_for(driver, FlutterBy.TEXT, "Pemeriksaan selesai", timeout=30.0)
    wait_for(driver, FlutterBy.TEXT, "Lihat hasil", timeout=10.0).click()
    wait_for(driver, FlutterBy.TEXT, "Hasil pindai", timeout=15.0)

    # Ketuk hasil pindai untuk membuka layar Detail hasil
    wait_for(driver, FlutterBy.TYPE, "ScanResultCard", timeout=10.0).click()
    wait_for(driver, FlutterBy.TEXT, "Detail hasil", timeout=15.0)


def test_open_scan_detail_and_validate_empty_report_notes(
    driver: webdriver.Remote,
) -> None:
    """Membuka Detail hasil lalu memastikan laporan tanpa catatan ditolak."""
    _scan_and_open_detail(driver, "https://contoh.com/verifikasi")

    wait_for(driver, FlutterBy.TEXT, "Saran keamanan", timeout=10.0)
    wait_for(driver, FlutterBy.TEXT, "Koreksi hasil", timeout=10.0).click()
    wait_for(driver, FlutterBy.TEXT, "Catatan laporan (wajib)", timeout=10.0)

    # Kirim tanpa mengisi catatan
    wait_for(driver, FlutterBy.TEXT, "Kirim laporan", timeout=10.0).click()
    wait_for(
        driver,
        FlutterBy.TEXT_CONTAINING,
        "Tambahkan catatan",
        timeout=10.0,
    )


def test_submit_prediction_report_from_scan_detail(
    driver: webdriver.Remote,
) -> None:
    """Alur lengkap: Detail hasil -> Koreksi hasil -> isi form -> Kirim laporan."""
    _scan_and_open_detail(driver, "https://contoh.com/promo-hadiah")

    wait_for(driver, FlutterBy.TEXT, "Koreksi hasil", timeout=10.0).click()
    wait_for(driver, FlutterBy.TEXT, "Catatan laporan (wajib)", timeout=10.0)

    # Jika prediksi awal aman (Negatif palsu), pilih kategori ancaman dari dropdown
    if tap_if_present(
        driver, FlutterBy.KEY, "report-category-dropdown", timeout=3.0
    ):
        wait_for(driver, FlutterBy.TEXT, "Phishing", timeout=10.0).click()

    notes_field = wait_for(driver, FlutterBy.KEY, "report-notes-input", timeout=10.0)
    notes_field.send_keys("URL ini menyerupai halaman login palsu.")

    wait_for(driver, FlutterBy.TEXT, "Kirim laporan", timeout=10.0).click()

    # Setelah sukses, snackbar tampil dan kembali ke Detail hasil
    wait_for(
        driver,
        FlutterBy.TEXT_CONTAINING,
        "berhasil dikirim",
        timeout=15.0,
    )
    wait_for(driver, FlutterBy.TEXT, "Detail hasil", timeout=15.0)
