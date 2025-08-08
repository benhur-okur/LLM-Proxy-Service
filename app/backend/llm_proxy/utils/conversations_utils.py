from app import db
from app.backend.llm_proxy.models.app_models import BaseResponse
from app.backend.llm_proxy.models.db_models import Conversation


class ConversationsUtils:
    @staticmethod
    def get_user_conversations(user_id):
        response = BaseResponse()
        try:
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
