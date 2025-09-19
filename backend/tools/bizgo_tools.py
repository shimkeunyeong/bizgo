"""
BizGO Agent Tools - 기존 API 기능들을 LangChain Tool로 변환
"""
import logging
from datetime import datetime

from langchain.tools import BaseTool
from core.state import app_state

logger = logging.getLogger(__name__)


class SupportProgramSearchTool(BaseTool):
    """정부지원사업 검색 도구"""
    
    name: str = "support_program_search"
    description: str = """
    정부지원사업을 검색합니다. 
    사용자가 특정 분야나 키워드로 지원사업을 찾고 싶을 때 사용합니다.
    입력: 검색하고 싶은 키워드나 분야 (예: "AI", "중소기업", "기술개발")
    출력: 관련 지원사업 목록과 상세 정보
    """
    
    def _run(self, query: str) -> str:
        """지원사업 검색 실행"""
        try:
            rag_system = app_state.get("rag_system")
            if not rag_system or not rag_system.vector_store:
                return "오류: 벡터 DB가 준비되지 않았습니다."
            
            # 벡터 검색 수행
            results = rag_system.vector_store.similarity_search(query, k=5)
            
            if not results:
                return f"'{query}' 관련 지원사업을 찾을 수 없습니다."
            
            # 검색 결과 포맷팅
            formatted_results = []
            for i, doc in enumerate(results, 1):
                metadata = doc.metadata
                program_info = f"""
{i}. **{metadata.get('공고명', '제목 없음')}**
   - 소관부처: {metadata.get('소관부처', '정보 없음')}
   - 지원분야: {metadata.get('지원분야', '정보 없음')}
   - 신청기간: {metadata.get('신청시작일자', '')} ~ {metadata.get('신청종료일자', '')}
   - 사업개요: {metadata.get('사업개요', doc.page_content[:150] + '...' if len(doc.page_content) > 150 else doc.page_content)}
   - 문의처: {metadata.get('문의처', '정보 없음')}
                """.strip()
                formatted_results.append(program_info)
            
            result_text = f"'{query}' 관련 지원사업을 {len(results)}개 찾았습니다:\n\n" + "\n\n".join(formatted_results)
            
            logger.info(f"지원사업 검색 완료: {query}, 결과 {len(results)}개")
            return result_text
            
        except Exception as e:
            logger.error(f"지원사업 검색 중 오류: {e}")
            return f"검색 중 오류가 발생했습니다: {str(e)}"
    
    async def _arun(self, query: str) -> str:
        """비동기 실행"""
        return self._run(query)


class PersonalizedRecommendationTool(BaseTool):
    """맞춤형 지원사업 추천 도구"""
    
    name: str = "personalized_recommendation"
    description: str = """
    사용자의 사업 현황을 바탕으로 맞춤형 지원사업을 추천합니다.
    사용자가 자신의 사업에 적합한 지원사업을 추천받고 싶을 때 사용합니다.
    입력: "사업현황|검색키워드" 형태 (예: "IT 소프트웨어 개발 중소기업|AI 기술개발")
    출력: 전문가 관점의 맞춤형 추천 및 신청 전략
    """
    
    def _run(self, input_text: str) -> str:
        """맞춤형 추천 실행"""
        try:
            # 입력 파싱
            if "|" in input_text:
                user_business, search_query = input_text.split("|", 1)
            else:
                return "사업 현황 정보가 필요합니다. '사업현황|검색키워드' 형태로 입력해주세요."
            
            rag_system = app_state.get("rag_system")
            if not rag_system:
                return "오류: RAG 시스템이 준비되지 않았습니다."
            
            # 사용자 사업과 관련된 지원사업 검색
            combined_query = f"{user_business} {search_query}"
            search_results = rag_system.vector_store.similarity_search(combined_query, k=5)
            
            if not search_results:
                return f"'{search_query}' 관련 적합한 지원사업을 찾을 수 없습니다."
            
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
{user_business}

[검색된 지원사업들]
{programs_text}

추천 형식:
1. **가장 적합한 지원사업 1-2개 선정 및 추천 이유**
2. **사용자 사업의 강점과 예상 가점 요소**
3. **신청 시 주의사항 및 준비해야 할 사항**
4. **성공 확률을 높이는 전략**

