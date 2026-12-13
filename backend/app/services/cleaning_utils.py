def purger_champs_vides(data):
    """Supprime recursivement les champs vides (None, '', [], {}) d'une structure
    JSON pour garder une sortie propre et coherente."""
    if isinstance(data, dict):
        nettoye = {}
        for cle, valeur in data.items():
            valeur_nettoyee = purger_champs_vides(valeur)
            if valeur_nettoyee not in (None, "", [], {}):
                nettoye[cle] = valeur_nettoyee
        return nettoye
    elif isinstance(data, list):
        return [purger_champs_vides(v) for v in data if purger_champs_vides(v) not in (None, "", [], {})]
    else:
        return data


def normaliser_telephone(numero: str) -> str:
    if not numero:
        return ""
    chiffres = "".join(c for c in numero if c.isdigit() or c == "+")
    return chiffres


def normaliser_ville(ville: str) -> str:
    return ville.strip().title() if ville else ""
