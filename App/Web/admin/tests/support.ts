// Helper bersama untuk spec yang memakai sesi admin yang sudah login.
import path from "node:path";
import { expect, type APIRequestContext, type Page } from "@playwright/test";

export const AUTH_FILE = path.join(__dirname, ".auth", "admin.json");

export const E2E_EMAIL = process.env.E2E_EMAIL || "e2e@example.com";
/** Password kedua adalah sisa test ganti password bila run sebelumnya gagal di tengah. */
export const E2E_PASSWORDS = [
  process.env.E2E_PASSWORD || "e2e-only-password-2026",
  "temporary-e2e-password",
];

/** Login lewat API dan simpan cookie ke AUTH_FILE. Dipakai global-setup dan pemulihan sesi. */
export async function loginAndSave(request: APIRequestContext) {
  const csrfResponse = await request.get("/api/v1/auth/csrf");
  if (!csrfResponse.ok()) {
    throw new Error(`Gagal mengambil CSRF (${csrfResponse.status()}).`);
  }
  const { csrf_token } = await csrfResponse.json();

  let lastStatus = 0;
  for (const password of E2E_PASSWORDS) {
    const response = await request.post("/api/v1/auth/login", {
      headers: { "X-CSRF-Token": csrf_token },
      data: { email: E2E_EMAIL, password },
    });
    if (response.ok()) {
      await request.storageState({ path: AUTH_FILE });
      return;
    }
    lastStatus = response.status();
  }
  throw new Error(
    `Login E2E gagal (${lastStatus}). Pastikan akun ${E2E_EMAIL} ada dan aktif. Buat dengan: ` +
      `docker compose exec api flask --app app:create_app create-admin ` +
      `--email ${E2E_EMAIL} --name "Admin E2E" --password ${E2E_PASSWORDS[0]}`,
  );
}

/**
 * Dashboard menguji ganti password, dan itu menaikkan session_version sehingga sesi
 * lain berakhir. Panggil di beforeAll setiap spec agar sesi dipulihkan sekali saja
 * (bukan sekali per test) supaya batas rate limit login tidak terpakai.
 */
export async function ensureSession(request: APIRequestContext) {
  if ((await request.get("/api/v1/auth/me")).ok()) return;
  await loginAndSave(request);
}

/** URL unik per run supaya pencarian dan filter tidak menabrak data run sebelumnya. */
export function uniqueUrl(prefix: string) {
  const stamp = `${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
  return `https://${prefix}-${stamp}.test/login`;
}

type SeedReport = {
  url: string;
  type?: "False Positive" | "False Negative";
  category?: string;
  notes?: string;
};

/** Kirim laporan lewat endpoint publik supaya spec tidak bergantung pada data lama. */
export async function seedReport(request: APIRequestContext, report: SeedReport) {
  const response = await request.post("/api/v1/reports/submit", {
    data: {
      url: report.url,
      type: report.type ?? "False Positive",
      category: report.category ?? "Benign",
      notes: report.notes ?? "",
    },
  });
  expect(response.status(), `seed laporan untuk ${report.url}`).toBe(201);
  const body = (await response.json()) as { report: { id: number; url: string } };
  return body.report;
}

export async function searchReports(page: Page, query: string) {
  await page.getByLabel("Cari URL atau catatan laporan").fill(query);
  await page.getByRole("button", { name: "Cari", exact: true }).click();
  await expect(page).toHaveURL(/search=/);
}

/**
 * Aksi baris laporan berbeda antar viewport: di layar lebar tersedia tombol ikon
 * ber-title, di layar sempit memakai menu dropdown ber-aria-label.
 */
export async function openReportAction(
  page: Page,
  url: string,
  action: "review" | "sync" | "delete",
) {
  const menuLabels = {
    review: "Tinjau laporan",
    sync: "Sinkronkan ke Dataset",
    delete: "Hapus laporan",
  };
  const titles = {
    review: "Tinjau & Edit Laporan",
    sync: "Sinkronkan ke Dataset",
    delete: "Hapus Laporan",
  };

  // Tunggu baris benar-benar tampil sebelum memilih afordans, kalau tidak
  // isVisible() dievaluasi saat tabel masih memuat dan jatuh ke tombol desktop
  // yang tersembunyi di viewport mobile.
  const row = page.getByRole("row").filter({ hasText: url });
  await expect(row).toBeVisible();

  const dropdown = row.getByRole("button", { name: `Aksi laporan untuk ${url}` });
  if (await dropdown.isVisible()) {
    await dropdown.click();
    await page.getByRole("menuitem", { name: menuLabels[action] }).click();
    return;
  }
  await row.getByTitle(titles[action]).click();
}

/** Tunggu tabel laporan selesai memuat data. */
export async function waitForReports(page: Page) {
  await expect(page.getByRole("heading", { name: "Manajemen Laporan", exact: true })).toBeVisible();
  await expect(page.getByLabel("Cari URL atau catatan laporan")).toBeVisible();
  await expect(page.getByText("Memuat laporan.")).toHaveCount(0);
}
