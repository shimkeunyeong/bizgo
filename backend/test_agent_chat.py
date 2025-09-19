"""
LangChain Agent 기반 통합 API 테스트
"""
import requests
import json

def test_agent_chat():
    """Agent 챗봇 테스트"""
    
    base_url = "http://127.0.0.1:8000"
    
    # 1. Agent 상태 확인
    print("=== Agent 상태 확인 ===")
    try:
        response = requests.get(f"{base_url}/agent/status")
        print(f"상태: {response.status_code}")
        print(f"응답: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    except Exception as e:
        print(f"상태 확인 실패: {e}")
        return
    
    print("\n" + "="*50)
    
    # 테스트 케이스들
    test_cases = [
        {
            "name": "지원사업 검색 테스트",
            "message": "AI 관련 지원사업 알려줘",
            "user_business": None
        },
        {
            "name": "맞춤형 추천 테스트", 
            "message": "우리 회사에 맞는 지원사업 추천해줘",
            "user_business": "AI 소프트웨어 개발 중소기업"
        },
        {
            "name": "사업계획서 작성 테스트",
            "message": "AI 기술개발 지원사업으로 사업계획서 써줘", 
            "user_business": "딥러닝 기반 이미지 분석 서비스 개발업체"
        },
        {
            "name": "복합 요청 테스트",
            "message": "스마트팩토리 사업 찾아서 추천해줘",
            "user_business": "제조업 자동화 솔루션 개발 회사"
        },
        {
            "name": "일반 대화 테스트",
            "message": "안녕하세요! 정부지원사업에 대해 궁금합니다",
            "user_business": None
        }
    ]
    
    # 각 테스트 케이스 실행
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n=== 테스트 {i}: {test_case['name']} ===")
        
        request_data = {
            "message": test_case["message"],
            "user_business": test_case["user_business"]
        }
        
        try:
            response = requests.post(
                f"{base_url}/agent-chat",
                json=request_data,
                headers={"Content-Type": "application/json"}
            )
            
            print(f"📤 요청: {test_case['message']}")
            if test_case['user_business']:
                print(f"🏢 사업정보: {test_case['user_business']}")
            
            print(f"🔄 응답 코드: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"🤖 AI 응답:\n{result['response']}")
                print(f"🔧 사용된 도구: {result['tools_used']}")
                print(f"💡 제안사항: {result['suggestions']}")
                print(f"🕒 시간: {result['timestamp']}")
            else:
                print(f"❌ 오류: {response.text}")
                
        except Exception as e:
            print(f"❌ 테스트 실패: {e}")
        
        print("-" * 50)

if __name__ == "__main__":
    print("🚀 BizGO Agent 챗봇 테스트 시작")
    print("서버가 http://127.0.0.1:8000 에서 실행 중인지 확인하세요!\n")
    
    test_agent_chat()
    
    print("\n✅ 테스트 완료!")