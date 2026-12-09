// Login sekali per run lalu simpan cookie sesi untuk semua spec.
// Endpoint /auth/login dibatasi 10/menit dan 30/jam per IP, jadi spec tidak boleh
// login lewat UI berulang kali. Form login tetap diuji di dashboard.spec.ts.
import { mkdir } from "node:fs/promises";
import path from "node:path";
import { request as playwrightRequest } from "@playwright/test";
import { AUTH_FILE, loginAndSave } from "./support";

export default async function globalSetup() {
  const baseURL = process.env.E2E_BASE_URL || "http://localhost:3000";
  const context = await playwrightRequest.newContext({ baseURL });
  try {
    await mkdir(path.dirname(AUTH_FILE), { recursive: true });
    await loginAndSave(context);
  } finally {
    await context.dispose();
  }
}
