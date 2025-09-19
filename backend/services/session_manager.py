import uuid
from datetime import datetime
from core.state import app_state

def get_or_create_session(session_id: str | None):
    if not session_id or session_id not in app_state.get('sessions', {}):
        session_id = f"session-{uuid.uuid4()}"
        # AI 개발자가 만든 BizGoChatbot 객체를 세션마다 생성
        # chatbot = BizGoChatbot(...) 
        app_state.setdefault('sessions', {})[session_id] = {"created_at": datetime.now()}
        print(f"새로운 세션 생성: {session_id}")
    return session_id