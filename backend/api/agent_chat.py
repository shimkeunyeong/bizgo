"""
LangChain Agent 기반 통합 챗봇 API
사용자 의도를 AI가 자동 판단하여 적절한 Tool을 선택하는 Agent 시스템
"""
import logging
import uuid
from datetime import datetime
from typing import Optional, Dict, Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from langchain.agents import create_openai_functions_agent, AgentExecutor
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder

from core.state import app_state
from tools.bizgo_tools import (
    SupportProgramSearchTool,
    PersonalizedRecommendationTool, 
    BusinessPlanGeneratorTool,
    GeneralChatTool
)

logger = logging.getLogger(__name__)
router = APIRouter()

# Request/Response 모델
class AgentChatRequest(BaseModel):
    message: str
    user_business: Optional[str] = None  # 사용자 사업 정보 (추천/계획서 작성시 활용)
    session_id: Optional[str] = None

class AgentChatResponse(BaseModel):
    response: str
    tools_used: list  # 실제 사용된 도구들
    session_id: str
    timestamp: str
    suggestions: list

class BizGoAgent:
    """BizGO LangChain Agent 클래스"""
    
    def __init__(self):
        self.agent_executor = None
        # Agent 설정을 지연시킴 (첫 요청 시 설정)
    
    def setup_agent(self):
        """Agent 및 도구 설정"""
        try:
            # OpenAI API 키 확인
            rag_system = app_state.get("rag_system")
            if not rag_system or not rag_system.llm:
                logger.error("LLM이 준비되지 않았습니다.")
                return
            
            # 도구들 설정
            tools = [
                SupportProgramSearchTool(),
                PersonalizedRecommendationTool(),
                BusinessPlanGeneratorTool(),
                GeneralChatTool()
            ]
            
            # Agent 프롬프트 설정
            prompt = ChatPromptTemplate.from_messages([
                ("system", """당신은 정부지원사업 전문 AI 어시스턴트 '비즈고(BizGO)'입니다.

사용자의 요청을 분석하여 가장 적절한 도구를 선택하고 활용하세요:

1. **support_program_search**: 특정 키워드나 분야의 지원사업을 검색할 때
   - 예: "AI 관련 사업", "기술개발 지원", "중소기업 지원" 등

2. **personalized_recommendation**: 사용자의 사업 현황을 바탕으로 맞춤 추천할 때  
   - 예: "우리 회사에 맞는 지원사업 추천해줘"
   - 입력 형식: "사업현황|검색키워드"

3. **business_plan_generator**: 사업계획서 작성을 요청받을 때
   - 예: "사업계획서 써줘", "계획서 초안 작성"
   - 입력 형식: "사업현황|지원사업명|섹션"

4. **general_chat**: 일반적인 대화나 인사, 문의사항 등

**중요한 규칙:**
- 사용자의 요청을 정확히 파악하여 가장 적합한 도구를 선택하세요
- 복합적인 요청의 경우 순서대로 여러 도구를 사용할 수 있습니다
- 도구 사용 시 필요한 정보가 부족하면 사용자에게 추가 정보를 요청하세요
- 항상 친근하고 전문적인 톤으로 대화하세요
- 응답 후에는 관련된 다음 단계를 제안하세요

현재 사용자 사업 정보: {user_business}
"""),
                ("user", "{input}"),
                MessagesPlaceholder(variable_name="agent_scratchpad"),
            ])
            
            # Agent 생성
            agent = create_openai_functions_agent(
                llm=rag_system.llm,
                tools=tools,
                prompt=prompt
            )
            
            # AgentExecutor 생성
            self.agent_executor = AgentExecutor(
                agent=agent,
                tools=tools,
                verbose=True,
                handle_parsing_errors=True,
                max_iterations=5
            )
            
            logger.info("BizGO Agent 설정 완료")
            
        except Exception as e:
            logger.error(f"Agent 설정 중 오류: {e}")
            raise
    
    def chat(self, message: str, user_business: str = None, session_id: str = None) -> Dict[str, Any]:
        """Agent와 대화"""
        # Agent가 설정되지 않았으면 설정 시도
        if not self.agent_executor:
            self.setup_agent()
            
        if not self.agent_executor:
            raise HTTPException(status_code=503, detail="Agent가 준비되지 않았습니다.")
        
        try:
            # Agent 실행
            result = self.agent_executor.invoke({
                "input": message,
                "user_business": user_business or "정보 없음"
            })
            
            # 사용된 도구들 추출 (로그에서)
            tools_used = []  # 실제로는 agent 실행 로그에서 추출 가능
            
            # 제안사항 생성
            suggestions = self._generate_suggestions(message, result['output'])
            
            return {
                "response": result['output'],
                "tools_used": tools_used,
                "suggestions": suggestions
            }
            
        except Exception as e:
            logger.error(f"Agent 실행 중 오류: {e}")
            raise HTTPException(status_code=500, detail=f"Agent 처리 중 오류: {str(e)}")
    
    def _generate_suggestions(self, user_message: str, agent_response: str) -> list:
        """상황에 맞는 제안사항 생성"""
        suggestions = []
        
        # 키워드 기반 제안 생성
        message_lower = user_message.lower()
        
        if any(word in message_lower for word in ["검색", "찾", "알려"]):
            suggestions.extend(["맞춤 추천받기", "사업계획서 작성하기"])
        
        if any(word in message_lower for word in ["추천", "맞는"]):
            suggestions.extend(["사업계획서 작성하기", "다른 분야 검색하기"])
        
        if any(word in message_lower for word in ["사업계획서", "계획서", "작성"]):
            suggestions.extend(["다른 섹션 작성하기", "관련 지원사업 더 찾기"])
        
        # 기본 제안사항
        if not suggestions:
            suggestions = ["지원사업 검색하기", "맞춤 추천받기", "사업계획서 작성하기"]
        
        return suggestions[:3]  # 최대 3개만 반환

