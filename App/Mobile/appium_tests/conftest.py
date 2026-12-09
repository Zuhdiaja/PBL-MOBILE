from __future__ import annotations

import os
from pathlib import Path
from typing import Generator

import pytest
from appium import webdriver
from appium.options.common import AppiumOptions
from selenium.common.exceptions import (
    NoSuchElementException,
    TimeoutException,
    WebDriverException,
)
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import WebDriverWait


class FlutterBy:
    """Locator strategies supported by appium-flutter-integration-driver."""

    KEY = "-flutter key"
    TEXT = "-flutter text"
    TEXT_CONTAINING = "-flutter text containing"
    TYPE = "-flutter type"
    SEMANTICS_LABEL = "-flutter semantics label"


MOBILE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_APK_PATH = (
    MOBILE_DIR / "build" / "app" / "outputs" / "flutter-apk" / "app-debug.apk"
)


def wait_for(
    driver: webdriver.Remote,
    by: str,
    value: str,
    timeout: float = 20.0,
) -> WebElement:
    return WebDriverWait(
        driver,
        timeout,
        ignored_exceptions=(NoSuchElementException, WebDriverException),
    ).until(
        lambda d: d.find_element(by, value),
        message=f"Element not found: ({by}, {value!r})",
    )


def tap_if_present(
    driver: webdriver.Remote,
    by: str,
    value: str,
    timeout: float = 4.0,
) -> bool:
    try:
        element = wait_for(driver, by, value, timeout=timeout)
        element.click()
        return True
    except (TimeoutException, WebDriverException):
        return False


def skip_onboarding(driver: webdriver.Remote) -> None:
    """Skip onboarding slides if shown."""
    tap_if_present(driver, FlutterBy.TEXT, "Lewati", timeout=6.0)


def sign_in(driver: webdriver.Remote, email: str, password: str) -> None:
    """Fill login credentials and tap Masuk."""
    email_field = wait_for(driver, FlutterBy.KEY, "auth-field-email", timeout=10.0)
    email_field.clear()
    email_field.send_keys(email)

    password_field = wait_for(
        driver, FlutterBy.KEY, "auth-field-kata sandi", timeout=10.0
    )
    password_field.clear()
    password_field.send_keys(password)

    wait_for(driver, FlutterBy.TEXT, "Masuk", timeout=10.0).click()


def ensure_signed_in(driver: webdriver.Remote) -> None:
    """Skip onboarding and sign in with demo or configured credentials."""
    skip_onboarding(driver)

    email = os.getenv("APPIUM_EMAIL", "nadia@gmail.com")
    password = os.getenv("APPIUM_PASSWORD", "123456")

    try:
        wait_for(driver, FlutterBy.KEY, "auth-field-kata sandi", timeout=6.0)
    except (TimeoutException, WebDriverException):
        return

    sign_in(driver, email, password)
    wait_for(driver, FlutterBy.TEXT, "Mulai pindai", timeout=15.0)


def _create_session() -> webdriver.Remote:
    server_url = os.getenv("APPIUM_SERVER_URL", "http://127.0.0.1:4723")
    apk_path = Path(os.getenv("APPIUM_APP_PATH", str(DEFAULT_APK_PATH)))
    if not apk_path.exists():
        pytest.fail(
            f"APK tidak ditemukan di {apk_path}. "
            "Jalankan dulu: flutter build apk --debug --target=integration_test/appium_test.dart"
        )

    options = AppiumOptions()
    options.set_capability("platformName", "Android")
    options.set_capability("appium:automationName", "FlutterIntegration")
    options.set_capability(
        "appium:deviceName", os.getenv("APPIUM_DEVICE_NAME", "Android")
    )
    if udid := os.getenv("APPIUM_UDID"):
        options.set_capability("appium:udid", udid)
    options.set_capability("appium:app", str(apk_path))
    options.set_capability("appium:appPackage", "com.linkguard.indonesiacemas")
    options.set_capability("appium:flutterServerLaunchTimeout", 60000)
    options.set_capability("appium:ignoreHiddenApiPolicyError", True)
    options.set_capability("appium:autoGrantPermissions", False)
    options.set_capability("appium:noReset", False)

    return webdriver.Remote(server_url, options=options)


@pytest.fixture()
def raw_driver() -> Generator[webdriver.Remote, None, None]:
    """Session starting at LoginPage (after onboarding) without signing in."""
    session = _create_session()
    try:
        skip_onboarding(session)
        yield session
    finally:
        session.quit()


@pytest.fixture()
def driver() -> Generator[webdriver.Remote, None, None]:
    """Authenticated session ready at Beranda (MainShell)."""
    session = _create_session()
    try:
        ensure_signed_in(session)
        yield session
    finally:
        session.quit()
