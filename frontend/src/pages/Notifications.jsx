import { useEffect, useState } from "react";
import { api } from "../api";
import { formatDate } from "../utils";

export default function Notifications() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  function load() {
    api
      .get("/notifications")
      .then(setData)
      .catch((e) => setError(e.message));
  }

  useEffect(load, []);

  async function markRead(id) {
    try {
      await api.post(`/notifications/${id}/read`);
      load();
    } catch (e) {
      setError(e.message);
    }
  }

  async function markAll() {
    try {
      await api.post("/notifications/read-all");
      load();
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <div className="container">
      <div className="row spread">
        <h1>Bildirishnomalar</h1>
        {data && data.unread_count > 0 && (
          <button className="btn btn-outline btn-sm" onClick={markAll}>
            Hammasini o'qilgan deb belgilash ({data.unread_count})
          </button>
        )}
      </div>
      {error && <div className="alert alert-error">{error}</div>}
      {!data && !error && <p className="muted center">Yuklanmoqda...</p>}
      {data && data.items.length === 0 && <p className="muted center">Bildirishnomalar yo'q.</p>}
      {data &&
        data.items.map((n) => (
          <div className="card" key={n.id} style={n.is_read ? { opacity: 0.7 } : { borderColor: "#93c5fd" }}>
            <div className="row spread">
              <span>{n.message}</span>
              <span className="muted">{formatDate(n.created_at)}</span>
            </div>
            {!n.is_read && (
              <button className="btn btn-outline btn-sm" style={{ marginTop: 8 }} onClick={() => markRead(n.id)}>
                O'qildi
              </button>
            )}
          </div>
        ))}
    </div>
  );
}