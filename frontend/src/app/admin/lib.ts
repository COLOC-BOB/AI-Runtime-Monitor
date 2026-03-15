/**
 * Admin (lot12) - Key stored in session, API calls with X-Admin-Key.
 */
const ADMIN_KEY_STORAGE = "airm_admin_key";

export function getAdminKey(): string | null {
  if (typeof window === "undefined") return null;
  return window.sessionStorage.getItem(ADMIN_KEY_STORAGE);
}

export function setAdminKey(key: string): void {
  if (typeof window === "undefined") return;
  window.sessionStorage.setItem(ADMIN_KEY_STORAGE, key.trim());
}

export function clearAdminKey(): void {
  if (typeof window === "undefined") return;
  window.sessionStorage.removeItem(ADMIN_KEY_STORAGE);
}

export function hasAdminKey(): boolean {
  return !!getAdminKey();
}

export function adminFetch(
  baseUrl: string,
  path: string,
  options: RequestInit & { method?: string; body?: string } = {}
): Promise<Response> {
  const key = getAdminKey();
  const url = `${baseUrl.replace(/\/$/, "")}${path}`;
  const headers = new Headers(options.headers);
  if (key) headers.set("X-Admin-Key", key);
  return fetch(url, { ...options, headers });
}

export const CAPTURE_MODE_LABELS: Record<string, string> = {
  metrics_only: "Metrics only — no content stored (messages/responses replaced by [NOT_STORED]).",
  redacted_content: "Redacted content — storage with masking (emails, phones, keys like sk-… replaced by [REDACTED]).",
  full_content: "Full content — stored as-is (default behavior).",
};
