import { useState } from "react";
import { Link, NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../AuthContext";

const LINKS = {
  seeker: [
    ["/", "Vakansiyalar"],
    ["/resume", "Rezyume"],
    ["/my-applications", "Arizalarim"],
    ["/notifications", "Bildirishnomalar"],
  ],
  employer: [
    ["/", "Vakansiyalar"],
    ["/employer", "Panel"],
    ["/vacancies/new", "Vakansiya yaratish"],
  ],
  admin: [
    ["/", "Vakansiyalar"],
    ["/admin", "Admin panel"],
  ],
};

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [open, setOpen] = useState(false);

  const links = user ? LINKS[user.role] || [] : [["/", "Vakansiyalar"]];

  function handleLogout() {
    logout();
    setOpen(false);
    navigate("/");
  }

  return (
    <header className="navbar">
      <div className="container navbar-inner">
        <Link to="/" className="brand" onClick={() => setOpen(false)}>
          Ish<span>Top</span>
        </Link>
        <button className="menu-btn" onClick={() => setOpen(!open)} aria-label="Menyu">
          ☰
        </button>
        <nav className={`nav-links ${open ? "open" : ""}`}>
          {links.map(([to, label]) => (
            <NavLink key={to} to={to} end={to === "/"} onClick={() => setOpen(false)}>
              {label}
            </NavLink>
          ))}
          {user ? (
            <>
              <span className="nav-user">{user.full_name}</span>
              <button className="btn btn-outline btn-sm" onClick={handleLogout}>
                Chiqish
              </button>
            </>
          ) : (
            <>
              <NavLink to="/login" onClick={() => setOpen(false)}>
                Kirish
              </NavLink>
              <Link to="/register" className="btn btn-primary btn-sm" onClick={() => setOpen(false)}>
                Ro'yxatdan o'tish
              </Link>
            </>
          )}
        </nav>
      </div>
    </header>
  );
}