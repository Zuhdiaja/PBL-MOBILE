// Penjaga akses: tanpa sesi admin, halaman dan API harus menolak.
import { test, expect } from "@playwright/test";

test.use({ storageState: { cookies: [], origins: [] } });

test("halaman admin mengarahkan ke login tanpa sesi", async ({ page }) => {
  await page.goto("/datasets");

  await expect(page).toHaveURL(/\/login$/);
  await expect(page.getByRole("heading", { name: "Masuk ke dashboard" })).toBeVisible();
});

test("API menolak permintaan tanpa sesi", async ({ request }) => {
  for (const path of ["/api/v1/auth/me", "/api/v1/reports", "/api/v1/dataset"]) {
    const response = await request.get(path);
    expect(response.status(), path).toBe(401);
  }
});
