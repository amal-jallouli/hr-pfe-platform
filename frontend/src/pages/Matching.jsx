import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import api from "../api/api.js";

export default function Matching() {
  const { sujetId } = useParams();
  const [resultats, setResultats] = useState(null);
  const [message, setMessage] = useState("");

  useEffect(() => {
    api.get(`/matching/sujet/${sujetId}`).then(({ data }) => {
      setResultats(data.resultats);
      setMessage(data.message || "");
    });
  }, [sujetId]);

  if (!resultats) return <p>Chargement du matching...</p>;

  return (
    <div className="page-matching">
      <h1>Resultats de correspondance</h1>
      {message && <p>{message}</p>}
      <ol className="liste-matching">
        {resultats.map((r) => (
          <li key={r.candidat_id}>
            <span className="score-matching">{r.score}%</span>
            <span>{r.candidat.informations_personnelles?.nom || r.candidat_id}</span>
            {r.niveau_actuel && <span className="niveau-candidat">{r.niveau_actuel}</span>}
            <Link to={`/candidats/${r.candidat_id}`}>Voir la fiche</Link>
          </li>
        ))}
      </ol>
    </div>
  );
}