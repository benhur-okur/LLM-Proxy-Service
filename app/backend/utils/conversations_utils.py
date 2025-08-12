from app import db
from app.backend.models.app_models import BaseResponse
from app.backend.models.db_models import Conversation, Message
from app.backend.utils.tools import Tools


class ConversationsUtils:
    @staticmethod
    def get_user_conversations(user_id):
        response = BaseResponse()
        try:
            if not (user_id := Tools.parse_int(user_id)):
                response.fail(message="User ID is not valid!", response_code=400)
            else:
                conversations = Conversation.query.\
                    filter(Conversation.user_id == user_id).\
                    order_by(Conversation.updated_at.desc()).all()
                result = [{
                    'id': conv.id,
                    'title': conv.title,
                    'created_at': conv.created_at.isoformat(),
                    'updated_at': conv.updated_at.isoformat()
                } for conv in conversations]
                response.data = result
        except:
            response.fail(message=f"Could not get conversations!")
        return response

    @staticmethod
    def create_conversation(user_id, title):
        response = BaseResponse()
        try:
            if not (user_id := Tools.parse_int(user_id)):
                response.fail(message="User ID is not valid!", response_code=400)
            elif not (title := title.strip()):
                response.fail(message="Title is not valid!", response_code=400)
            else:
                new_conv = Conversation(user_id=user_id,
                                        title=title)
                db.session.add(new_conv)
                db.session.commit()
                response.data = {
                    'id': new_conv.id,
                    'title': new_conv.title,
                    'created_at': new_conv.created_at.isoformat(),
                    'updated_at': new_conv.updated_at.isoformat()
                }
                response.response_code = 201
        except:
            response.fail(message=f"Could not create conversation!")
        return response

    @staticmethod
    def get_conversation(user_id, conv_id):
        response = BaseResponse()
        try:
            if not (user_id := Tools.parse_int(user_id)):
                response.fail(message="User ID is not valid!", response_code=400)
            elif not (conv_id := Tools.parse_int(conv_id)):
                response.fail(message="Conv ID is not valid!", response_code=400)
            else:
                conv = Conversation.query.filter_by(id=conv_id, user_id=user_id).first()
                if not conv:
                    response.fail(message=f"Could not find conversation!", response_code=404)
                else:
                    # created_at yerine timestamp üzerinden kronolojik sıralama
                    messages = Message.query. \
                        filter_by(conversation_id=conv.id). \
                        order_by(Message.timestamp).all()

                    msgs = [{
                        'id': msg.id,
                        'role': msg.sender,  # modelde sender alanı var
                        'modelName': msg.model_name,
                        'content': msg.content,
                        'created_at': msg.timestamp.isoformat()
                    } for msg in messages]

                    response.data = {
                        'id': conv.id,
                        'title': conv.title,
                        'messages': msgs,
                        'created_at': conv.created_at.isoformat(),
                        'updated_at': conv.updated_at.isoformat(),
                        'selected_models': conv.selected_models or []
                    }
        except:
            response.fail(message=f"Could not create conversation!")
        return response
