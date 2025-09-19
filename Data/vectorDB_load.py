import pickle
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.vectorstores import FAISS

class GovernmentSupportRAG:
    """정부 지원사업 RAG 검색 시스템"""
    
    def __init__(self, faiss_path="government_support_vectordb.faiss", 
                 metadata_path="government_support_metadata.pkl"):
        """
        RAG 시스템 초기화
        
        Args:
            faiss_path: FAISS 인덱스 경로
            metadata_path: 메타데이터 PKL 파일 경로
        """
        print("RAG 시스템 초기화 중...")
        
        # 임베딩 모델 로드
        print("  - 임베딩 모델 로딩...")
        self.embeddings = HuggingFaceEmbeddings(
            model_name="jhgan/ko-sbert-nli",
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )
        
        # FAISS 인덱스 로드
        print("  - FAISS 인덱스 로딩...")
        self.vectorstore = FAISS.load_local(
            faiss_path, 
            self.embeddings
        )
        
        # 메타데이터 로드
        print("  - 메타데이터 로딩...")
        with open(metadata_path, 'rb') as f:
            self.metadata = pickle.load(f)
        
        print("✅ RAG 시스템 준비 완료!\n")
    
    def search(self, query, k=5, score_threshold=0.5):
        """
        사용자 쿼리에 맞는 지원사업 검색
        
        Args:
            query: 사용자 입력 (자연어)
            k: 반환할 결과 수
            score_threshold: 유사도 임계값
            
        Returns:
            검색 결과 리스트
        """
        # 유사도 기반 검색
        results = self.vectorstore.similarity_search_with_score(query, k=k)
        
        # 결과 정리
        formatted_results = []
        for doc, score in results:
            # score가 낮을수록 더 유사함 (거리 기반)
            similarity = 1 - score  # 유사도로 변환
            
            if similarity >= score_threshold:
                result = {
                    '유사도': round(similarity, 3),
                    '공고명': doc.metadata['공고명'],
                    '소관부처': doc.metadata['소관부처'],
                    '사업수행기관': doc.metadata['사업수행기관'],
                    '지원분야': doc.metadata['지원분야'],
                    '신청마감': doc.metadata['신청종료일자'],
                    'URL': doc.metadata['공고상세URL'],
                    '문의처': doc.metadata['문의처']
                }
                formatted_results.append(result)
        
        return formatted_results
    
    def search_by_field(self, field_name, field_value, k=10):
        """
        특정 필드 값으로 필터링하여 검색
        
        Args:
            field_name: 필드명 (예: '지원분야', '소관부처')
            field_value: 필드 값
            k: 반환할 최대 결과 수
            
        Returns:
            필터링된 결과 리스트
        """
        filtered_results = []
        
        for meta in self.metadata:
            if field_name in meta and str(meta[field_name]) == str(field_value):
                filtered_results.append(meta)
                if len(filtered_results) >= k:
                    break
        
        return filtered_results
    
    def generate_business_plan_draft(self, company_info, selected_support):
        """
        사업계획서 초안 생성 (템플릿 기반)
        
        Args:
            company_info: 회사 정보 딕셔너리
            selected_support: 선택된 지원사업 정보
            
        Returns:
            사업계획서 초안 텍스트
        """
        draft = f"""
        ═══════════════════════════════════════════════════════════════
                            사업계획서 초안
        ═══════════════════════════════════════════════════════════════
        
        【지원사업 정보】
        공고명: {selected_support.get('공고명', 'N/A')}
        소관부처: {selected_support.get('소관부처', 'N/A')}
        지원분야: {selected_support.get('지원분야', 'N/A')}
        
        ───────────────────────────────────────────────────────────────
        
        1. 사업 배경
        ───────────────────────────────────────────────────────────────
        
        □ 기업 현황
        {company_info.get('company_description', '귀사의 주요 사업 내용을 작성해주세요.')}
        
        □ 시장 환경 분석
        • 현재 {selected_support.get('지원분야', '해당')} 분야는 급속한 성장을 보이고 있으며,
          정부의 적극적인 지원 정책과 함께 새로운 기회가 창출되고 있습니다.
        • 귀사는 이러한 시장 변화에 능동적으로 대응하여 경쟁력을 강화하고자 합니다.
        
        □ 지원 필요성
        • 본 지원사업을 통해 {company_info.get('main_need', '기술개발 및 사업화')}를 
          추진하여 시장 경쟁력을 확보하고자 합니다.
        
        ───────────────────────────────────────────────────────────────
        
        2. 사업 목표
        ───────────────────────────────────────────────────────────────
        
        □ 단기 목표 (1년 이내)
        • {company_info.get('short_term_goal', '제품/서비스 개발 완료')}
        • 초기 시장 진입 및 고객 확보
        
        □ 중장기 목표 (3년 이내)
        • {company_info.get('long_term_goal', '시장 점유율 확대')}
        • 지속가능한 수익 모델 확립
        
        ───────────────────────────────────────────────────────────────
        
        3. 기술의 필요성
        ───────────────────────────────────────────────────────────────
        
        □ 기술 개발의 당위성
        • {company_info.get('tech_necessity', '현재 시장의 니즈를 충족시키기 위한 혁신적인 기술 개발이 필수적입니다.')}
        
        □ 기술적 차별성
        • 기존 기술 대비 우수한 성능 및 효율성
        • 독자적인 기술력을 바탕으로 한 경쟁 우위 확보
        
        ───────────────────────────────────────────────────────────────
        
        4. 기대효과
        ───────────────────────────────────────────────────────────────
        
        □ 경제적 효과
        • 매출 증대: {company_info.get('expected_revenue', '연 30% 이상 성장 예상')}
        • 고용 창출: {company_info.get('job_creation', '신규 인력 5명 이상 채용 계획')}
        
        □ 기술적 효과
        • 핵심 기술력 확보를 통한 기술 경쟁력 강화
        • 지속적인 R&D 역량 확충
        
        □ 사회적 효과
        • {selected_support.get('지원분야', '해당')} 분야 발전에 기여
        • 산업 생태계 활성화 및 관련 기업과의 협력 강화
        
        ═══════════════════════════════════════════════════════════════
        
        ※ 이 초안은 템플릿이며, 실제 제출 시에는 귀사의 구체적인 정보로 
           수정 및 보완이 필요합니다.
        """
        
        return draft


