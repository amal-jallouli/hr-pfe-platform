import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import api from "../api/api.js";
import { telechargerFichier } from "../api/telechargement.js";

export default function CandidateDetail() {
  const { id } = useParams();
  const [candidat, setCandidat] = useState(null);
  const [exportEnCours, setExportEnCours] = useState(false);

  useEffect(() => {
    api.get(`/candidats/${id}`).then(({ data }) => setCandidat(data));
  }, [id]);

  async function exporterPdf() {
    setExportEnCours(true);
    try {
      await telechargerFichier(`/candidats/${id}/export/pdf`, `${id}.pdf`);
    } finally {
      setExportEnCours(false);
    }
  }

  if (!candidat) return <p>Chargement...</p>;
  const infos = candidat.informations_personnelles || {};

  return (
    <div className="page-fiche-candidat">
      <h1>{infos.nom || "Candidat"}</h1>
      <button onClick={exporterPdf} disabled={exportEnCours}>
        {exportEnCours ? "Export en cours..." : "Telecharger la fiche (PDF)"}
      </button>

      <section>
        <h2>Coordonnees</h2>
        <p>Email : {infos.email || "-"}</p>
        <p>Telephone : {infos.telephone || "-"}</p>
        <p>Ville : {infos.ville || "-"}</p>
      </section>

      <section>
        <h2>Competences</h2>
        <p>{(candidat.competences_techniques || []).join(", ") || "-"}</p>
      </section>

      <section>
        <h2>Formation</h2>
        <ul>
          {(candidat.formation || []).map((f, i) => (
            <li key={i}>{f.diplome} - {f.ecole} ({f.date_debut} - {f.date_fin})</li>
          ))}
        </ul>
      </section>

      <section>
        <h2>Experiences</h2>
        <ul>
          {(candidat.experiences || []).map((exp, i) => (
            <li key={i}>
              <strong>{exp.poste}</strong> - {exp.entreprise} ({exp.date_debut} - {exp.date_fin})
              {exp.description && <p className="description-entree">{exp.description}</p>}
            </li>
          ))}
        </ul>
      </section>

      <section>
        <h2>Projets</h2>
        <ul>
          {(candidat.projets || []).map((p, i) => (
            <li key={i}>
              <strong>{p.titre}</strong>{p.technologies && ` — ${p.technologies}`}
              {p.description && <p className="description-entree">{p.description}</p>}
            </li>
          ))}
        </ul>
      </section>

      <section>
        <h2>Langues</h2>
        <p>{(candidat.langues || []).join(", ") || "-"}</p>
      </section>
    </div>
  );
}