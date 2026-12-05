export const EMPLOYMENT = {
  full_time: "To'liq stavka",
  part_time: "Yarim stavka",
  contract: "Shartnoma",
  internship: "Stajirovka",
};

export const APP_STATUS = {
  new: "Yangi",
  in_review: "Ko'rib chiqilmoqda",
  accepted: "Qabul qilindi",
  rejected: "Rad etildi",
};

export const VACANCY_STATUS = {
  active: "Faol",
  closed: "Yopiq",
};

function num(n) {
  return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, " ");
}

export function formatSalary(min, max) {
  if (min != null && max != null) return `${num(min)} - ${num(max)} so'm`;
  if (min != null) return `${num(min)} so'mdan`;
  if (max != null) return `${num(max)} so'mgacha`;
  return "Maosh kelishiladi";
}

export function formatDate(iso) {
  if (!iso) return "";
  const d = new Date(iso);
  const pad = (x) => String(x).padStart(2, "0");
  return `${pad(d.getDate())}.${pad(d.getMonth() + 1)}.${d.getFullYear()}`;
}

export function placeOf(vacancy) {
  if (vacancy.is_remote && vacancy.city) return `${vacancy.city} (masofaviy ham)`;
  if (vacancy.is_remote) return "Masofaviy";
  return vacancy.city || "";
}

export const ROLE_LABELS = {
  seeker: "Ish izlovchi",
  employer: "Ish beruvchi",
  admin: "Admin",
};