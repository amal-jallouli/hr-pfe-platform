from functools import wraps

from flask import jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt


def role_required(*roles_autorises):
    """Decorateur a placer APRES @jwt_required(). Verifie que le role present
    dans le token (claim 'role', voir auth_routes.login) fait partie des roles
    autorises pour cette route."""

    def decorateur(fonction):
        @wraps(fonction)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            role = get_jwt().get("role")
            if role not in roles_autorises:
                return jsonify({"erreur": "Acces reserve au role: " + ", ".join(roles_autorises)}), 403
            return fonction(*args, **kwargs)

        return wrapper

    return decorateur
