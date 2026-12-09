// Halaman Pipeline ML: tab tampilan dan validasi dialog impor hasil model.
import { test, expect } from "@playwright/test";
import { AUTH_FILE, ensureSession } from "./support";

test.use({ storageState: AUTH_FILE });
test.beforeAll(async ({ request }) => {
  await ensureSession(request);
});

test("seluruh tab pipeline dapat dibuka tanpa error halaman", async ({ page }) => {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));

  await page.goto("/ml");
  await expect(page.getByRole("heading", { name: "Pipeline ML", exact: true })).toBeVisible();
  await expect(page.getByText("Memuat data pipeline.")).toHaveCount(0);

  const tabs = page.getByRole("tablist", { name: "Tampilan pipeline ML" });
  for (const name of ["Ringkasan", "Alur Pipeline", "Detail Training", "Evaluasi"]) {
    const tab = tabs.getByRole("tab", { name, exact: true });
    await tab.click();
    await expect(tab).toHaveAttribute("aria-selected", "true");
  }

  expect(errors).toEqual([]);
});

test("dialog impor hasil model menolak kiriman tanpa file", async ({ page }) => {
  await page.goto("/ml");
  await expect(page.getByRole("heading", { name: "Pipeline ML", exact: true })).toBeVisible();

  await page.locator(".page-heading").getByRole("button", { name: "Impor hasil" }).click();
  const dialog = page.getByRole("dialog");
  await expect(dialog.getByText("Impor hasil model")).toBeVisible();

  const submit = dialog.getByRole("button", { name: "Impor hasil" });
  await expect(submit).toBeDisabled();

  await dialog.getByLabel("File JSON").setInputFiles({
    name: "metrik.json",
    mimeType: "application/json",
    buffer: Buffer.from("{}"),
  });
  await expect(submit).toBeEnabled();

  await page.keyboard.press("Escape");
  await expect(dialog).not.toBeVisible();
});