# 사용 예제
if __name__ == "__main__":
    # RAG 시스템 초기화
    rag = GovernmentSupportRAG()
    
    # 1. 자연어 검색 예제
    print("=" * 60)
    print("1. 자연어 검색 테스트")
    print("=" * 60)
    
    user_query = """
    우리 회사는 AI 기반 의료 진단 소프트웨어를 개발하는 스타트업입니다.
    해외 진출을 준비하고 있는데 수출 관련 지원을 받을 수 있을까요?
    """
    
    results = rag.search(user_query, k=3)
    
    print(f"\n사용자 입력:\n{user_query}")
    print(f"\n검색 결과 (상위 3개):")
    print("-" * 60)
    
    for i, result in enumerate(results, 1):
        print(f"\n[추천 {i}] (유사도: {result['유사도']})")
        print(f"  공고명: {result['공고명']}")
        print(f"  지원분야: {result['지원분야']}")
        print(f"  소관부처: {result['소관부처']}")
        print(f"  신청마감: {result['신청마감']}")
        print(f"  URL: {result['URL']}")
    
    # 2. 사업계획서 초안 생성 예제
    print("\n" + "=" * 60)
    print("2. 사업계획서 초안 생성")
    print("=" * 60)
    
    # 회사 정보 입력
    company_info = {
        'company_description': 'AI 기반 의료 영상 진단 솔루션을 개발하는 기술 스타트업',
        'main_need': 'AI 진단 솔루션의 글로벌 시장 진출',
        'short_term_goal': '미국 FDA 인증 획득 및 초기 시장 진입',
        'long_term_goal': '글로벌 의료 AI 시장 점유율 5% 달성',
        'tech_necessity': 'AI 기술을 통한 진단 정확도 향상 및 의료진 업무 효율화',
        'expected_revenue': '2026년 매출 100억원 달성',
        'job_creation': 'AI 연구원 및 해외 영업 인력 10명 채용'
    }
    
    # 첫 번째 추천 결과를 선택했다고 가정
    if results:
        selected_support = results[0]
        draft = rag.generate_business_plan_draft(company_info, selected_support)
        print(draft)
    
    # 3. 특정 분야별 검색
    print("\n" + "=" * 60)
    print("3. 분야별 검색 테스트")
    print("=" * 60)
    
    field_results = rag.search_by_field('지원분야', '수출', k=3)
    print(f"\n'수출' 분야 지원사업:")
    for i, result in enumerate(field_results[:3], 1):
        print(f"  {i}. {result['공고명']} ({result['소관부처']})")