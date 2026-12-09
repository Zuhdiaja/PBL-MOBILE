// Alur kerja admin pada Manajemen Laporan.
// Setiap test membuat laporan sendiri lewat endpoint publik, jadi hasilnya tidak
// bergantung pada data yang kebetulan sudah ada di database.
import { test, expect } from "@playwright/test";
import {
  AUTH_FILE,
  ensureSession,
  openReportAction,
  searchReports,
  seedReport,
  uniqueUrl,
  waitForReports,
} from "./support";

test.use({ storageState: AUTH_FILE });
test.beforeAll(async ({ request }) => {
  await ensureSession(request);
});

test("laporan baru dapat dicari dan detailnya terbuka", async ({ page, request }) => {
  const url = uniqueUrl("r1");
  await seedReport(request, { url, notes: "Catatan uji detail" });

  await page.goto("/reports");
  await waitForReports(page);
  await searchReports(page, url);

  const row = page.getByRole("row").filter({ hasText: url });
  await expect(row).toBeVisible();

  await openReportAction(page, url, "review");
  const dialog = page.getByRole("dialog");
  await expect(dialog.getByText("Tinjau Laporan Prediksi")).toBeVisible();
  await expect(dialog.getByText(url)).toBeVisible();
  await expect(dialog.getByText("Catatan uji detail")).toBeVisible();

  await page.keyboard.press("Escape");
  await expect(dialog).not.toBeVisible();
});

test("status laporan dapat dipindah ke Ditinjau beserta catatan admin", async ({
  page,
  request,
}) => {
  const url = uniqueUrl("r2");
  await seedReport(request, { url });

  await page.goto("/reports");
  await waitForReports(page);
  await searchReports(page, url);
  await openReportAction(page, url, "review");

  const dialog = page.getByRole("dialog");
  await expect(dialog.getByText("Tinjau Laporan Prediksi")).toBeVisible();
  await dialog.getByLabel("Status Peninjauan").selectOption("review");
  await dialog.getByLabel("Catatan Administrator").fill("Sudah diverifikasi admin E2E.");
  await dialog.getByRole("button", { name: "Simpan Perubahan" }).click();

  await expect(dialog).not.toBeVisible();
  await expect(page.getByText("Laporan berhasil diperbarui.")).toBeVisible();

  // Filter server-side membuktikan status benar-benar berubah, bukan hanya di layar.
  await page.goto(`/reports?status=review&search=${encodeURIComponent(url)}`);
  await waitForReports(page);
  await expect(page.getByRole("row").filter({ hasText: url })).toBeVisible();
});

test("sinkronisasi laporan yang tidak konsisten ditolak dengan pesan error", async ({
  page,
  request,
}) => {
  // Positif palsu wajib berkategori Benign. Dengan kategori lain, sinkronisasi harus
  // ditolak dan UI wajib menampilkan alasannya, bukan gagal diam-diam.
  const url = uniqueUrl("r3");
  await seedReport(request, { url, type: "False Positive", category: "Phishing" });

  await page.goto("/reports");
  await waitForReports(page);
  await searchReports(page, url);
  await openReportAction(page, url, "sync");

  const dialog = page.getByRole("dialog");
  await expect(dialog.getByText("Integrasikan ke Dataset Aktif")).toBeVisible();
  await dialog.getByRole("button", { name: "Setujui & Sinkronkan" }).click();

  await expect(dialog.getByRole("alert")).toBeVisible();
  await expect(dialog).toBeVisible();
});

test("laporan dapat dihapus setelah konfirmasi", async ({ page, request }) => {
  const url = uniqueUrl("r4");
  await seedReport(request, { url });

  await page.goto("/reports");
  await waitForReports(page);
  await searchReports(page, url);
  await openReportAction(page, url, "delete");

  const dialog = page.getByRole("dialog");
  await expect(dialog.getByText("Hapus Laporan?")).toBeVisible();
  await dialog.getByRole("button", { name: "Hapus", exact: true }).click();

  await expect(page.getByText("Laporan berhasil dihapus.")).toBeVisible();
  await expect(page.getByRole("row").filter({ hasText: url })).toHaveCount(0);
  await expect(page.getByText("Tidak ada laporan ditemukan")).toBeVisible();
});
