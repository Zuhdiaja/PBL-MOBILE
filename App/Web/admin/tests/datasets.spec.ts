// Halaman Dataset: unduh CSV aktif dan penolakan impor yang rusak.
import { test, expect } from "@playwright/test";
import { AUTH_FILE, ensureSession } from "./support";

test.use({ storageState: AUTH_FILE });
test.beforeAll(async ({ request }) => {
  await ensureSession(request);
});

test("dataset aktif tampil sebagai tabel atau keadaan kosong", async ({ page }) => {
  await page.goto("/datasets");

  await expect(page.getByRole("heading", { name: "Dataset", exact: true })).toBeVisible();
  await expect(page.getByText("Memuat halaman dataset.")).toHaveCount(0);

  const empty = page.getByRole("heading", { name: "Belum ada dataset" });
  const table = page.getByRole("region", { name: /Tabel dataset/ });
  await expect(empty.or(table)).toBeVisible();
});

test("CSV dataset aktif dapat diunduh", async ({ page, request }) => {
  await page.goto("/datasets");

  // Tunggu konten nyata; menunggu teks loading hilang tidak cukup karena teks itu
  // belum ada pada frame pertama, sehingga pemeriksaan count() bisa lolos prematur.
  const link = page.locator('[aria-label="Unduh CSV aktif"]');
  const empty = page.getByRole("heading", { name: "Belum ada dataset" });
  await expect(link.or(empty)).toBeVisible();
  test.skip((await link.count()) === 0, "Belum ada dataset aktif di lingkungan ini.");

  await expect(link).toBeVisible();
  await expect(link).toHaveAttribute("href", "/api/v1/dataset/export");
  const response = await request.get("/api/v1/dataset/export");
  expect(response.status()).toBe(200);
  expect(response.headers()["content-disposition"]).toContain("linkguard-dataset.csv");
  expect(await response.text()).toContain(",");
});

test("impor CSV dengan baris rusak ditolak dan dataset lama tetap aktif", async ({ page }) => {
  await page.goto("/datasets");

  const link = page.locator('[aria-label="Unduh CSV aktif"]');
  const empty = page.getByRole("heading", { name: "Belum ada dataset" });
  await expect(link.or(empty)).toBeVisible();
  const hadDataset = (await empty.count()) === 0;

  await page.getByRole("button", { name: "Unggah dataset", exact: true }).first().click();
  const dialog = page.getByRole("dialog");
  await expect(dialog).toBeVisible();
  await page.getByLabel("File CSV", { exact: true }).setInputFiles({
    name: "rusak-e2e.csv",
    mimeType: "text/csv",
    buffer: Buffer.from("url,label\nhttps://example.test/login,benign\nbaris-tanpa-label\n"),
  });
  await dialog.getByRole("button", { name: /Mulai impor|Unggah dan ganti dataset/ }).click();

  // Impor berjalan di worker, jadi pesan gagal muncul setelah status job diperbarui.
  await expect(page.locator(".error-notice[role=alert]").first()).toContainText("jumlah kolom", {
    timeout: 30000,
  });
  await expect(page.getByText("File diterima. Impor sedang diproses.")).toHaveCount(0);

  const stillHasDataset =
    (await page.getByRole("heading", { name: "Belum ada dataset" }).count()) === 0;
  expect(stillHasDataset).toBe(hadDataset);
});
