import { useEffect, useState } from "react";
import { BarChart, Bar, LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import api from "../api/api.js";

const TICK = { fontSize: 12, fill: "#64748b" };

export default function Dashboard() {
  const [kpis, setKpis] = useState(null);

  useEffect(() => {
    api.get("/dashboard/kpis").then(({ data }) => setKpis(data));
  }, []);

  if (!kpis) return <p>Chargement...</p>;

  const competencesData = kpis.top_competences.map(([nom, valeur]) => ({ nom, valeur }));
  const evolutionData = kpis.evolution_temporelle.map(([mois, valeur]) => ({ mois, valeur }));
  const sourcesData = Object.entries(kpis.taux_succes_pipeline).map(([source, pourcentage]) => ({ source, pourcentage }));
  const topCompetence = kpis.top_competences[0]?.[0] || "-";
  const topVille = kpis.repartition_villes?.[0]?.[0] || "-";

  return (
    <div className="page-dashboard">
      <h1>Tableau de bord</h1>

      <div className="cartes-kpi">
        <div className="carte-kpi">
          <span className="kpi-valeur">{kpis.total_candidats}</span>
          <span className="kpi-label">Candidats indexes</span>
        </div>
        <div className="carte-kpi">
          <span className="kpi-valeur">{topCompetence}</span>
          <span className="kpi-label">Competence la plus frequente</span>
        </div>
        <div className="carte-kpi">
          <span className="kpi-valeur">{topVille}</span>
          <span className="kpi-label">Ville principale</span>
        </div>
      </div>

      <div className="grille-graphiques">
        {evolutionData.length > 0 && (
          <div className="carte-graphique">
            <h2>Evolution des candidatures recues</h2>
            <ResponsiveContainer width="100%" height={260}>
              <LineChart data={evolutionData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="mois" tick={TICK} />
                <YAxis allowDecimals={false} tick={TICK} />
                <Tooltip />
                <Line type="monotone" dataKey="valeur" stroke="#4f46e5" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        )}

        <div className="carte-graphique">
          <h2>Top 10 competences</h2>
          <ResponsiveContainer width="100%" height={320}>
            <BarChart data={competencesData} layout="vertical">
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
              <XAxis type="number" allowDecimals={false} tick={TICK} />
              <YAxis dataKey="nom" type="category" width={110} tick={TICK} />
              <Tooltip />
              <Bar dataKey="valeur" fill="#4f46e5" radius={[0, 4, 4, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {sourcesData.length > 0 && (
          <div className="carte-graphique">
            <h2>Taux de succes du pipeline d'extraction</h2>
            <ResponsiveContainer width="100%" height={220}>
              <BarChart data={sourcesData} layout="vertical">
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis type="number" unit="%" tick={TICK} />
                <YAxis dataKey="source" type="category" width={90} tick={TICK} />
                <Tooltip />
                <Bar dataKey="pourcentage" fill="#0ea5e9" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}
      </div>
    </div>
  );
}