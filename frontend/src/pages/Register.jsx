import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../AuthContext";

export default function Register() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({ full_name: "", email: "", password: "", role: "seeker" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const set = (key) => (e) => setForm({ ...form, [key]: e.target.value });

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      const me = await register({ ...form, email: form.email.trim(), full_name: form.full_name.trim() });
      navigate(me.role === "seeker" ? "/resume" : "/employer", { replace: true });
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="container narrow">
      <div className="card">
        <h1>Ro'yxatdan o'tish</h1>
        {error && <div className="alert alert-error">{error}</div>}
        <form onSubmit={handleSubmit}>
          <div className="role-choice">
            <label className={form.role === "seeker" ? "active" : ""}>
              <input type="radio" name="role" value="seeker" checked={form.role === "seeker"} onChange={set("role")} />
              Ish izlovchi
            </label>
            <label className={form.role === "employer" ? "active" : ""}>
              <input type="radio" name="role" value="employer" checked={form.role === "employer"} onChange={set("role")} />
              Ish beruvchi
            </label>
          </div>
          <label>
            To'liq ism
            <input value={form.full_name} onChange={set("full_name")} required minLength={2} maxLength={150} />
          </label>
          <label>
            Email
            <input type="email" value={form.email} onChange={set("email")} required autoComplete="email" />
          </label>
          <label>
            Parol
            <input
              type="password"
              value={form.password}
              onChange={set("password")}
              required
              minLength={8}
              maxLength={72}
              autoComplete="new-password"
            />
            <small className="muted">Kamida 8 belgi, harf va raqam bo'lishi kerak</small>
          </label>
          <button className="btn btn-primary btn-block" disabled={busy}>
            {busy ? "Yuborilmoqda..." : "Ro'yxatdan o'tish"}
          </button>
        </form>
        <p className="muted center">
          Hisobingiz bormi? <Link to="/login">Kiring</Link>
        </p>
      </div>
    </div>
  );
}