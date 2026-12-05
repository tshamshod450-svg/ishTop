import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../AuthContext";
import { APP_STATUS, EMPLOYMENT, formatDate, formatSalary, placeOf } from "../utils";

export default function VacancyDetail() {
  const { id } = useParams();
  const { user } = useAuth();
  const [vacancy, setVacancy] = useState(null);
  const [error, setError] = useState("");
  const [myApplication, setMyApplication] = useState(null);
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const [applyError, setApplyError] = useState("");
  const [needResume, setNeedResume] = useState(false);

  useEffect(() => {
    setVacancy(null);
    setError("");
    api
      .get(`/vacancies/${id}`)
      .then(setVacancy)
      .catch((e) => setError(e.message));
  }, [id]);

  useEffect(() => {
    if (user?.role !== "seeker") return;
    api
      .get("/applications/mine")
      .then((list) => setMyApplication(list.find((a) => String(a.vacancy.id) === String(id)) || null))
      .catch(() => {});
  }, [id, user]);

  async function handleApply(e) {
    e.preventDefault();
    setApplyError("");
    setNeedResume(false);
    setBusy(true);
    try {
      const created = await api.post("/applications", { vacancy_id: Number(id), message });
      setMyApplication(created);
    } catch (err) {
      setApplyError(err.message);
      if (err.status === 400) setNeedResume(true);
    } finally {
      setBusy(false);
    }
  }

  if (error) {
    return (
      <div className="container">
        <div className="alert alert-error">{error}</div>
        <Link to="/">← Vakansiyalarga qaytish</Link>
      </div>
    );
  }
  if (!vacancy) return <p className="center muted">Yuklanmoqda...</p>;

  const canApply = vacancy.status === "active" && !vacancy.is_blocked;

  return (
    <div className="container">
      <Link to="/">← Vakansiyalarga qaytish</Link>
      <div className="card" style={{ marginTop: 12 }}>
        <h1>{vacancy.title}</h1>
        <div className="muted">
          {vacancy.company.name} · {formatDate(vacancy.created_at)}
        </div>
        <div className="tags">
          <span className="tag">{placeOf(vacancy)}</span>
          <span className="tag">{vacancy.industry}</span>
          <span className="tag">{EMPLOYMENT[vacancy.employment_type]}</span>
          {vacancy.status === "closed" && <span className="badge badge-closed">Yopilgan</span>}
        </div>
        <p>
          <strong>{formatSalary(vacancy.salary_min, vacancy.salary_max)}</strong>
        </p>
        <h2>Tavsif</h2>
        <p style={{ whiteSpace: "pre-wrap" }}>{vacancy.description}</p>
      </div>

      {!user && canApply && (
        <div className="card">
          <p>
            Ariza yuborish uchun <Link to="/login">kiring</Link> yoki <Link to="/register">ro'yxatdan o'ting</Link>.
          </p>
        </div>
      )}

      {user?.role === "seeker" && myApplication && (
        <div className="card">
          <h2>Siz ariza yuborgansiz</h2>
          <p>
            Holati:{" "}
            <span className={`badge badge-${myApplication.status}`}>{APP_STATUS[myApplication.status]}</span>
          </p>
          <Link to="/my-applications">Barcha arizalarim</Link>
        </div>
      )}

      {user?.role === "seeker" && !myApplication && canApply && (
        <form className="card" onSubmit={handleApply}>
          <h2>Ariza yuborish</h2>
          {applyError && (
            <div className="alert alert-error">
              {applyError} {needResume && <Link to="/resume">Rezyume yaratish</Link>}
            </div>
          )}
          <label>
            Ish beruvchiga xabar (ixtiyoriy)
            <textarea value={message} onChange={(e) => setMessage(e.target.value)} maxLength={2000} />
          </label>
          <button className="btn btn-primary" disabled={busy}>
            {busy ? "Yuborilmoqda..." : "Ariza yuborish"}
          </button>
        </form>
      )}
    </div>
  );
}