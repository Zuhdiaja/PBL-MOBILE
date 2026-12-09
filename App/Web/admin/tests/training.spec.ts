// Halaman Jadwal Training: pengaturan jadwal dan penyimpanannya.
import { test, expect } from "@playwright/test";
import { AUTH_FILE, ensureSession } from "./support";

test.use({ storageState: AUTH_FILE });
test.beforeAll(async ({ request }) => {
  await ensureSession(request);
});

test("pengaturan dan status training tampil", async ({ page }) => {
  await page.goto("/training");

  await expect(page.getByRole("heading", { name: "Jadwal Training", exact: true })).toBeVisible();
  await expect(page.getByText("Memuat jadwal training.")).toHaveCount(0);
  await expect(page.getByRole("heading", { name: "Pengaturan jadwal" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Status training" })).toBeVisible();
  await expect(page.getByLabel("Jam training (WIB)")).toBeVisible();
  await expect(page.getByText("Dataset aktif", { exact: true })).toBeVisible();
});

test("jam training dapat diubah dan disimpan", async ({ page }) => {
  await page.goto("/training");

  const time = page.getByLabel("Jam training (WIB)");
  await expect(time).toBeVisible();
  await expect(page.getByText("Memuat jadwal training.")).toHaveCount(0);

  // Selalu pilih nilai berbeda supaya tombol simpan aktif di setiap run.
  const next = (await time.inputValue()) === "03:15" ? "04:15" : "03:15";
  await time.fill(next);

  const save = page.getByRole("button", { name: "Simpan jadwal" });
  await expect(save).toBeEnabled();
  await save.click();

  await expect(page.getByText("Jadwal tersimpan.")).toBeVisible();
  await expect(time).toHaveValue(next);
});
