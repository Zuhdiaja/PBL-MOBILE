from __future__ import annotations

from appium import webdriver

from conftest import FlutterBy, wait_for


def test_history_filter_and_open_detail(driver: webdriver.Remote) -> None:
    """Buka tab Riwayat -> filter kategori Phishing -> buka Detail hasil."""
    wait_for(driver, FlutterBy.TEXT, "Riwayat", timeout=15.0).click()
    wait_for(driver, FlutterBy.TEXT, "Riwayat pindai", timeout=15.0)

    # Buka dropdown/chip filter kategori lalu pilih Phishing
    wait_for(driver, FlutterBy.TEXT, "Semua kategori", timeout=10.0).click()
    wait_for(driver, FlutterBy.TEXT, "Phishing", timeout=10.0).click()

    # Buka item riwayat pertama yang cocok dan pastikan layar Detail hasil muncul
    wait_for(driver, FlutterBy.TYPE, "HistoryRow", timeout=10.0).click()
    wait_for(driver, FlutterBy.TEXT, "Detail hasil", timeout=15.0)


def test_notifications_mark_all_as_read(driver: webdriver.Remote) -> None:
    """Buka halaman Notifikasi -> tandai semua notifikasi telah dibaca."""
    wait_for(driver, FlutterBy.TEXT, "Profil", timeout=15.0).click()
    wait_for(driver, FlutterBy.TEXT, "Notifikasi", timeout=10.0).click()

    wait_for(
        driver,
        FlutterBy.TEXT_CONTAINING,
        "belum dibaca",
        timeout=15.0,
    )
    wait_for(driver, FlutterBy.TEXT, "Tandai semua dibaca", timeout=10.0).click()
    wait_for(
        driver,
        FlutterBy.TEXT,
        "Semua notifikasi telah dibaca",
        timeout=15.0,
    )


def test_report_status_opens_timeline_detail(driver: webdriver.Remote) -> None:
    """Buka Status laporan dari Profil -> buka detail linimasa status laporan."""
    wait_for(driver, FlutterBy.TEXT, "Profil", timeout=15.0).click()
    wait_for(driver, FlutterBy.TEXT, "Status laporan", timeout=10.0).click()

    wait_for(
        driver,
        FlutterBy.TEXT_CONTAINING,
        "laporan pernah dikirim",
        timeout=15.0,
    )

    wait_for(driver, FlutterBy.TYPE, "ReportStatusCard", timeout=10.0).click()
    wait_for(driver, FlutterBy.TEXT, "Detail laporan", timeout=15.0)
    wait_for(driver, FlutterBy.TEXT, "Linimasa status", timeout=10.0)
