from __future__ import annotations

from appium import webdriver

from conftest import FlutterBy, wait_for


def _open_scan_url_screen(driver: webdriver.Remote) -> None:
    wait_for(driver, FlutterBy.TEXT, "Mulai pindai", timeout=15.0).click()
    wait_for(driver, FlutterBy.TEXT, "Pindai URL", timeout=10.0)


def test_invalid_url_shows_validation_error(driver: webdriver.Remote) -> None:
    """Memastikan URL tanpa format lengkap ditolak sebelum dikirim ke prediksi."""
    _open_scan_url_screen(driver)

    url_input = wait_for(driver, FlutterBy.KEY, "scan-url-input-0", timeout=10.0)
    url_input.send_keys("bukan-url")

    wait_for(driver, FlutterBy.TEXT, "Periksa URL", timeout=10.0).click()

    error_text = wait_for(
        driver,
        FlutterBy.TEXT_CONTAINING,
        "Gunakan URL lengkap",
        timeout=10.0,
    )
    assert error_text is not None


def test_single_url_prediction_flow(driver: webdriver.Remote) -> None:
    """Alur lengkap prediksi 1 URL: input -> proses -> ringkasan -> halaman hasil."""
    _open_scan_url_screen(driver)

    target_url = "https://login.contoh.com/verifikasi"
    url_input = wait_for(driver, FlutterBy.KEY, "scan-url-input-0", timeout=10.0)
    url_input.send_keys(target_url)

    wait_for(driver, FlutterBy.TEXT, "Periksa URL", timeout=10.0).click()

    wait_for(driver, FlutterBy.TEXT, "Pemeriksaan selesai", timeout=30.0)
    wait_for(
        driver,
        FlutterBy.TEXT_CONTAINING,
        "1 tautan berhasil diperiksa",
        timeout=10.0,
    )

    wait_for(driver, FlutterBy.TEXT, "Lihat hasil", timeout=10.0).click()
    wait_for(driver, FlutterBy.TEXT, "Hasil pindai", timeout=15.0)
    wait_for(driver, FlutterBy.TEXT_CONTAINING, "tautan diperiksa", timeout=10.0)
    wait_for(driver, FlutterBy.TYPE, "ScanResultCard", timeout=10.0)


def test_batch_multiple_urls_prediction(driver: webdriver.Remote) -> None:
    """Alur prediksi beberapa URL sekaligus (batch) hingga tampil di hasil pindai."""
    _open_scan_url_screen(driver)

    wait_for(driver, FlutterBy.TEXT, "Tambah URL", timeout=10.0).click()
    wait_for(driver, FlutterBy.TEXT, "2/5 URL", timeout=10.0)

    first_url = "https://aman.contoh.com/halaman"
    second_url = "https://cek.contoh.com/promo"

    wait_for(driver, FlutterBy.KEY, "scan-url-input-0", timeout=10.0).send_keys(
        first_url
    )
    wait_for(driver, FlutterBy.KEY, "scan-url-input-1", timeout=10.0).send_keys(
        second_url
    )

    wait_for(driver, FlutterBy.TEXT, "Periksa URL", timeout=10.0).click()

    wait_for(driver, FlutterBy.TEXT, "Pemeriksaan selesai", timeout=35.0)
    wait_for(
        driver,
        FlutterBy.TEXT_CONTAINING,
        "2 tautan berhasil diperiksa",
        timeout=10.0,
    )

    wait_for(driver, FlutterBy.TEXT, "Lihat hasil", timeout=10.0).click()
    wait_for(driver, FlutterBy.TEXT, "Hasil pindai", timeout=15.0)
    wait_for(driver, FlutterBy.TEXT_CONTAINING, "tautan diperiksa", timeout=10.0)
    wait_for(driver, FlutterBy.TYPE, "ScanResultCard", timeout=10.0)
