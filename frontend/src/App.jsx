import { Route, Routes } from "react-router-dom";
import Navbar from "./components/Navbar";
import ProtectedRoute from "./components/ProtectedRoute";
import Login from "./pages/Login";
import Placeholder from "./pages/Placeholder";
import Register from "./pages/Register";

export default function App() {
  return (
    <>
      <Navbar />
      <main>
        <Routes>
          <Route path="/" element={<Placeholder title="Vakansiyalar (qidiruv)" />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route
            path="/resume"
            element={
              <ProtectedRoute roles={["seeker"]}>
                <Placeholder title="Rezyume" />
              </ProtectedRoute>
            }
          />
          <Route
            path="/employer"
            element={
              <ProtectedRoute roles={["employer"]}>
                <Placeholder title="Ish beruvchi paneli" />
              </ProtectedRoute>
            }
          />
          <Route
            path="/admin"
            element={
              <ProtectedRoute roles={["admin"]}>
                <Placeholder title="Admin panel" />
              </ProtectedRoute>
            }
          />
          <Route path="*" element={<Placeholder title="Sahifa topilmadi" />} />
        </Routes>
      </main>
    </>
  );
}