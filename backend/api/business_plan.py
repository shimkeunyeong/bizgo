import logging
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from core.state import app_state

logger = logging.getLogger(__name__)
router = APIRouter()

class BusinessPlanRequest(BaseModel):
    user_business: str  # 사용자 사업 현황
    selected_program_id: Optional[str] = None  # 선택된 지원사업 ID
    section: Optional[str] = "전체"  # 작성할 섹션 (기본: 전체)
    additional_info: Optional[str] = None  # 추가 정보

class RecommendationRequest(BaseModel):
    user_business: str  # 사용자 사업 현황
    search_query: str   # 검색어

@router.post("/business-plan/generate")
async def generate_business_plan(request: BusinessPlanRequest):
    """사업계획서 초안 생성"""
    
    logger.info(f"사업계획서 생성 요청: {request.section}")
    
    try:
        rag_system = app_state.get("rag_system")
        if not rag_system:
            raise HTTPException(status_code=503, detail="RAG 시스템이 준비되지 않았습니다.")
        
        # 선택된 지원사업 정보 가져오기
        selected_program = ""
        if request.selected_program_id:
            # 벡터DB에서 해당 프로그램 정보 검색 (더 효율적인 방법)
            search_results = rag_system.vector_store.similarity_search(
                f"번호 {request.selected_program_id}", k=10
            )
            for doc in search_results:
                if doc.metadata.get('id') == request.selected_program_id:
                    selected_program = f"""
공고명: {doc.metadata.get('공고명', '')}
소관부처: {doc.metadata.get('소관부처', '')}
지원분야: {doc.metadata.get('지원분야', '')}
신청기간: {doc.metadata.get('신청시작일자', '')} ~ {doc.metadata.get('신청종료일자', '')}
사업내용: {doc.page_content}
                    """
                    break
        
        # 전문가 프롬프트 생성
        expert_prompt = f"""
당신은 정부 지원사업 전문가이자 사업계획서 작성 전문가입니다.
사용자의 사업 현황을 분석하여 가장 적합한 정부 지원사업을 추천하고,
해당 사업의 평가 기준에 맞는 사업계획서 초안을 작성해주세요.

다음 원칙을 따라주세요:
1. 사용자의 사업 특성을 정확히 파악하고 매칭도가 높은 지원사업 추천
2. 정부 정책 방향성과 일치하는 논리적 근거 제시
3. 구체적이고 실행 가능한 사업계획서 내용 작성
4. 평가위원이 납득할 수 있는 전문적 문체 사용
5. 허위 정보 없이 제공된 데이터에 기반한 정확한 정보만 활용

[사용자 사업 현황]
{request.user_business}

[선택된 지원사업]
{selected_program}

[작성 요구사항]
- 섹션: {request.section}
- 해당 지원사업의 평가 기준에 부합하는 내용
- 정부 정책 방향성과의 연계성 강조
- 구체적이고 측정 가능한 목표 및 성과
- 전문적이고 설득력 있는 문체
- 분량: 500-800자 내외

{request.section} 섹션의 사업계획서 초안을 작성해주세요:
        """
        
        # GPT로 사업계획서 초안 생성
        session_id = f"business-plan-{request.selected_program_id or 'general'}"
        business_plan = rag_system.ask(expert_prompt, session_id)
        
        logger.info("사업계획서 초안 생성 완료")
        
        return {
            "section": request.section,
            "content": business_plan,
            "program_id": request.selected_program_id,
            "timestamp": datetime.now().isoformat(),
            "suggestions": [
                "다른 섹션 작성하기",
                "내용 보완하기", 
                "관련 지원사업 더 찾기"
            ]
        }
        
    except Exception as e:
        logger.error(f"사업계획서 생성 중 오류: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="사업계획서 생성 중 오류가 발생했습니다.")

@router.post("/recommendations/personalized")
async def get_personalized_recommendations(request: RecommendationRequest):
    """맞춤형 지원사업 추천"""
    
    logger.info(f"맞춤형 추천 요청: {request.search_query}")
    
    try:
        rag_system = app_state.get("rag_system")
        if not rag_system:
            raise HTTPException(status_code=503, detail="RAG 시스템이 준비되지 않았습니다.")
        
        # 사용자 사업과 관련된 지원사업 검색
        search_results = rag_system.vector_store.similarity_search(
            request.search_query, k=5
        )
        
        # 검색 결과를 문자열로 변환
        programs_text = "\n\n".join([
            f"[사업명] {doc.metadata.get('공고명', '')}\n"
            f"[소관부처] {doc.metadata.get('소관부처', '')}\n"
            f"[지원분야] {doc.metadata.get('지원분야', '')}\n"
            f"[내용] {doc.page_content[:200]}..."
            for doc in search_results
        ])
        
        # 전문가 추천 프롬프트
        recommendation_prompt = f"""
다음 지원사업 정보를 바탕으로 사용자에게 적합한 사업을 추천해주세요:

[사용자 사업 현황]
{request.user_business}

[검색된 지원사업들]
{programs_text}

추천 형식:
1. **추천 지원사업**: [사업명]
2. **추천 이유**: [구체적인 매칭 이유 3가지]
3. **예상 가점 요소**: [사용자 사업의 강점]
4. **주의사항**: [신청 시 고려할 점]

전문가 관점에서 상세하게 추천해주세요:
        """
        
        # GPT로 맞춤형 추천 생성
        session_id = f"recommendation-{hash(request.user_business) % 10000}"
        recommendation = rag_system.ask(recommendation_prompt, session_id)
        
        logger.info("맞춤형 추천 생성 완료")
        
        return {
            "user_business": request.user_business,
            "recommendation": recommendation,
            "programs": [
                {
                    "id": doc.metadata.get('id', ''),
                    "title": doc.metadata.get('공고명', ''),
                    "department": doc.metadata.get('소관부처', ''),
                    "category": doc.metadata.get('지원분야', ''),
                } for doc in search_results
            ],
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"맞춤형 추천 생성 중 오류: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="추천 생성 중 오류가 발생했습니다.")