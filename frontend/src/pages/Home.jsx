import { useEffect, useState } from "react";
import { api } from "../api";
import Pagination from "../components/Pagination";
import VacancyCard from "../components/VacancyCard";
import { EMPLOYMENT } from "../utils";

const EMPTY = { q: "", city: "", industry: "", is_remote: "", employment_type: "", salary_from: "" };

export default function Home() {
  const [draft, setDraft] = useState(EMPTY);
  const [filters, setFilters] = useState(EMPTY);
  const [sort, setSort] = useState("newest");
  const [page, setPage] = useState(1);
  const [data, setData] = useState(null);
  const [options, setOptions] = useState({ cities: [], industries: [] });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get("/vacancies/filters").then(setOptions).catch(() => {});
  }, []);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError("");
    api
      .get("/vacancies", { ...filters, sort, page, page_size: 10 })
      .then((d) => {
        if (!cancelled) setData(d);
      })
      .catch((e) => {
        if (!cancelled) setError(e.message);
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [filters, sort, page]);

  const set = (key) => (e) => setDraft({ ...draft, [key]: e.target.value });

  function handleSearch(e) {
    e.preventDefault();
    setPage(1);
    setFilters(draft);
  }

  function handleReset() {
    setDraft(EMPTY);
    setFilters(EMPTY);
    setPage(1);
  }

  return (
    <div className="container">
      <h1>Ish toping</h1>

      <form className="card" onSubmit={handleSearch}>
        <label>
          Qidiruv
          <input
            value={draft.q}
            onChange={set("q")}
            placeholder="Lavozim, kompaniya yoki kalit so'z"
            maxLength={100}
          />
        </label>
        <div className="grid-2">
          <label>
            Shahar
            <select value={draft.city} onChange={set("city")}>
              <option value="">Hammasi</option>
              {options.cities.map((c) => (
                <option key={c} value={c}>
                  {c}
                </option>
              ))}
            </select>
          </label>
          <label>
            Soha
            <select value={draft.industry} onChange={set("industry")}>
              <option value="">Hammasi</option>
              {options.industries.map((i) => (
                <option key={i} value={i}>
                  {i}
                </option>
              ))}
            </select>
          </label>
          <label>
            Ish turi
            <select value={draft.employment_type} onChange={set("employment_type")}>
              <option value="">Hammasi</option>
              {Object.entries(EMPLOYMENT).map(([value, label]) => (
                <option key={value} value={value}>
                  {label}
                </option>
              ))}
            </select>
          </label>
          <label>
            Format
            <select value={draft.is_remote} onChange={set("is_remote")}>
              <option value="">Hammasi</option>
              <option value="true">Masofaviy</option>
              <option value="false">Ofisda</option>
            </select>
          </label>
          <label>
            Maosh (so'mdan kam bo'lmagan)
            <input type="number" min="0" step="100000" value={draft.salary_from} onChange={set("salary_from")} />
          </label>
        </div>
        <div className="row">
          <button className="btn btn-primary">Qidirish</button>
          <button type="button" className="btn btn-outline" onClick={handleReset}>
            Tozalash
          </button>
        </div>
      </form>

      <div className="row spread" style={{ marginBottom: 12 }}>
        <span className="muted">{data ? `Topildi: ${data.total} ta vakansiya` : ""}</span>
        <label style={{ margin: 0 }}>
          <select
            value={sort}
            onChange={(e) => {
              setSort(e.target.value);
              setPage(1);
            }}
            style={{ marginTop: 0 }}
          >
            <option value="newest">Avval yangilari</option>
            <option value="oldest">Avval eskilari</option>
            <option value="salary_desc">Maosh: yuqoridan pastga</option>
            <option value="salary_asc">Maosh: pastdan yuqoriga</option>
          </select>
        </label>
      </div>

      {error && <div className="alert alert-error">{error}</div>}
      {loading && !data && <p className="muted center">Yuklanmoqda...</p>}
      {data && data.items.length === 0 && <p className="muted center">Hech narsa topilmadi. Filtrlarni o'zgartirib ko'ring.</p>}
      {data && data.items.map((v) => <VacancyCard key={v.id} vacancy={v} />)}
      {data && <Pagination page={data.page} pages={data.pages} onChange={setPage} />}
    </div>
  );
}