import { NavLink, useNavigate } from "react-router-dom";

export default function Navbar() {
  const navigate = useNavigate();
  const role = localStorage.getItem("user_role");

  function deconnexion() {
    localStorage.removeItem("access_token");
    localStorage.removeItem("user_role");
    navigate("/login");
  }

  return (
    <nav className="navbar">
      <div className="navbar-titre">
        <span className="navbar-logo">RH</span>
        <div>
          <strong>Plateforme RH</strong>
          <small>Candidatures PFE</small>
        </div>
      </div>
      <div className="navbar-liens">
        <NavLink to="/" end>Tableau de bord</NavLink>
        <NavLink to="/candidats">Candidats</NavLink>
        <NavLink to="/sujets">Sujets PFE</NavLink>
        {role === "admin" && <NavLink to="/utilisateurs">Comptes</NavLink>}
        <button onClick={deconnexion}>Deconnexion</button>
      </div>
    </nav>
  );
}