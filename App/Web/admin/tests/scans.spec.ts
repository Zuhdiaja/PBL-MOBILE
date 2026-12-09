// Halaman Pemindaian URL: ringkasan agregat dan pencarian.
import { test, expect } from "@playwright/test";
import { AUTH_FILE, ensureSession } from "./support";

test.use({ storageState: AUTH_FILE });
test.beforeAll(async ({ request }) => {
  await ensureSession(request);
});

test("ringkasan dan tabel pemindaian tampil", async ({ page }) => {
  await page.goto("/scans");

  await expect(page.getByRole("heading", { name: "Pemindaian URL", exact: true })).toBeVisible();
  await expect(page.getByText("Memuat pemindaian.")).toHaveCount(0);

  for (const label of [
    "Total Pemindaian",
    "Tidak Berbahaya",
    "Perlu Perhatian",
    "Pengguna Memindai",
  ]) {
    await expect(page.getByText(label, { exact: true })).toBeVisible();
  }

  await expect(page.getByRole("button", { name: "Semua", exact: true })).toBeVisible();
  await expect(page.getByLabel("Cari URL atau pengguna")).toBeVisible();
});

test("pencarian tanpa hasil menampilkan keadaan kosong", async ({ page }) => {
  await page.goto("/scans");
  await expect(page.getByRole("heading", { name: "Pemindaian URL", exact: true })).toBeVisible();

  await page.getByLabel("Cari URL atau pengguna").fill("tidak-ada-hasil-e2e");
  await page.getByRole("button", { name: "Cari", exact: true }).click();

  await expect(page).toHaveURL(/search=/);
  await expect(page.getByText("Belum ada pemindaian")).toBeVisible();
  await expect(page.getByText("Coba ubah filter atau kata kunci pencarian Anda.")).toBeVisible();
});
