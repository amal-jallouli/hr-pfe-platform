import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api from "../api/api.js";
import { telechargerFichier } from "../api/telechargement.js";

export default function CandidatesList() {
  const [candidats, setCandidats] = useState([]);
  const [filtres, setFiltres] = useState({ competence: "", ville: "", langue: "" });
  const [collecteEnCours, setCollecteEnCours] = useState(false);
  const [messageCollecte, setMessageCollecte] = useState("");
  const [uploadEnCours, setUploadEnCours] = useState(false);
  const [messageUpload, setMessageUpload] = useState("");
  const [exportEnCours, setExportEnCours] = useState(false);

  function charger() {
    const params = Object.fromEntries(Object.entries(filtres).filter(([, v]) => v));
    const endpoint = Object.keys(params).length ? "/candidats/recherche" : "/candidats";
    api.get(endpoint, { params }).then(({ data }) => setCandidats(data));
  }

  useEffect(() => {
    charger();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function uploaderCv(e) {
    const fichier = e.target.files[0];
    if (!fichier) return;

    setUploadEnCours(true);
    setMessageUpload("");
    const formData = new FormData();
    formData.append("fichier", fichier);

    try {
      await api.post("/candidats/upload", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setMessageUpload(`"${fichier.name}" traite et indexe avec succes.`);
      charger();
    } catch (err) {
      const detail = err.response?.data?.erreur || "Erreur lors du traitement du CV.";
      setMessageUpload(detail);
    } finally {
      setUploadEnCours(false);
      e.target.value = "";
    }
  }

  async function collecterDepuisEmail() {
    setCollecteEnCours(true);
    setMessageCollecte("");
    try {
      const { data } = await api.post("/candidats/collecter-email");
      setMessageCollecte(`${data.nombre_cv_traites} CV traite(s) depuis la boite mail.`);
      charger();
    } catch (err) {
      setMessageCollecte("Erreur de connexion a la boite mail (verifie backend/.env).");
    } finally {
      setCollecteEnCours(false);
    }
  }

  async function exporterExcel() {
    setExportEnCours(true);
    try {
      await telechargerFichier("/candidats/export/excel", "candidats.xlsx");
    } finally {
      setExportEnCours(false);
    }
  }

  async function supprimerCandidat(id, nom) {
    if (!window.confirm(`Supprimer la fiche de ${nom || "ce candidat"} ?`)) return;
    await api.delete(`/candidats/${id}`);
    charger();
  }

  return (
    <div className="page-candidats">
      <h1>Candidats ({candidats.length})</h1>

      <div className="bloc-upload">
        <label htmlFor="upload-cv" className="bouton-upload">
          {uploadEnCours ? "Traitement en cours..." : "Uploader un CV (PDF ou DOCX)"}
        </label>
        <input id="upload-cv" type="file" accept=".pdf,.docx" onChange={uploaderCv} disabled={uploadEnCours} hidden />
        {messageUpload && <p>{messageUpload}</p>}
      </div>

      <button onClick={collecterDepuisEmail} disabled={collecteEnCours}>
        {collecteEnCours ? "Collecte en cours..." : "Collecter les nouveaux CV depuis la boite mail"}
      </button>
      {messageCollecte && <p>{messageCollecte}</p>}

      <div className="barre-filtres">
        <input placeholder="Competence" value={filtres.competence} onChange={(e) => setFiltres({ ...filtres, competence: e.target.value })} />
        <input placeholder="Ville" value={filtres.ville} onChange={(e) => setFiltres({ ...filtres, ville: e.target.value })} />
        <input placeholder="Langue" value={filtres.langue} onChange={(e) => setFiltres({ ...filtres, langue: e.target.value })} />
        <button onClick={charger}>Filtrer</button>
        <button onClick={() => { setFiltres({ competence: "", ville: "", langue: "" }); charger(); }}>Reinitialiser</button>
        <button onClick={exporterExcel} disabled={exportEnCours}>
          {exportEnCours ? "Export en cours..." : "Exporter en Excel"}
        </button>
      </div>

      <table className="tableau-candidats">
        <thead>
          <tr><th>Nom</th><th>Email</th><th>Ville</th><th>Competences</th><th /><th /></tr>
        </thead>
        <tbody>
          {candidats.map((c) => (
            <tr key={c.id}>
              <td>{c.informations_personnelles?.nom || "-"}</td>
              <td>{c.informations_personnelles?.email || "-"}</td>
              <td>{c.informations_personnelles?.ville || "-"}</td>
              <td>{(c.competences_techniques || []).slice(0, 3).join(", ")}</td>
              <td><Link to={`/candidats/${c.id}`}>Voir la fiche</Link></td>
              <td><button onClick={() => supprimerCandidat(c.id, c.informations_personnelles?.nom)}>Supprimer</button></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}