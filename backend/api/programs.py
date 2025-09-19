from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from core.state import app_state
from services.rag_service import BizGoRAG

router = APIRouter()

class ProgramSearchRequest(BaseModel):
    query: str
    category: Optional[str] = None
    limit: int = 10

class ProgramResult(BaseModel):
    id: str
    title: str
    department: str
    organization: str
    category: str
    description: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    contact: Optional[str] = None
    url: Optional[str] = None

def get_rag_system() -> BizGoRAG:
    return app_state.get("rag_system")

@router.post("/support-programs/search", response_model=Dict[str, Any])
async def search_programs(request: ProgramSearchRequest, rag_system: BizGoRAG = Depends(get_rag_system)):
    if not rag_system or not rag_system.vector_store:
        return {"error": "Vector DB가 준비되지 않았습니다", "results": []}
    
    try:
        # 더 안전한 방법으로 검색 수행
        results = rag_system.vector_store.similarity_search(request.query, k=request.limit)
        
        # 검색 결과를 API 응답 형태로 변환
        formatted_results = []
        for doc in results:
            try:
                metadata = doc.metadata
                # description은 사업개요가 있으면 사용하고, 없으면 page_content에서 추출
                description = metadata.get('사업개요', '')
                if not description:
                    # page_content에서 사업개요 부분 추출
                    content_lines = doc.page_content.strip().split('\n')
                    for line in content_lines:
                        if '사업개요:' in line:
                            description = line.replace('사업개요:', '').strip()
                            break
                    if not description:
                        description = doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content
                
                program = {
                    "id": metadata.get('id', ''),
                    "title": metadata.get('공고명', ''),
                    "department": metadata.get('소관부처', ''),
                    "organization": metadata.get('사업수행기관', ''),
                    "category": metadata.get('지원분야', ''),
                    "description": description,
                    "start_date": metadata.get('신청시작일자', ''),
                    "end_date": metadata.get('신청종료일자', ''),
                    "contact": metadata.get('문의처', ''),
                    "url": metadata.get('공고상세URL', '')
                }
                formatted_results.append(program)
            except Exception as doc_error:
                # 개별 문서 처리 실패 시 로그만 남기고 계속 진행
                print(f"문서 처리 중 오류: {doc_error}")
                continue
        
        return {
            "query": request.query,
            "total": len(formatted_results),
            "results": formatted_results
        }
        
    except Exception as e:
        return {"error": f"검색 중 오류 발생: {str(e)}", "results": []}