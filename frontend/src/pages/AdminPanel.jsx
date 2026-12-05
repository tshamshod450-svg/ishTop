import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../AuthContext";
import Pagination from "../components/Pagination";
import { ROLE_LABELS } from "../utils";

function Stats() {
  const [s, setS] = useState(null);
  useEffect(() => {
    api.get("/admin/stats").then(setS).catch(() => {});
  }, []);
  if (!s) return null;
  const items = [
    ["Foydalanuvchilar", s.users_total],
    ["Ish izlovchilar", s.seekers],
    ["Ish beruvchilar", s.employers],
    ["Vakansiyalar", s.vacancies_total],
    ["Faol vakansiyalar", s.vacancies_active],
    ["Bloklangan vakansiyalar", s.vacancies_blocked],
    ["Arizalar", s.applications_total],
    ["Qabul qilingan", s.applications_accepted],
  ];
  return (
    <div className="stats">
      {items.map(([label, value]) => (
        <div className="stat" key={label}>
          <b>{value}</b>
          <span className="muted">{label}</span>
        </div>
      ))}
    </div>
  );
}

function Users() {
  const { user: me } = useAuth();
  const [q, setQ] = useState("");
  const [query, setQuery] = useState("");
  const [page, setPage] = useState(1);
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  function load() {
    api
      .get("/admin/users", { q: query, page, page_size: 10 })
      .then(setData)
      .catch((e) => setError(e.message));
  }

  useEffect(load, [query, page]);

  async function act(u, action) {
    setError("");
    if (action === "delete" && !window.confirm(`${u.email} o'chirilsinmi? Bu qaytarilmaydi.`)) return;
    try {
      if (action === "delete") await api.del(`/admin/users/${u.id}`);
      else await api.post(`/admin/users/${u.id}/${action}`);
      load();
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <div className="card">
      <h2>Foydalanuvchilar</h2>
      <form
        className="row"
        onSubmit={(e) => {
          e.preventDefault();
          setPage(1);
          setQuery(q);
        }}
      >
        <input style={{ marginTop: 0, flex: 1 }} value={q} onChange={(e) => setQ(e.target.value)} placeholder="Email yoki ism" />
        <button className="btn btn-primary btn-sm">Qidirish</button>
      </form>
      {error && <div className="alert alert-error" style={{ marginTop: 10 }}>{error}</div>}
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Ism</th>
              <th>Email</th>
              <th>Rol</th>
              <th>Holat</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {data?.items.map((u) => (
              <tr key={u.id}>
                <td>{u.full_name}</td>
                <td>{u.email}</td>
                <td>{ROLE_LABELS[u.role]}</td>
                <td>
                  <span className={`badge ${u.is_active ? "badge-active" : "badge-blocked"}`}>
                    {u.is_active ? "Faol" : "Bloklangan"}
                  </span>
                </td>
                <td>
                  {u.role !== "admin" && u.id !== me.id && (
                    <div className="row">
                      <button className="btn btn-outline btn-sm" onClick={() => act(u, u.is_active ? "block" : "unblock")}>
                        {u.is_active ? "Bloklash" : "Blokdan chiqarish"}
                      </button>
                      <button className="btn btn-danger btn-sm" onClick={() => act(u, "delete")}>
                        O'chirish
                      </button>
                    </div>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {data && <Pagination page={data.page} pages={data.pages} onChange={setPage} />}
    </div>
  );
}

function Vacancies() {
  const [page, setPage] = useState(1);
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  function load() {
    api
      .get("/admin/vacancies", { page, page_size: 10 })
      .then(setData)
      .catch((e) => setError(e.message));
  }

  useEffect(load, [page]);

  async function act(v, action) {
    setError("");
    if (action === "delete" && !window.confirm(`"${v.title}" o'chirilsinmi? Bu qaytarilmaydi.`)) return;
    try {
      if (action === "delete") await api.del(`/admin/vacancies/${v.id}`);
      else await api.post(`/admin/vacancies/${v.id}/${action}`);
      load();
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <div className="card">
      <h2>Vakansiyalar moderatsiyasi</h2>
      {error && <div className="alert alert-error">{error}</div>}
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Lavozim</th>
              <th>Kompaniya</th>
              <th>Holat</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {data?.items.map((v) => (
              <tr key={v.id}>
                <td>
                  <Link to={`/vacancies/${v.id}`}>{v.title}</Link>
                </td>
                <td>{v.company.name}</td>
                <td>
                  <span className={`badge ${v.is_blocked ? "badge-blocked" : `badge-${v.status}`}`}>
                    {v.is_blocked ? "Bloklangan" : v.status === "active" ? "Faol" : "Yopiq"}
                  </span>
                </td>
                <td>
                  <div className="row">
                    <button className="btn btn-outline btn-sm" onClick={() => act(v, v.is_blocked ? "unblock" : "block")}>
                      {v.is_blocked ? "Blokdan chiqarish" : "Bloklash"}
                    </button>
                    <button className="btn btn-danger btn-sm" onClick={() => act(v, "delete")}>
                      O'chirish
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {data && <Pagination page={data.page} pages={data.pages} onChange={setPage} />}
    </div>
  );
}

export default function AdminPanel() {
  return (
    <div className="container">
      <h1>Admin panel</h1>
      <Stats />
      <Users />
      <Vacancies />
    </div>
  );
}