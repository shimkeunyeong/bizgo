import logging
import re
from datetime import datetime
from typing import Optional, Dict, Any, List
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from core.state import app_state

logger = logging.getLogger(__name__)
router = APIRouter()

class UnifiedChatRequest(BaseModel):
    message: str
    user_business: Optional[str] = None  # 사용자 사업 정보 (옵션)
    session_id: Optional[str] = None
    context: Optional[Dict[str, Any]] = None  # 이전 대화 맥락

class UnifiedChatResponse(BaseModel):
    response: str
    intent: str  # 분석된 사용자 의도
    action_taken: str  # 실행된 액션
    additional_data: Optional[Dict[str, Any]] = None  # 추가 데이터 (검색결과, 추천 등)
    suggestions: List[str]
    session_id: str
    timestamp: str

class IntentAnalyzer:
    """사용자 의도 분석기"""
    
    def __init__(self):
        # 의도별 키워드 패턴
        self.intent_patterns = {
            "search": [
                r"찾아\w*", r"검색\w*", r"알려\w*", r"보여\w*", r"목록", 
                r"사업.*있\w*", r"지원.*뭐", r"어떤.*지원"
            ],
            "recommendation": [
                r"추천\w*", r"맞\w*", r"적합\w*", r"우리.*회사", r"우리.*기업",
                r".*에.*맞\w*", r"어떤.*좋\w*", r"상황.*맞\w*"
            ],
            "business_plan": [
                r"사업계획서", r"계획서", r"작성\w*", r"써\w*", r"초안", 
                r"문서.*만\w*", r"proposal", r"계획.*세\w*"
            ],
            "general_chat": [
                r"안녕", r"감사", r"고마", r"도움", r"설명", r"질문", 
                r"궁금", r"문의", r"상담"
            ]
        }
    
    def analyze_intent(self, message: str, user_business: str = None) -> str:
        """사용자 메시지에서 의도 분석"""
        message_lower = message.lower()
        
        # 사업계획서 관련 키워드 우선 확인
        for pattern in self.intent_patterns["business_plan"]:
            if re.search(pattern, message_lower):
                return "business_plan"
        
        # 추천 관련 키워드 확인
        for pattern in self.intent_patterns["recommendation"]:
            if re.search(pattern, message_lower):
                return "recommendation"
        
        # 검색 관련 키워드 확인
        for pattern in self.intent_patterns["search"]:
            if re.search(pattern, message_lower):
                return "search"
        
        # 사용자 사업 정보가 있으면 추천으로 유도
        if user_business and any(word in message_lower for word in ["지원", "사업", "정부"]):
            return "recommendation"
        
        # 기본적으로 일반 대화
        return "general_chat"

