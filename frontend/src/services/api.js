const BASE_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
const KEY = "rr_token";

export function getToken() {
  try { return localStorage.getItem(KEY); } catch { return null; }
}
export function setToken(token) {
  try {
    if (token) localStorage.setItem(KEY, token);
    else localStorage.removeItem(KEY);
  } catch { /* storage blocked */ }
}

export async function api(path, options = {}) {
  const token = getToken();
  const res = await fetch(BASE_URL + path, {
    ...options,
    headers: { ...options.headers, ...(token && { Authorization: "Bearer " + token }) },
  });
  if (!res.ok) {
    // session khatam ho gaya: dobara login
    if (res.status === 401 && token && path !== "/api/auth/login") {
      setToken(null);
      window.dispatchEvent(new Event("auth-expired"));
    }
    let msg = "Request failed: " + res.status;
    try {
      const body = await res.json();
      if (typeof body.detail === "string") msg = body.detail;
      else if (Array.isArray(body.detail)) msg = body.detail.map((d) => d.msg).join("; ");
    } catch { /* body JSON nahi hai, default message rahega */ }
    throw new Error(msg);
  }
  return res.json();
}
