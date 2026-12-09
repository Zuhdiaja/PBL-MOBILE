from __future__ import annotations

import os
import time

from appium import webdriver

from conftest import FlutterBy, sign_in, wait_for


def test_login_invalid_credentials_shows_error(raw_driver: webdriver.Remote) -> None:
    """Login dengan password salah harus ditolak dan menampilkan pesan error."""
    wait_for(raw_driver, FlutterBy.TEXT, "Masuk.", timeout=15.0)
    sign_in(raw_driver, "nadia@gmail.com", "password-salah")

    # Tetap di halaman login dan pesan error tampil
    wait_for(raw_driver, FlutterBy.TEXT, "Masuk.", timeout=10.0)
    wait_for(raw_driver, FlutterBy.TEXT_CONTAINING, "salah", timeout=10.0)


def test_login_and_logout_flow(raw_driver: webdriver.Remote) -> None:
    """Login dengan kredensial valid -> masuk Beranda -> logout dari tab Profil."""
    email = os.getenv("APPIUM_EMAIL", "nadia@gmail.com")
    password = os.getenv("APPIUM_PASSWORD", "123456")

    wait_for(raw_driver, FlutterBy.TEXT, "Masuk.", timeout=15.0)
    sign_in(raw_driver, email, password)
    wait_for(raw_driver, FlutterBy.TEXT, "Mulai pindai", timeout=15.0)

    # Buka tab Profil lalu keluar akun
    wait_for(raw_driver, FlutterBy.TEXT, "Profil", timeout=10.0).click()
    wait_for(raw_driver, FlutterBy.TEXT, "Keluar akun", timeout=10.0).click()

    # Kembali ke halaman Masuk
    wait_for(raw_driver, FlutterBy.TEXT, "Masuk.", timeout=15.0)


def test_register_new_account_opens_session(raw_driver: webdriver.Remote) -> None:
    """Daftar akun baru dari halaman Masuk -> otomatis masuk ke Beranda."""
    wait_for(raw_driver, FlutterBy.TEXT, "Daftar sekarang", timeout=15.0).click()
    wait_for(raw_driver, FlutterBy.TEXT, "Buat akun.", timeout=10.0)

    unique_email = f"tester.{int(time.time())}@example.com"
    wait_for(
        raw_driver, FlutterBy.KEY, "auth-field-nama lengkap", timeout=10.0
    ).send_keys("Budi Penguji")
    wait_for(raw_driver, FlutterBy.KEY, "auth-field-email", timeout=10.0).send_keys(
        unique_email
    )
    wait_for(
        raw_driver, FlutterBy.KEY, "auth-field-kata sandi", timeout=10.0
    ).send_keys("rahasia123")

    wait_for(raw_driver, FlutterBy.TEXT, "Daftar", timeout=10.0).click()
    wait_for(raw_driver, FlutterBy.TEXT, "Mulai pindai", timeout=15.0)
