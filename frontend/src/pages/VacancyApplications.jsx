import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api";
import { APP_STATUS, formatDate } from "../utils";

export default function VacancyApplications() {
  const { id } = useParams();
  const [items, setItems] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api
      .get(`/applications/vacancy/${id}`)
      .then(setItems)
      .catch((e) => setError(e.message));
  }, [id]);

  async function changeStatus(appId, status) {
    setError("");
    try {
      const updated = await api.patch(`/applications/${appId}/status`, { status });
      setItems((list) => list.map((a) => (a.id === appId ? updated : a)));
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <div className="container">
      <Link to="/employer">← Panelga qaytish</Link>
      <h1 style={{ marginTop: 12 }}>Kelgan arizalar</h1>
      {error && <div className="alert alert-error">{error}</div>}
      {!items && !error && <p className="muted center">Yuklanmoqda...</p>}
      {items && items.length === 0 && <p className="muted center">Hali ariza kelmagan.</p>}
      {items &&
        items.map((a) => {
          const r = a.seeker.resume;
          return (
            <div className="card" key={a.id}>
              <div className="row spread">
                <h3>{a.seeker.full_name}</h3>
                <span className={`badge badge-${a.status}`}>{APP_STATUS[a.status]}</span>
              </div>
              <div className="muted">
                {a.seeker.email} · {formatDate(a.created_at)}
              </div>
              {a.message && <p style={{ whiteSpace: "pre-wrap" }}>{a.message}</p>}
              {r ? (
                <div style={{ marginTop: 8 }}>
                  <div className="tags">
                    <span className="tag">{r.city}</span>
                    <span className="tag">{r.industry}</span>
                    <span className="tag">Tajriba: {r.experience_years} yil</span>
                  </div>
                  {r.skills.length > 0 && (
                    <div className="tags">
                      {r.skills.map((s) => (
                        <span className="tag" key={s}>
                          {s}
                        </span>
                      ))}
                    </div>
                  )}
                  {r.experience && <p style={{ whiteSpace: "pre-wrap" }}>{r.experience}</p>}
                  {r.about && <p className="muted" style={{ whiteSpace: "pre-wrap" }}>{r.about}</p>}
                </div>
              ) : (
                <p className="muted">Rezyume yo'q.</p>
              )}
              <label style={{ marginTop: 10, maxWidth: 260 }}>
                Holatni o'zgartirish
                <select value={a.status} onChange={(e) => changeStatus(a.id, e.target.value)}>
                  {Object.entries(APP_STATUS).map(([value, label]) => (
                    <option key={value} value={value}>
                      {label}
                    </option>
                  ))}
                </select>
              </label>
            </div>
          );
        })}
    </div>
  );
}