const BASE_URL = "http://127.0.0.1:8000";

export async function api(path, options) {
  const res = await fetch(BASE_URL + path, options);
  if (!res.ok) {
    let msg = "Request failed: " + res.status;
    try {
      const body = await res.json();
      if (typeof body.detail === "string") msg = body.detail;
    } catch {}
    throw new Error(msg);
  }
  return res.json();
}