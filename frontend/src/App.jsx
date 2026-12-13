import { Routes, Route, Navigate } from "react-router-dom";
import Navbar from "./components/Navbar.jsx";
import Login from "./pages/Login.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import CandidatesList from "./pages/CandidatesList.jsx";
import CandidateDetail from "./pages/CandidateDetail.jsx";
import SujetsPFE from "./pages/SujetsPFE.jsx";
import Matching from "./pages/Matching.jsx";
import UsersManagement from "./pages/UsersManagement.jsx";

function estConnecte() {
  return Boolean(localStorage.getItem("access_token"));
}

function estAdmin() {
  return localStorage.getItem("user_role") === "admin";
}

function RouteProtegee({ children }) {
  return estConnecte() ? children : <Navigate to="/login" replace />;
}

function RouteAdmin({ children }) {
  if (!estConnecte()) return <Navigate to="/login" replace />;
  return estAdmin() ? children : <Navigate to="/" replace />;
}

export default function App() {
  return (
    <>
      {estConnecte() && <Navbar />}
      <main className="contenu-principal">
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/" element={<RouteProtegee><Dashboard /></RouteProtegee>} />
          <Route path="/candidats" element={<RouteProtegee><CandidatesList /></RouteProtegee>} />
          <Route path="/candidats/:id" element={<RouteProtegee><CandidateDetail /></RouteProtegee>} />
          <Route path="/sujets" element={<RouteProtegee><SujetsPFE /></RouteProtegee>} />
          <Route path="/matching/:sujetId" element={<RouteProtegee><Matching /></RouteProtegee>} />
          <Route path="/utilisateurs" element={<RouteAdmin><UsersManagement /></RouteAdmin>} />
        </Routes>
      </main>
    </>
  );
}