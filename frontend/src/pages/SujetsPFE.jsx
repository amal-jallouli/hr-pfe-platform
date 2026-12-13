import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api from "../api/api.js";

const SUJET_VIDE = { titre: "", description: "", niveau: "", site: "", duree: "", nombre_stagiaires: 1 };

function texteVersListe(texte) {
  return texte.split(",").map((s) => s.trim()).filter(Boolean);
}

export default function SujetsPFE() {
  const [sujets, setSujets] = useState([]);
  const [panneauOuvert, setPanneauOuvert] = useState(false);
  const [formulaire, setFormulaire] = useState(SUJET_VIDE);
  const [competencesTexte, setCompetencesTexte] = useState("");
  const [notesIA, setNotesIA] = useState("");
  const [genereEnCours, setGenereEnCours] = useState(false);
  const [messageIA, setMessageIA] = useState({ type: "", texte: "" });
  const [messageForm, setMessageForm] = useState("");
  const [recherche, setRecherche] = useState("");

  function charger() {
    api.get("/sujets").then(({ data }) => setSujets(data));
  }

  useEffect(charger, []);

  // Fermeture avec Echap + blocage du defilement de la page derriere le panneau
  useEffect(() => {
    if (!panneauOuvert) return;
    function surTouche(e) {
      if (e.key === "Escape") setPanneauOuvert(false);
    }
    document.addEventListener("keydown", surTouche);
    document.body.style.overflow = "hidden";
    return () => {
      document.removeEventListener("keydown", surTouche);
      document.body.style.overflow = "";
    };
  }, [panneauOuvert]);

  async function genererAvecIA() {
    if (!notesIA.trim()) return;
    setGenereEnCours(true);
    setMessageIA({ type: "", texte: "" });
    try {
      const { data } = await api.post("/sujets/generer-brouillon", { notes: notesIA });
      if (data.erreur) {
        setMessageIA({ type: "erreur", texte: data.erreur });
      } else {
        setFormulaire({
          titre: data.titre || "",
          description: data.description || "",
          niveau: data.niveau || "",
          site: data.site || "",
          duree: data.duree || "",
          nombre_stagiaires: data.nombre_stagiaires || 1,
        });
        setCompetencesTexte((data.competences_requises || []).join(", "));
        setMessageIA({ type: "info", texte: "Brouillon genere : relisez et corrigez les champs ci-dessous avant de valider." });
      }
    } catch (err) {
      setMessageIA({ type: "erreur", texte: "Erreur reseau ou serveur lors de la generation. Reessaie dans un instant." });
    } finally {
      setGenereEnCours(false);
    }
  }

  async function enregistrer(e) {
    e.preventDefault();
    setMessageForm("");
    try {
      await api.post("/sujets", { ...formulaire, competences_requises: texteVersListe(competencesTexte) });
      setFormulaire(SUJET_VIDE);
      setCompetencesTexte("");
      setNotesIA("");
      setMessageIA({ type: "", texte: "" });
      setPanneauOuvert(false);
      charger();
    } catch (err) {
      setMessageForm("Impossible d'enregistrer le sujet. Verifie les champs et reessaie.");
    }
  }

  async function supprimerSujet(id, titre) {
    if (!window.confirm(`Supprimer le sujet "${titre}" ?`)) return;
    await api.delete(`/sujets/${id}`);
    charger();
  }

  const terme = recherche.trim().toLowerCase();
  const sujetsFiltres = sujets.filter((s) => {
    if (!terme) return true;
    return [s.titre, s.description, s.niveau, s.site, ...(s.competences_requises || [])]
      .filter(Boolean)
      .join(" ")
      .toLowerCase()
      .includes(terme);
  });

  return (
    <div className="page-sujets">
      <div className="entete-page">
        <div>
          <h1>Sujets PFE</h1>
          <p className="sous-titre-page">
            {sujets.length} sujet(s) enregistre(s). Lancez la correspondance pour trouver les candidats les plus compatibles.
          </p>
        </div>
        <button className="btn btn-primary btn-lg" onClick={() => setPanneauOuvert(true)}>
          + Ajouter un sujet PFE
        </button>
      </div>

      <div className="barre-outils">
        <input
          className="champ-recherche"
          placeholder="Rechercher un sujet ou une competence..."
          value={recherche}
          onChange={(e) => setRecherche(e.target.value)}
        />
        <span className="compteur">{sujetsFiltres.length} resultat(s)</span>
      </div>

      {sujetsFiltres.length === 0 ? (
        <div className="etat-vide">
          {sujets.length === 0 ? (
            <>
              <p>Aucun sujet pour le moment.</p>
              <button className="btn btn-primary" onClick={() => setPanneauOuvert(true)}>+ Ajouter un sujet PFE</button>
            </>
          ) : (
            "Aucun sujet ne correspond a votre recherche."
          )}
        </div>
      ) : (
        <div className="grille-sujets">
          {sujetsFiltres.map((s) => (
            <article className="sujet-card" key={s.id}>
              <div>
                <h3>{s.titre}</h3>
                <div className="sujet-meta">
                  {s.niveau && <span className="badge badge-indigo">{s.niveau}</span>}
                  {s.duree && <span className="badge">{s.duree}</span>}
                  <span className="badge">{s.nombre_stagiaires} stagiaire(s)</span>
                  {s.site && <span className="badge">{s.site}</span>}
                </div>
              </div>

              <p className="sujet-description">{s.description}</p>

              {(s.competences_requises || []).filter(Boolean).length > 0 && (
                <div className="sujet-competences">
                  {s.competences_requises.filter(Boolean).map((c, i) => (
                    <span className="chip" key={i}>{c}</span>
                  ))}
                </div>
              )}

              <div className="sujet-actions">
                <Link className="btn btn-primary" to={`/matching/${s.id}`}>Lancer la correspondance</Link>
                <button className="btn btn-danger" onClick={() => supprimerSujet(s.id, s.titre)}>Supprimer</button>
              </div>
            </article>
          ))}
        </div>
      )}

      {panneauOuvert && (
        <>
          <div className="overlay" onClick={() => setPanneauOuvert(false)} />
          <aside className="drawer" role="dialog" aria-modal="true" aria-label="Nouveau sujet PFE">
            <div className="drawer-entete">
              <h2>Nouveau sujet PFE</h2>
              <button type="button" className="drawer-fermer" onClick={() => setPanneauOuvert(false)} aria-label="Fermer">
                &times;
              </button>
            </div>

            <div className="drawer-corps">
              <div className="etape">
                <div className="etape-titre">
                  <span className="etape-num">1</span>
                  Brouillon avec l'IA <span className="etape-optionnelle">optionnel</span>
                </div>
                <textarea
                  placeholder="Notes en vrac : niveau, site, duree, nombre de stagiaires, technos attendues, contexte..."
                  value={notesIA}
                  onChange={(e) => setNotesIA(e.target.value)}
                />
                <button type="button" className="btn btn-soft btn-block" onClick={genererAvecIA} disabled={genereEnCours}>
                  {genereEnCours ? "Generation en cours..." : "Generer le brouillon"}
                </button>
                {messageIA.texte && (
                  <p className={messageIA.type === "erreur" ? "message-erreur" : "message-info"}>{messageIA.texte}</p>
                )}
              </div>

              <div className="separateur" />

              <form id="form-sujet" className="etape" onSubmit={enregistrer}>
                <div className="etape-titre">
                  <span className="etape-num">2</span>
                  Verifier et valider
                </div>

                <div className="formulaire-champs">
                  <div className="champ champ-large">
                    <label htmlFor="sujet-titre">Titre</label>
                    <input id="sujet-titre" value={formulaire.titre} onChange={(e) => setFormulaire({ ...formulaire, titre: e.target.value })} required />
                  </div>
                  <div className="champ champ-large">
                    <label htmlFor="sujet-description">Description</label>
                    <textarea id="sujet-description" value={formulaire.description} onChange={(e) => setFormulaire({ ...formulaire, description: e.target.value })} required />
                  </div>
                  <div className="champ">
                    <label htmlFor="sujet-niveau">Niveau</label>
                    <input id="sujet-niveau" placeholder="Ingenieur, Licence..." value={formulaire.niveau} onChange={(e) => setFormulaire({ ...formulaire, niveau: e.target.value })} />
                  </div>
                  <div className="champ">
                    <label htmlFor="sujet-site">Site</label>
                    <input id="sujet-site" value={formulaire.site} onChange={(e) => setFormulaire({ ...formulaire, site: e.target.value })} />
                  </div>
                  <div className="champ">
                    <label htmlFor="sujet-duree">Duree</label>
                    <input id="sujet-duree" placeholder="ex : 4 mois" value={formulaire.duree} onChange={(e) => setFormulaire({ ...formulaire, duree: e.target.value })} />
                  </div>
                  <div className="champ">
                    <label htmlFor="sujet-stagiaires">Nombre de stagiaires</label>
                    <input
                      id="sujet-stagiaires"
                      type="number"
                      min="1"
                      value={formulaire.nombre_stagiaires}
                      onChange={(e) => setFormulaire({ ...formulaire, nombre_stagiaires: parseInt(e.target.value, 10) || 1 })}
                    />
                  </div>
                  <div className="champ champ-large">
                    <label htmlFor="sujet-competences">Competences requises (separees par des virgules)</label>
                    <input id="sujet-competences" placeholder="Python, TensorFlow, OpenCV..." value={competencesTexte} onChange={(e) => setCompetencesTexte(e.target.value)} />
                  </div>
                </div>

                {messageForm && <p className="message-erreur">{messageForm}</p>}
              </form>
            </div>

            <div className="drawer-pied">
              <button type="button" className="btn" onClick={() => setPanneauOuvert(false)}>Annuler</button>
              <button type="submit" form="form-sujet" className="btn btn-primary">Valider le sujet</button>
            </div>
          </aside>
        </>
      )}
    </div>
  );
}