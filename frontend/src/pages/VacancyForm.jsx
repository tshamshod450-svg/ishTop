import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { api } from "../api";
import { EMPLOYMENT } from "../utils";

const EMPTY = {
  title: "",
  city: "",
  is_remote: false,
  industry: "",
  salary_min: "",
  salary_max: "",
  employment_type: "full_time",
  description: "",
};

export default function VacancyForm() {
  const { id } = useParams();
  const editing = Boolean(id);
  const navigate = useNavigate();
  const [form, setForm] = useState(EMPTY);
  const [loading, setLoading] = useState(editing);
  const [error, setError] = useState("");
  const [needCompany, setNeedCompany] = useState(false);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (!editing) return;
    api
      .get(`/vacancies/${id}`)
      .then((v) =>
        setForm({
          title: v.title,
          city: v.city || "",
          is_remote: v.is_remote,
          industry: v.industry,
          salary_min: v.salary_min ?? "",
          salary_max: v.salary_max ?? "",
          employment_type: v.employment_type,
          description: v.description,
        })
      )
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [id, editing]);

  const set = (key) => (e) => setForm({ ...form, [key]: e.target.value });

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setNeedCompany(false);
    setBusy(true);
    const payload = {
      ...form,
      city: form.city.trim() || null,
      salary_min: form.salary_min === "" ? null : Number(form.salary_min),
      salary_max: form.salary_max === "" ? null : Number(form.salary_max),
    };
    try {
      if (editing) await api.patch(`/vacancies/${id}`, payload);
      else await api.post("/vacancies", payload);
      navigate("/employer");
    } catch (err) {
      setError(err.message);
      if (err.status === 400) setNeedCompany(true);
    } finally {
      setBusy(false);
    }
  }

  if (loading) return <p className="center muted">Yuklanmoqda...</p>;

  return (
    <div className="container" style={{ maxWidth: 720 }}>
      <div className="card">
        <h1>{editing ? "Vakansiyani tahrirlash" : "Vakansiya yaratish"}</h1>
        {error && (
          <div className="alert alert-error">
            {error} {needCompany && <Link to="/employer">Kompaniya profilini to'ldirish</Link>}
          </div>
        )}
        <form onSubmit={handleSubmit}>
          <label>
            Lavozim
            <input value={form.title} onChange={set("title")} required minLength={3} maxLength={200} />
          </label>
          <div className="grid-2">
            <label>
              Shahar
              <input value={form.city} onChange={set("city")} maxLength={100} />
            </label>
            <label>
              Soha
              <input value={form.industry} onChange={set("industry")} required minLength={2} maxLength={100} placeholder="Masalan: IT" />
            </label>
          </div>
          <label className="checkbox">
            <input
              type="checkbox"
              checked={form.is_remote}
              onChange={(e) => setForm({ ...form, is_remote: e.target.checked })}
            />
            Masofaviy ish (shahar shart emas)
          </label>
          <div className="grid-2">
            <label>
              Minimal maosh (so'm)
              <input type="number" min="0" value={form.salary_min} onChange={set("salary_min")} />
            </label>
            <label>
              Maksimal maosh (so'm)
              <input type="number" min="0" value={form.salary_max} onChange={set("salary_max")} />
            </label>
          </div>
          <label>
            Ish turi
            <select value={form.employment_type} onChange={set("employment_type")}>
              {Object.entries(EMPLOYMENT).map(([value, label]) => (
                <option key={value} value={value}>
                  {label}
                </option>
              ))}
            </select>
          </label>
          <label>
            Tavsif
            <textarea
              value={form.description}
              onChange={set("description")}
              required
              minLength={10}
              maxLength={10000}
              style={{ minHeight: 160 }}
            />
          </label>
          <div className="row">
            <button className="btn btn-primary" disabled={busy}>
              {busy ? "Saqlanmoqda..." : "Saqlash"}
            </button>
            <Link to="/employer" className="btn btn-outline">
              Bekor qilish
            </Link>
          </div>
        </form>
      </div>
    </div>
  );
}