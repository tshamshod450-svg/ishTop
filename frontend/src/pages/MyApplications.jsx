import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import { APP_STATUS, formatDate, placeOf } from "../utils";

export default function MyApplications() {
  const [items, setItems] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api
      .get("/applications/mine")
      .then(setItems)
      .catch((e) => setError(e.message));
  }, []);

  return (
    <div className="container">
      <h1>Arizalarim</h1>
      {error && <div className="alert alert-error">{error}</div>}
      {!items && !error && <p className="muted center">Yuklanmoqda...</p>}
      {items && items.length === 0 && (
        <p className="muted center">
          Hali ariza yubormagansiz. <Link to="/">Vakansiyalarni ko'ring</Link>
        </p>
      )}
      {items &&
        items.map((a) => (
          <div className="card" key={a.id}>
            <div className="row spread">
              <h3>
                <Link to={`/vacancies/${a.vacancy.id}`}>{a.vacancy.title}</Link>
              </h3>
              <span className={`badge badge-${a.status}`}>{APP_STATUS[a.status]}</span>
            </div>
            <div className="muted">
              {a.vacancy.company.name} · {placeOf(a.vacancy)}
            </div>
            {a.message && <p style={{ whiteSpace: "pre-wrap" }}>{a.message}</p>}
            <div className="muted">Yuborilgan: {formatDate(a.created_at)}</div>
          </div>
        ))}
    </div>
  );
}