from flask_jwt_extended import get_jwt_identity

from utils.errors import ApiError


def current_user_id():
    return int(get_jwt_identity())


def get_owned_or_404(model, obj_id):
    """Fetch a row only if it belongs to the logged-in user. 404 (not 403) so
    other users' record IDs are not revealed."""
    obj = model.query.filter_by(id=obj_id, user_id=current_user_id()).first()
    if obj is None:
        raise ApiError("Not found", 404)
    return obj
