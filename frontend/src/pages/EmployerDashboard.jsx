import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import { VACANCY_STATUS, formatDate, formatSalary } from "../utils";

function CompanyForm() {
  const [form, setForm] = useState({ name: "", city: "", industry: "", website: "", description: "" });
  const [exists, setExists] = useState(false);
  const [open, setOpen] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api
      .get("/companies/me")
      .then((c) => {
        setExists(true);
        setForm({
          name: c.name,
          city: c.city || "",
          industry: c.industry || "",
          website: c.website || "",
          description: c.description || "",
        });
      })
      .catch((e) => {
        if (e.status === 404) setOpen(true);
        else setError(e.message);
      });
  }, []);

  const set = (key) => (e) => setForm({ ...form, [key]: e.target.value });

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setSuccess("");
    setBusy(true);
    try {
      await api.put("/companies/me", form);
      setExists(true);
      setSuccess("Kompaniya profili saqlandi.");
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="card">
      <div className="row spread">
        <h2>Kompaniya profili</h2>
        {exists && (
          <button className="btn btn-outline btn-sm" onClick={() => setOpen(!open)}>
            {open ? "Yopish" : "Tahrirlash"}
          </button>
        )}
      </div>
      {!exists && <p className="muted">Vakansiya yaratishdan oldin kompaniya profilini to'ldiring.</p>}
      {exists && !open && <p>{form.name}</p>}
      {error && <div className="alert alert-error">{error}</div>}
      {success && <div className="alert alert-success">{success}</div>}
      {open && (
        <form onSubmit={handleSubmit}>
          <label>
            Kompaniya nomi
            <input value={form.name} onChange={set("name")} required minLength={2} maxLength={200} />
          </label>
          <div className="grid-2">
            <label>
              Shahar
              <input value={form.city} onChange={set("city")} maxLength={100} />
            </label>
            <label>
              Soha
              <input value={form.industry} onChange={set("industry")} maxLength={100} />
            </label>
          </div>
          <label>
            Veb-sayt
            <input value={form.website} onChange={set("website")} placeholder="https://..." maxLength={255} />
          </label>
          <label>
            Tavsif
            <textarea value={form.description} onChange={set("description")} maxLength={5000} />
          </label>
          <button className="btn btn-primary" disabled={busy}>
            {busy ? "Saqlanmoqda..." : "Saqlash"}
          </button>
        </form>
      )}
    </div>
  );
}

export default function EmployerDashboard() {
  const [items, setItems] = useState(null);
  const [error, setError] = useState("");

  function load() {
    api
      .get("/vacancies/mine")
      .then(setItems)
      .catch((e) => setError(e.message));
  }

  useEffect(load, []);

  async function toggle(v) {
    setError("");
    try {
      await api.post(`/vacancies/${v.id}/${v.status === "active" ? "close" : "reopen"}`);
      load();
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <div className="container">
      <div className="row spread">
        <h1>Ish beruvchi paneli</h1>
        <Link to="/vacancies/new" className="btn btn-primary">
          + Vakansiya yaratish
        </Link>
      </div>

      <CompanyForm />

      <h2>Mening vakansiyalarim</h2>
      {error && <div className="alert alert-error">{error}</div>}
      {!items && !error && <p className="muted center">Yuklanmoqda...</p>}
      {items && items.length === 0 && <p className="muted center">Hali vakansiya yaratmagansiz.</p>}
      {items &&
        items.map((v) => (
          <div className="card" key={v.id}>
            <div className="row spread">
              <h3>
                <Link to={`/vacancies/${v.id}`}>{v.title}</Link>
              </h3>
              <div className="row">
                {v.is_blocked && <span className="badge badge-blocked">Admin bloklagan</span>}
                <span className={`badge badge-${v.status}`}>{VACANCY_STATUS[v.status]}</span>
              </div>
            </div>
            <div className="muted">
              {formatSalary(v.salary_min, v.salary_max)} · {formatDate(v.created_at)}
            </div>
            <div className="row" style={{ marginTop: 10 }}>
              <Link to={`/employer/vacancies/${v.id}/applications`} className="btn btn-primary btn-sm">
                Arizalar
              </Link>
              <Link to={`/vacancies/${v.id}/edit`} className="btn btn-outline btn-sm">
                Tahrirlash
              </Link>
              <button className="btn btn-outline btn-sm" onClick={() => toggle(v)} disabled={v.is_blocked}>
                {v.status === "active" ? "Yopish" : "Qayta ochish"}
              </button>
            </div>
          </div>
        ))}
    </div>
  );
}