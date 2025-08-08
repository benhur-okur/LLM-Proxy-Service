from flask import Blueprint, request, jsonify
from flask_security import auth_required, current_user, login_required

from app import db
from app.backend.llm_proxy.models.db_models import Conversation
from app.backend.llm_proxy.models.db_models import Message
from app.backend.llm_proxy.utils.conversations_utils import ConversationsUtils

conversations_bp = Blueprint('conversations_bp', __name__, url_prefix='/conversations')


@conversations_bp.route('', methods=['GET'])
@login_required
def get_user_conversations():
    user_id = int(current_user.get_id())
    response = ConversationsUtils.get_user_conversations(user_id)
    return jsonify(response.__dict__), response.response_code


@conversations_bp.route('', methods=['POST'])
@login_required
def create_conversation():
    user_id = int(current_user.get_id())
    data = request.get_json() or {}
    title = (data.get('title') or '').strip() or "New Conversation"
    response = ConversationsUtils.create_conversation(user_id, title)
    return jsonify(response.__dict__), response.response_code


@conversations_bp.route('/<int:conv_id>', methods=['GET'])
@login_required
def get_conversation(conv_id):
    user_id = int(current_user.get_id())
    conv = Conversation.query.filter_by(id=conv_id, user_id=user_id).first()
    if not conv:
        return jsonify({"msg": "Could not find conversation!"}), 404

    # created_at yerine timestamp üzerinden kronolojik sıralama
    messages = Message.query.\
        filter_by(conversation_id=conv.id).\
        order_by(Message.timestamp.asc()).all()

    msgs = [{
        'id': msg.id,
        'role': msg.sender,          # modelde sender alanı var
        'modelName': msg.model_name,
        'content': msg.content,
        'created_at': msg.timestamp.isoformat()
    } for msg in messages]

    return jsonify({
        'id': conv.id,
        'title': conv.title,
        'messages': msgs,
        'created_at': conv.created_at.isoformat(),
        'updated_at': conv.updated_at.isoformat(),
        'selected_models': conv.selected_models or []
    }), 200


@conversations_bp.route('/<int:conv_id>', methods=['DELETE'])
@login_required
def delete_conversation(conv_id):
    user_id = int(current_user.get_id())
    conv = Conversation.query.filter_by(id=conv_id, user_id=user_id).first()
    if not conv:
        return jsonify({"msg": "Conversation is not found!"}), 404

    # Önce sohbet mesajlarını sil
    message_entities = Message.query.filter_by(conversation_id=conv.id).all()
    if message_entities:
        for message_entity in message_entities:
            db.session.delete(message_entity)
        else:
            db.session.commit()
    else:
        return jsonify({"msg": "Messages are not found!"}), 404

    return jsonify({"msg": "Conversation and the messages are deleted."}), 200


@conversations_bp.route('/last', methods=['GET'])
@login_required
def get_last_conversation():
    user_id = int(current_user.get_id())
    last_conv = Conversation.query.\
        filter_by(user_id=user_id).\
        order_by(Conversation.updated_at.desc()).first()

    if not last_conv:
        return jsonify({}), 404

    return jsonify({
        'id': last_conv.id,
        'title': last_conv.title,
        'created_at': last_conv.created_at.isoformat(),
        'updated_at': last_conv.updated_at.isoformat(),
    }), 200


@conversations_bp.route('/<int:conv_id>/models', methods=['PUT'])
@login_required
def update_conversation_models(conv_id):
    user_id = int(current_user.get_id())
    conv = Conversation.query.filter_by(id=conv_id, user_id=user_id).first()
    if not conv:
        return jsonify({"msg": "Could not find conversation"}), 404

    data = request.get_json() or {}
    models = data.get("models", [])

    if not isinstance(models, list):
        return jsonify({"msg": "Models must be in list format"}), 400

    conv.selected_models = models
    db.session.commit()

    return jsonify({
        "msg": "Models are updated successfully",
        "selected_models": conv.selected_models
    }), 200
