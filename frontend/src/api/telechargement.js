import api from "./api.js";

/**
 * Telecharge un fichier depuis une route protegee par JWT (le simple <a href>
 * ne fonctionne pas ici car il n'envoie pas le token d'autorisation).
 */
export async function telechargerFichier(url, nomFichier) {
  const { data } = await api.get(url, { responseType: "blob" });
  const urlBlob = window.URL.createObjectURL(new Blob([data]));
  const lien = document.createElement("a");
  lien.href = urlBlob;
  lien.download = nomFichier;
  document.body.appendChild(lien);
  lien.click();
  lien.remove();
  window.URL.revokeObjectURL(urlBlob);
}