전문가 관점에서 구체적이고 실무적으로 추천해주세요.
            """
            
            # GPT로 맞춤형 추천 생성
            session_id = f"recommendation-{hash(user_business) % 10000}"
            recommendation = rag_system.ask(recommendation_prompt, session_id)
            
            logger.info(f"맞춤형 추천 완료: {user_business}")
            return recommendation
            
        except Exception as e:
            logger.error(f"맞춤형 추천 중 오류: {e}")
            return f"추천 생성 중 오류가 발생했습니다: {str(e)}"
    
    async def _arun(self, input_text: str) -> str:
        """비동기 실행"""
        return self._run(input_text)


class BusinessPlanGeneratorTool(BaseTool):
    """사업계획서 작성 도구"""
    
    name: str = "business_plan_generator"
    description: str = """
    정부지원사업 신청용 사업계획서 초안을 작성합니다.
    사용자가 특정 지원사업에 대한 사업계획서를 작성하고 싶을 때 사용합니다.
    입력: "사업현황|지원사업명|섹션" 형태 (예: "IT 소프트웨어 개발 중소기업|AI 기술개발 지원사업|전체")
    출력: 전문적인 사업계획서 초안
    """
    
    def _run(self, input_text: str) -> str:
        """사업계획서 생성 실행"""
        try:
            # 입력 파싱
            parts = input_text.split("|")
            if len(parts) < 2:
                return "사업 현황과 지원사업명이 필요합니다. '사업현황|지원사업명|섹션' 형태로 입력해주세요."
            
            user_business = parts[0]
            target_program = parts[1]
            section = parts[2] if len(parts) > 2 else "전체"
            
            rag_system = app_state.get("rag_system")
            if not rag_system:
                return "오류: RAG 시스템이 준비되지 않았습니다."
            
            # 지원사업 정보 검색
            program_results = rag_system.vector_store.similarity_search(target_program, k=3)
            
            selected_program = ""
            if program_results:
                doc = program_results[0]  # 가장 유사한 결과 사용
                selected_program = f"""
공고명: {doc.metadata.get('공고명', '')}
소관부처: {doc.metadata.get('소관부처', '')}
지원분야: {doc.metadata.get('지원분야', '')}
신청기간: {doc.metadata.get('신청시작일자', '')} ~ {doc.metadata.get('신청종료일자', '')}
사업내용: {doc.page_content}
                """.strip()
            
            # 전문가 프롬프트 생성
            expert_prompt = f"""
당신은 정부 지원사업 전문가이자 사업계획서 작성 전문가입니다.
사용자의 사업 현황을 분석하여 해당 지원사업의 평가 기준에 맞는 전문적인 사업계획서 초안을 작성해주세요.

다음 원칙을 따라주세요:
1. 사용자의 사업 특성을 정확히 파악하고 지원사업과의 매칭도 강조
2. 정부 정책 방향성과 일치하는 논리적 근거 제시
3. 구체적이고 실행 가능한 사업계획서 내용 작성
4. 평가위원이 납득할 수 있는 전문적 문체 사용
5. 허위 정보 없이 제공된 데이터에 기반한 정확한 정보만 활용

[사용자 사업 현황]
{user_business}

[대상 지원사업]
{selected_program}

[작성 요구사항]
- 섹션: {section}
- 해당 지원사업의 평가 기준에 부합하는 내용
- 정부 정책 방향성과의 연계성 강조
- 구체적이고 측정 가능한 목표 및 성과
- 전문적이고 설득력 있는 문체
- 분량: 800-1200자 내외

다음 형식으로 {section} 섹션의 사업계획서 초안을 작성해주세요:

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
            """
            
            # GPT로 사업계획서 초안 생성
            session_id = f"business-plan-{hash(target_program) % 10000}"
            business_plan = rag_system.ask(expert_prompt, session_id)
            
            logger.info(f"사업계획서 생성 완료: {target_program}, 섹션: {section}")
            return business_plan
            
        except Exception as e:
            logger.error(f"사업계획서 생성 중 오류: {e}")
            return f"사업계획서 생성 중 오류가 발생했습니다: {str(e)}"
    
    async def _arun(self, input_text: str) -> str:
        """비동기 실행"""
        return self._run(input_text)


class GeneralChatTool(BaseTool):
    """일반 대화 도구"""
    
    name: str = "general_chat"
    description: str = """
    일반적인 대화나 질문에 답변합니다.
    정부지원사업과 직접 관련이 없는 질문이나 인사, 감사 등의 대화에 사용합니다.
    입력: 사용자의 일반적인 질문이나 대화
    출력: 자연스러운 대화 응답
    """
    
    def _run(self, message: str) -> str:
        """일반 대화 실행"""
        try:
            rag_system = app_state.get("rag_system")
            if not rag_system:
                return "안녕하세요! BizGO 챗봇입니다. 정부지원사업 관련 도움이 필요하시면 언제든 말씀해 주세요."
            
            # 기본 대화 처리
            session_id = f"general-chat-{datetime.now().strftime('%Y%m%d%H%M%S')}"
            response = rag_system.ask(message, session_id)
            
            logger.info(f"일반 대화 처리 완료: {message[:30]}...")
            return response
            
        except Exception as e:
            logger.error(f"일반 대화 처리 중 오류: {e}")
            return "죄송합니다. 일시적인 오류가 발생했습니다. 다시 시도해 주세요."
    
    async def _arun(self, message: str) -> str:
        """비동기 실행"""
        return self._run(message)