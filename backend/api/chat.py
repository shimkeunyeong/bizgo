import logging
import uuid
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from core.state import app_state
from tools.bizgo_tools import (
    SupportProgramSearchTool,
    PersonalizedRecommendationTool,
    BusinessPlanGeneratorTool,
    GeneralChatTool
)

# 👈 1. 이 파일에서 사용할 로거 객체를 가져옵니다.
logger = logging.getLogger(__name__)

# APIRouter 객체 생성
router = APIRouter()

# Pydantic 모델
class ChatRequest(BaseModel):
    message: str
    message_type: str
    session_id: Optional[str] = None

def _determine_tool_and_execute(message: str, session_id: str):
    """사용자 메시지를 분석하여 적절한 도구를 선택하고 실행"""
    message_lower = message.lower()

    # 1. 맞춤형 추천 요청 판별
    if any(word in message_lower for word in ["추천", "맞는", "적합한", "우리 회사"]):
        if "|" in message:
            # 이미 형식이 맞춤 (사업현황|검색키워드)
            tool = PersonalizedRecommendationTool()
            return tool._run(message), "personalized_recommendation"
        else:
            return "맞춤형 추천을 위해 '사업현황|검색키워드' 형태로 입력해주세요. 예: 'IT 소프트웨어 개발 중소기업|AI 기술개발'", "general_chat"

    # 2. 사업계획서 작성 요청 판별
    elif any(word in message_lower for word in ["사업계획서", "계획서", "작성", "써줘"]):
        if message.count("|") >= 1:
            # 이미 형식이 맞춤 (사업현황|지원사업명|섹션)
            tool = BusinessPlanGeneratorTool()
            return tool._run(message), "business_plan_generator"
        else:
            return "사업계획서 작성을 위해 '사업현황|지원사업명|섹션' 형태로 입력해주세요. 예: 'IT 소프트웨어 개발 중소기업|AI 기술개발 지원사업|전체'", "general_chat"

    # 3. 지원사업 검색 요청 판별
    elif any(word in message_lower for word in ["검색", "찾", "알려", "지원사업", "사업", "지원"]):
        # 특정 키워드가 포함된 검색 요청
        tool = SupportProgramSearchTool()
        return tool._run(message), "support_program_search"

    # 4. 일반 대화
    else:
        tool = GeneralChatTool()
        return tool._run(message), "general_chat"

def _generate_suggestions(message: str, tool_used: str) -> list:
    """사용된 도구에 따라 적절한 제안사항 생성"""
    if tool_used == "support_program_search":
        return ["맞춤형 추천받기", "사업계획서 작성하기", "다른 분야 검색하기"]
    elif tool_used == "personalized_recommendation":
        return ["사업계획서 작성하기", "다른 지원사업 검색하기", "상세 정보 확인하기"]
    elif tool_used == "business_plan_generator":
        return ["다른 섹션 작성하기", "관련 지원사업 더 찾기", "추천받기"]
    else:
        return ["지원사업 검색하기", "맞춤형 추천받기", "사업계획서 작성하기"]

@router.post("/chat")
def chat_with_bizgo(request: ChatRequest):
    """비즈고 챗봇과 대화 (BizGO Tools 사용)"""

    session_id = request.session_id or f"new-session-{uuid.uuid4()}"
    logger.info(
        "채팅 요청 수신",
        extra={
            "session_id": session_id,
            "message_type": request.message_type,
            "message_length": len(request.message)
        }
    )

    try:
        rag_system = app_state.get("rag_system")
        if not rag_system:
            logger.error("RAG 시스템이 app_state에 존재하지 않습니다.", extra={"session_id": session_id})
            raise HTTPException(status_code=503, detail="RAG 시스템이 준비되지 않았습니다.")

        # 적절한 도구를 선택하고 실행
        ai_answer, tool_used = _determine_tool_and_execute(request.message, session_id)

        logger.info(f"도구 사용 완료: {tool_used}", extra={"session_id": session_id, "response_length": len(ai_answer)})

        # 상황에 맞는 제안사항 생성
        suggestions = _generate_suggestions(request.message, tool_used)

        return {
            "response": ai_answer,
            "session_id": session_id,
            "timestamp": datetime.now().isoformat(),
            "message_type": request.message_type,
            "tool_used": tool_used,
            "suggestions": suggestions,
            "documents": []
        }

    except Exception as e:
        logger.error(
            f"채팅 처리 중 예외 발생: {e}",
            extra={"session_id": session_id},
            exc_info=True
        )
        raise HTTPException(status_code=500, detail="서버 내부에서 오류가 발생했습니다.")
