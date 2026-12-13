import { useEffect, useState } from "react";
import api from "../api/api.js";

const UTILISATEUR_VIDE = { nom: "", email: "", password: "", role: "rh" };

export default function UsersManagement() {
  const [utilisateurs, setUtilisateurs] = useState([]);
  const [formulaire, setFormulaire] = useState(UTILISATEUR_VIDE);
  const [erreur, setErreur] = useState("");

  function charger() {
    api.get("/auth/users").then(({ data }) => setUtilisateurs(data)).catch(() => setErreur("Acces refuse."));
  }

  useEffect(charger, []);

  async function creer(e) {
    e.preventDefault();
    setErreur("");
    try {
      await api.post("/auth/users", formulaire);
      setFormulaire(UTILISATEUR_VIDE);
      charger();
    } catch (err) {
      setErreur(err.response?.data?.erreur || "Erreur lors de la creation.");
    }
  }

  async function changerRole(user, nouveauRole) {
    await api.put(`/auth/users/${user.id}`, { role: nouveauRole });
    charger();
  }

  async function changerStatut(user) {
    await api.put(`/auth/users/${user.id}`, { actif: !user.actif });
    charger();
  }

  async function supprimer(user) {
    if (!window.confirm(`Supprimer le compte de ${user.nom} ?`)) return;
    await api.delete(`/auth/users/${user.id}`);
    charger();
  }

  return (
    <div className="page-utilisateurs">
      <h1>Gestion des comptes</h1>
      {erreur && <p className="message-erreur">{erreur}</p>}

      <form onSubmit={creer} className="formulaire-sujet">
        <h2>Creer un compte</h2>
        <input placeholder="Nom" value={formulaire.nom} onChange={(e) => setFormulaire({ ...formulaire, nom: e.target.value })} required />
        <input type="email" placeholder="Email" value={formulaire.email} onChange={(e) => setFormulaire({ ...formulaire, email: e.target.value })} required />
        <input type="password" placeholder="Mot de passe" value={formulaire.password} onChange={(e) => setFormulaire({ ...formulaire, password: e.target.value })} required />
        <select value={formulaire.role} onChange={(e) => setFormulaire({ ...formulaire, role: e.target.value })}>
          <option value="rh">RH</option>
          <option value="admin">Administrateur</option>
        </select>
        <button type="submit">Creer le compte</button>
      </form>

      <h2>Comptes existants</h2>
      <table className="tableau-candidats">
        <thead>
          <tr><th>Nom</th><th>Email</th><th>Role</th><th>Statut</th><th /></tr>
        </thead>
        <tbody>
          {utilisateurs.map((u) => (
            <tr key={u.id}>
              <td>{u.nom}</td>
              <td>{u.email}</td>
              <td>
                <select value={u.role} onChange={(e) => changerRole(u, e.target.value)}>
                  <option value="rh">RH</option>
                  <option value="admin">Administrateur</option>
                </select>
              </td>
              <td>
                <button onClick={() => changerStatut(u)}>{u.actif ? "Actif" : "Desactive"}</button>
              </td>
              <td>
                <button onClick={() => supprimer(u)}>Supprimer</button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}