# Agent 인스턴스 생성
bizgo_agent = BizGoAgent()

@router.post("/agent-chat", response_model=AgentChatResponse)
async def agent_chat_endpoint(request: AgentChatRequest):
    """
    LangChain Agent 기반 통합 챗봇 API
    
    AI가 사용자 의도를 자동으로 분석하여 적절한 도구를 선택하고 실행합니다:
    - 지원사업 검색
    - 맞춤형 추천  
    - 사업계획서 작성
    - 일반 대화
    
    복합적인 요청도 자동으로 처리 가능합니다.
    """
    session_id = request.session_id or f"agent-session-{uuid.uuid4()}"
    
    logger.info(f"Agent 챗봇 요청: {request.message[:50]}...", extra={"session_id": session_id})
    
    try:
        # Agent와 대화
        result = bizgo_agent.chat(
            message=request.message,
            user_business=request.user_business,
            session_id=session_id
        )
        
        response = AgentChatResponse(
            response=result['response'],
            tools_used=result['tools_used'],
            session_id=session_id,
            timestamp=datetime.now().isoformat(),
            suggestions=result['suggestions']
        )
        
        logger.info(f"Agent 응답 완료", extra={"session_id": session_id})
        return response
        
    except Exception as e:
        logger.error(f"Agent 챗봇 처리 중 오류: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Agent 처리 중 오류가 발생했습니다.")

@router.get("/agent/status")
async def agent_status():
    """Agent 상태 확인"""
    try:
        rag_system = app_state.get("rag_system")
        agent_ready = bizgo_agent.agent_executor is not None
        
        return {
            "agent_ready": agent_ready,
            "rag_system_ready": rag_system is not None,
            "llm_ready": rag_system.llm is not None if rag_system else False,
            "vector_store_ready": rag_system.vector_store is not None if rag_system else False
        }
    except Exception as e:
        logger.error(f"Agent 상태 확인 중 오류: {e}")
        return {"error": str(e)}