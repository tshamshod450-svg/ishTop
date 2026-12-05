import { useEffect, useState } from "react";
import { api } from "../api";
import { useAuth } from "../AuthContext";

export default function Resume() {
  const { user } = useAuth();
  const [form, setForm] = useState({
    full_name: user?.full_name || "",
    city: "",
    industry: "",
    experience_years: 0,
    experience: "",
    skills: "",
    about: "",
  });
  const [loading, setLoading] = useState(true);
  const [exists, setExists] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api
      .get("/resumes/me")
      .then((r) => {
        setExists(true);
        setForm({
          full_name: r.full_name,
          city: r.city,
          industry: r.industry,
          experience_years: r.experience_years,
          experience: r.experience || "",
          skills: r.skills.join(", "),
          about: r.about || "",
        });
      })
      .catch((e) => {
        if (e.status !== 404) setError(e.message);
      })
      .finally(() => setLoading(false));
  }, []);

  const set = (key) => (e) => setForm({ ...form, [key]: e.target.value });

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setSuccess("");
    setBusy(true);
    try {
      const saved = await api.put("/resumes/me", {
        ...form,
        experience_years: Number(form.experience_years) || 0,
        skills: form.skills
          .split(",")
          .map((s) => s.trim())
          .filter(Boolean),
      });
      setExists(true);
      setForm({ ...form, skills: saved.skills.join(", ") });
      setSuccess("Rezyume saqlandi.");
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  if (loading) return <p className="center muted">Yuklanmoqda...</p>;

  return (
    <div className="container narrow" style={{ maxWidth: 700 }}>
      <div className="card">
        <h1>{exists ? "Rezyumeni tahrirlash" : "Rezyume yaratish"}</h1>
        {!exists && <p className="muted">Ariza yuborish uchun avval rezyume to'ldiring.</p>}
        {error && <div className="alert alert-error">{error}</div>}
        {success && <div className="alert alert-success">{success}</div>}
        <form onSubmit={handleSubmit}>
          <label>
            To'liq ism
            <input value={form.full_name} onChange={set("full_name")} required minLength={2} maxLength={150} />
          </label>
          <div className="grid-2">
            <label>
              Shahar
              <input value={form.city} onChange={set("city")} required minLength={2} maxLength={100} />
            </label>
            <label>
              Soha
              <input value={form.industry} onChange={set("industry")} required minLength={2} maxLength={100} placeholder="Masalan: IT" />
            </label>
          </div>
          <label>
            Tajriba (yil)
            <input type="number" min="0" max="60" value={form.experience_years} onChange={set("experience_years")} />
          </label>
          <label>
            Tajriba tavsifi
            <textarea value={form.experience} onChange={set("experience")} maxLength={5000} />
          </label>
          <label>
            Ko'nikmalar
            <input value={form.skills} onChange={set("skills")} placeholder="Python, SQL, Ingliz tili" />
            <small className="muted">Vergul bilan ajrating</small>
          </label>
          <label>
            O'zingiz haqingizda
            <textarea value={form.about} onChange={set("about")} maxLength={3000} />
          </label>
          <button className="btn btn-primary" disabled={busy}>
            {busy ? "Saqlanmoqda..." : "Saqlash"}
          </button>
        </form>
      </div>
    </div>
  );
}