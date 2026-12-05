const BASE_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
const TOKEN_KEY = "ishtop_token";

export function getToken() {
  try {
    return localStorage.getItem(TOKEN_KEY);
  } catch {
    return null;
  }
}

export function setToken(token) {
  try {
    if (token) localStorage.setItem(TOKEN_KEY, token);
    else localStorage.removeItem(TOKEN_KEY);
  } catch {
    /* localStorage mavjud emas */
  }
}

// Server xatosini foydalanuvchiga tushunarli o'zbekcha matnga aylantiradi
const FIELD_NAMES = {
  email: "Email",
  password: "Parol",
  full_name: "Ism",
  role: "Rol",
  title: "Lavozim",
  city: "Shahar",
  industry: "Soha",
  description: "Tavsif",
  name: "Nomi",
  website: "Veb-sayt",
  salary_min: "Minimal maosh",
  salary_max: "Maksimal maosh",
  experience_years: "Tajriba (yil)",
  experience: "Tajriba",
  skills: "Ko'nikmalar",
  about: "O'zingiz haqingizda",
  message: "Xabar",
};

function formatDetail(detail) {
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) {
    return detail
      .map((item) => {
        const field = item.loc?.[item.loc.length - 1];
        const label = FIELD_NAMES[field] || field;
        let msg = String(item.msg || "Xato").replace(/^Value error,\s*/, "");
        if (item.type === "string_too_short") msg = "juda qisqa";
        else if (item.type === "string_too_long") msg = "juda uzun";
        else if (item.type === "missing") msg = "to'ldirilishi shart";
        else if (item.type === "value_error" && /email/i.test(msg)) msg = "email manzili noto'g'ri";
        return label && !msg.startsWith(label) ? `${label}: ${msg}` : msg;
      })
      .join(". ");
  }
  return "Noma'lum xato yuz berdi";
}

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

let onUnauthorized = null;
export function setUnauthorizedHandler(fn) {
  onUnauthorized = fn;
}

export async function request(path, { method = "GET", body, form, params, auth = true } = {}) {
  const headers = {};
  let payload;

  if (form) {
    headers["Content-Type"] = "application/x-www-form-urlencoded";
    payload = new URLSearchParams(form).toString();
  } else if (body !== undefined) {
    headers["Content-Type"] = "application/json";
    payload = JSON.stringify(body);
  }

  const token = getToken();
  if (auth && token) headers["Authorization"] = `Bearer ${token}`;

  let url = BASE_URL + path;
  if (params) {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== "") qs.set(k, v);
    });
    const s = qs.toString();
    if (s) url += "?" + s;
  }

  let response;
  try {
    response = await fetch(url, { method, headers, body: payload });
  } catch {
    throw new ApiError("Serverga ulanib bo'lmadi. Internet yoki serverni tekshiring.", 0);
  }

  if (response.status === 204) return null;

  let data = null;
  try {
    data = await response.json();
  } catch {
    /* javob JSON emas */
  }

  if (!response.ok) {
    if (response.status === 401 && token && onUnauthorized) onUnauthorized();
    throw new ApiError(formatDetail(data?.detail), response.status);
  }
  return data;
}

export const api = {
  get: (path, params) => request(path, { params }),
  post: (path, body) => request(path, { method: "POST", body }),
  put: (path, body) => request(path, { method: "PUT", body }),
  patch: (path, body) => request(path, { method: "PATCH", body }),
  del: (path) => request(path, { method: "DELETE" }),
};