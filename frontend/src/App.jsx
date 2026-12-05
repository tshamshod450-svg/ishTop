import { Route, Routes } from "react-router-dom";
import Navbar from "./components/Navbar";
import ProtectedRoute from "./components/ProtectedRoute";
import AdminPanel from "./pages/AdminPanel";
import EmployerDashboard from "./pages/EmployerDashboard";
import Home from "./pages/Home";
import Login from "./pages/Login";
import MyApplications from "./pages/MyApplications";
import Notifications from "./pages/Notifications";
import Placeholder from "./pages/Placeholder";
import Register from "./pages/Register";
import Resume from "./pages/Resume";
import VacancyApplications from "./pages/VacancyApplications";
import VacancyDetail from "./pages/VacancyDetail";
import VacancyForm from "./pages/VacancyForm";

function Guard({ roles, children }) {
  return <ProtectedRoute roles={roles}>{children}</ProtectedRoute>;
}

export default function App() {
  return (
    <>
      <Navbar />
      <main>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />

          <Route path="/vacancies/new" element={<Guard roles={["employer"]}><VacancyForm /></Guard>} />
          <Route path="/vacancies/:id/edit" element={<Guard roles={["employer"]}><VacancyForm /></Guard>} />
          <Route path="/vacancies/:id" element={<VacancyDetail />} />

          <Route path="/resume" element={<Guard roles={["seeker"]}><Resume /></Guard>} />
          <Route path="/my-applications" element={<Guard roles={["seeker"]}><MyApplications /></Guard>} />
          <Route path="/notifications" element={<Guard roles={["seeker"]}><Notifications /></Guard>} />

          <Route path="/employer" element={<Guard roles={["employer"]}><EmployerDashboard /></Guard>} />
          <Route
            path="/employer/vacancies/:id/applications"
            element={<Guard roles={["employer"]}><VacancyApplications /></Guard>}
          />

          <Route path="/admin" element={<Guard roles={["admin"]}><AdminPanel /></Guard>} />
          <Route path="*" element={<Placeholder title="Sahifa topilmadi" />} />
        </Routes>
      </main>
    </>
  );
}