class UnifiedChatService:
    """통합 챗봇 서비스"""
    
    def __init__(self):
        self.intent_analyzer = IntentAnalyzer()
    
    async def process_message(self, request: UnifiedChatRequest) -> UnifiedChatResponse:
        """메시지 처리 및 적절한 액션 실행"""
        
        # 의도 분석
        intent = self.intent_analyzer.analyze_intent(request.message, request.user_business)
        logger.info(f"분석된 의도: {intent}")
        
        # RAG 시스템 가져오기
        rag_system = app_state.get("rag_system")
        if not rag_system:
            raise HTTPException(status_code=503, detail="RAG 시스템이 준비되지 않았습니다.")
        
        session_id = request.session_id or f"unified-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # 의도별 처리
        if intent == "search":
            return await self._handle_search(request, rag_system, session_id)
        
        elif intent == "recommendation":
            return await self._handle_recommendation(request, rag_system, session_id)
        
        elif intent == "business_plan":
            return await self._handle_business_plan(request, rag_system, session_id)
        
        else:  # general_chat
            return await self._handle_general_chat(request, rag_system, session_id)
    
    async def _handle_search(self, request: UnifiedChatRequest, rag_system, session_id: str) -> UnifiedChatResponse:
        """지원사업 검색 처리"""
        try:
            # 벡터 검색 수행
            search_results = rag_system.vector_store.similarity_search(request.message, k=5)
            
            # 검색 결과 포맷팅
            formatted_results = []
            for doc in search_results:
                program = {
                    "id": doc.metadata.get('id', ''),
                    "title": doc.metadata.get('공고명', ''),
                    "department": doc.metadata.get('소관부처', ''),
                    "category": doc.metadata.get('지원분야', ''),
                    "description": doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content
                }
                formatted_results.append(program)
            
            # 자연스러운 응답 생성
            response_text = f"'{request.message}' 관련 지원사업을 {len(formatted_results)}개 찾았습니다.\n\n"
            for i, program in enumerate(formatted_results[:3], 1):
                response_text += f"{i}. **{program['title']}**\n"
                response_text += f"   - 소관부처: {program['department']}\n"
                response_text += f"   - 지원분야: {program['category']}\n\n"
            
            if len(formatted_results) > 3:
                response_text += f"총 {len(formatted_results)}개의 지원사업이 있습니다. 더 자세한 추천을 원하시면 말씀해 주세요."
            
            return UnifiedChatResponse(
                response=response_text,
                intent="search",
                action_taken="support_program_search",
                additional_data={"search_results": formatted_results},
                suggestions=["맞춤형 추천 받기", "사업계획서 작성하기", "다른 분야 검색하기"],
                session_id=session_id,
                timestamp=datetime.now().isoformat()
            )
            
        except Exception as e:
            logger.error(f"검색 처리 중 오류: {e}")
            raise HTTPException(status_code=500, detail="검색 처리 중 오류가 발생했습니다.")
    
    async def _handle_recommendation(self, request: UnifiedChatRequest, rag_system, session_id: str) -> UnifiedChatResponse:
        """맞춤형 추천 처리"""
        try:
            if not request.user_business:
                return UnifiedChatResponse(
                    response="맞춤형 추천을 위해서는 사업 정보가 필요합니다. 예: '저희는 IT 소프트웨어 개발 중소기업입니다'",
                    intent="recommendation",
                    action_taken="business_info_required",
                    suggestions=["사업 정보 입력하기", "일반 검색하기"],
                    session_id=session_id,
                    timestamp=datetime.now().isoformat()
                )
            
            # 사용자 사업과 관련된 지원사업 검색
            search_query = f"{request.user_business} {request.message}"
            search_results = rag_system.vector_store.similarity_search(search_query, k=5)
            
            # 전문가 추천 프롬프트 생성
            programs_text = "\n\n".join([
                f"[사업명] {doc.metadata.get('공고명', '')}\n"
                f"[소관부처] {doc.metadata.get('소관부처', '')}\n"
                f"[지원분야] {doc.metadata.get('지원분야', '')}\n"
                f"[내용] {doc.page_content[:200]}..."
                for doc in search_results
            ])
            
            recommendation_prompt = f"""
당신은 정부지원사업 전문 컨설턴트입니다.
다음 정보를 바탕으로 맞춤형 추천을 해주세요:

[사용자 사업현황]
{request.user_business}

[사용자 요청]
{request.message}

[검색된 지원사업들]
{programs_text}

전문가 관점에서 다음 형식으로 추천해주세요:
1. **가장 적합한 지원사업 1-2개 선정 및 이유**
2. **신청 시 유리한 점**
3. **주의할 점 또는 준비사항**

친근하고 전문적인 톤으로 답변해주세요.
            """
            
            # GPT로 전문가 추천 생성
            recommendation = rag_system.ask(recommendation_prompt, session_id)
            
            return UnifiedChatResponse(
                response=recommendation,
                intent="recommendation",
                action_taken="personalized_recommendation",
                additional_data={"programs": [
                    {
                        "id": doc.metadata.get('id', ''),
                        "title": doc.metadata.get('공고명', ''),
                        "department": doc.metadata.get('소관부처', ''),
                        "category": doc.metadata.get('지원분야', ''),
                    } for doc in search_results
                ]},
                suggestions=["사업계획서 초안 작성", "다른 분야 추천받기", "상세 정보 확인"],
                session_id=session_id,
                timestamp=datetime.now().isoformat()
            )
            
        except Exception as e:
            logger.error(f"추천 처리 중 오류: {e}")
            raise HTTPException(status_code=500, detail="추천 처리 중 오류가 발생했습니다.")
    
    async def _handle_business_plan(self, request: UnifiedChatRequest, rag_system, session_id: str) -> UnifiedChatResponse:
        """사업계획서 작성 처리"""
        try:
            if not request.user_business:
                return UnifiedChatResponse(
                    response="사업계획서 작성을 위해서는 사업 정보가 필요합니다. 사업 현황을 먼저 알려주세요.",
                    intent="business_plan",
                    action_taken="business_info_required",
                    suggestions=["사업 정보 입력하기", "샘플 사업계획서 보기"],
                    session_id=session_id,
                    timestamp=datetime.now().isoformat()
                )
            
            # 관련 지원사업 검색 후 사업계획서 작성
            search_results = rag_system.vector_store.similarity_search(
                f"{request.user_business} 지원사업", k=3
            )
            
            relevant_programs = "\n\n".join([
                f"[지원사업] {doc.metadata.get('공고명', '')}\n"
                f"[소관부처] {doc.metadata.get('소관부처', '')}\n"
                f"[지원분야] {doc.metadata.get('지원분야', '')}\n"
                f"[내용] {doc.page_content[:150]}..."
                for doc in search_results
            ])
            
            # 사업계획서 작성 프롬프트
            business_plan_prompt = f"""
당신은 정부지원사업 전문가이자 사업계획서 작성 전문가입니다.
사용자의 사업 현황을 바탕으로 실제 신청 가능한 정부지원사업에 맞는 사업계획서 초안을 작성해주세요.

[사용자 사업현황]
{request.user_business}

[관련 정부지원사업들]
{relevant_programs}

위 지원사업들을 참고하여 다음 형식으로 전문적인 사업계획서 초안을 작성해주세요:

## 1. 사업 개요
- 사업의 목적과 필요성
- 현재 사업 현황 및 강점

## 2. 사업 내용  
- 주요 추진 활동
- 구체적인 실행 방법
- 혁신성 및 차별화 요소

## 3. 기대효과
- 정량적 성과 목표 (매출, 고용창출 등)
- 정성적 효과 (기술력 향상, 시장 확대 등)

## 4. 추진 계획
- 단계별 추진 일정
- 소요 예산 개요

정부 평가위원이 보기에 설득력 있고 구체적인 내용으로 작성해주세요.
전문 용어는 사용하되 이해하기 쉽게 설명해주세요.
            """
            
            # GPT로 사업계획서 생성
            business_plan = rag_system.ask(business_plan_prompt, session_id)
            
            return UnifiedChatResponse(
                response=business_plan,
                intent="business_plan",
                action_taken="business_plan_generation",
                additional_data={"section": "전체", "format": "초안"},
                suggestions=["특정 섹션 보완하기", "관련 지원사업 찾기", "내용 수정하기"],
                session_id=session_id,
                timestamp=datetime.now().isoformat()
            )
            
        except Exception as e:
            logger.error(f"사업계획서 작성 중 오류: {e}")
            raise HTTPException(status_code=500, detail="사업계획서 작성 중 오류가 발생했습니다.")
    
    async def _handle_general_chat(self, request: UnifiedChatRequest, rag_system, session_id: str) -> UnifiedChatResponse:
        """일반 대화 처리"""
        try:
            # 기존 chat API와 동일한 로직
            ai_answer = rag_system.ask(request.message, session_id)
            
            return UnifiedChatResponse(
                response=ai_answer,
                intent="general_chat",
                action_taken="conversational_response",
                suggestions=["지원사업 검색하기", "맞춤 추천받기", "사업계획서 작성하기"],
                session_id=session_id,
                timestamp=datetime.now().isoformat()
            )
            
        except Exception as e:
            logger.error(f"일반 대화 처리 중 오류: {e}")
            raise HTTPException(status_code=500, detail="대화 처리 중 오류가 발생했습니다.")

# 서비스 인스턴스 생성
unified_chat_service = UnifiedChatService()

@router.post("/unified-chat", response_model=UnifiedChatResponse)
async def unified_chat_endpoint(request: UnifiedChatRequest):
    """
    통합 챗봇 API - 하나의 엔드포인트로 모든 기능 처리
    
    사용자 의도를 자동으로 분석하여:
    - 지원사업 검색
    - 맞춤형 추천  
    - 사업계획서 작성
    - 일반 대화
    """
    logger.info(f"통합 챗봇 요청: {request.message[:50]}...")
    
    try:
        return await unified_chat_service.process_message(request)
    except Exception as e:
        logger.error(f"통합 챗봇 처리 중 오류: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="요청 처리 중 오류가 발생했습니다.")