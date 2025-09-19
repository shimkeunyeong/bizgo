#!/usr/bin/env python3
"""
BizGO 통합 챗봇 대화형 테스트 도구
프론트엔드 없이 터미널에서 챗봇과 실시간 대화할 수 있습니다.
"""

import requests
import json
from datetime import datetime
import sys

class BizGOChatTester:
    def __init__(self, base_url="http://127.0.0.1:8000"):
        self.base_url = base_url
        self.session_id = f"test-session-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        self.user_business = None
        self.conversation_history = []
        
    def set_business_info(self):
        """사업 정보 설정"""
        print("\n💼 사업 정보를 입력해주세요 (더 정확한 추천과 계획서를 위해)")
        print("예: 'IT 소프트웨어 개발 중소기업, 직원 15명, 모바일 앱 전문'")
        print("입력하지 않으려면 엔터를 누르세요.")
        
        business = input("🏢 사업 정보: ").strip()
        if business:
            self.user_business = business
            print(f"✅ 사업 정보 설정됨: {business}")
        else:
            print("ℹ️ 사업 정보 없이 진행합니다.")
    
    def send_message(self, message):
        """메시지 전송"""
        payload = {
            "message": message,
            "session_id": self.session_id
        }
        
        if self.user_business:
            payload["user_business"] = self.user_business
        
        try:
            print("\n🤖 비즈고가 생각중...")
            response = requests.post(
                f"{self.base_url}/unified-chat",
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=30  # 30초 타임아웃
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return {
                    "error": f"HTTP {response.status_code}",
                    "detail": response.text
                }
                
        except requests.exceptions.ConnectionError:
            return {"error": "연결 실패", "detail": "백엔드 서버가 실행중인지 확인해주세요 (python main.py)"}
        except requests.exceptions.Timeout:
            return {"error": "타임아웃", "detail": "요청 시간이 초과되었습니다"}
        except Exception as e:
            return {"error": "요청 오류", "detail": str(e)}
    
    def format_response(self, response_data):
        """응답 포맷팅"""
        if "error" in response_data:
            return f"❌ 오류: {response_data['error']} - {response_data['detail']}"
        
        intent = response_data.get('intent', 'unknown')
        action = response_data.get('action_taken', 'unknown')
        response_text = response_data.get('response', '응답을 받을 수 없습니다.')
        
        # 의도별 이모지 추가
        intent_emoji = {
            'search': '🔍',
            'recommendation': '💡', 
            'business_plan': '📋',
            'general_chat': '💬'
        }
        
        formatted = f"\n{intent_emoji.get(intent, '🤖')} 비즈고 ({intent} → {action}):\n"
        formatted += "─" * 50 + "\n"
        formatted += response_text + "\n"
        
        # 추가 데이터가 있으면 표시
        additional_data = response_data.get('additional_data')
        if additional_data and intent == 'search':
            search_results = additional_data.get('search_results', [])
            if search_results:
                formatted += f"\n📊 총 {len(search_results)}개 지원사업 발견\n"
        
        # 제안사항 표시
        suggestions = response_data.get('suggestions', [])
        if suggestions:
            formatted += "\n💭 다음에 이런 질문을 해보세요:\n"
            for i, suggestion in enumerate(suggestions[:3], 1):
                formatted += f"   {i}. {suggestion}\n"
        
        return formatted
    
    def show_commands(self):
        """사용 가능한 명령어 표시"""
        print("\n" + "="*50)
        print("📖 사용 가능한 명령어:")
        print("  /help    - 이 도움말 표시")
        print("  /business - 사업 정보 변경")
        print("  /history - 대화 기록 보기") 
        print("  /clear   - 화면 지우기")
        print("  /quit    - 종료")
        print("="*50)
        print("\n💡 테스트 예시:")
        print("  • IT 지원사업 찾아줘")
        print("  • 우리 회사에 맞는 지원사업 추천해줘") 
        print("  • 사업계획서 써줘")
        print("  • 안녕하세요")
    
    def show_history(self):
        """대화 기록 표시"""
        print("\n📜 대화 기록:")
        print("─" * 30)
        if not self.conversation_history:
            print("대화 기록이 없습니다.")
        else:
            for i, (user_msg, bot_response) in enumerate(self.conversation_history[-5:], 1):
                print(f"{i}. 👤: {user_msg}")
                intent = bot_response.get('intent', 'unknown')
                print(f"   🤖: [{intent}] {bot_response.get('response', '')[:100]}...")
                print()
    
    def start_chat(self):
        """대화 시작"""
        print("🚀 BizGO 통합 챗봇 테스트 시작!")
        print("=" * 50)
        print("정부 지원사업 검색, 맞춤 추천, 사업계획서 작성이 가능합니다.")
        
        # 서버 연결 테스트
        try:
            test_response = requests.get(f"{self.base_url}/health", timeout=5)
            if test_response.status_code == 200:
                print("✅ 백엔드 서버 연결 성공")
            else:
                print("⚠️ 백엔드 서버 응답 이상")
        except:
            print("❌ 백엔드 서버 연결 실패 - python main.py로 서버를 먼저 실행해주세요")
            return
        
        self.set_business_info()
        self.show_commands()
        
        print(f"\n🎯 세션 ID: {self.session_id}")
        print("대화를 시작하세요! (종료하려면 /quit 입력)")
        
        while True:
            try:
                user_input = input("\n👤 메시지: ").strip()
                
                if not user_input:
                    continue
                    
                # 명령어 처리
                if user_input.startswith('/'):
                    if user_input == '/quit':
                        print("👋 BizGO 챗봇 테스트를 종료합니다!")
                        break
                    elif user_input == '/help':
                        self.show_commands()
                    elif user_input == '/business':
                        self.set_business_info()
                    elif user_input == '/history':
                        self.show_history()
                    elif user_input == '/clear':
                        import os
                        os.system('clear' if os.name == 'posix' else 'cls')
                    else:
                        print("❓ 알 수 없는 명령어입니다. /help로 도움말을 확인하세요.")
                    continue
                
                # 메시지 전송
                response = self.send_message(user_input)
                formatted_response = self.format_response(response)
                print(formatted_response)
                
                # 대화 기록 저장
                if "error" not in response:
                    self.conversation_history.append((user_input, response))
                
            except KeyboardInterrupt:
                print("\n\n👋 Ctrl+C로 종료되었습니다!")
                break
            except EOFError:
                print("\n\n👋 입력이 종료되어 프로그램을 종료합니다!")
                break

def main():
    """메인 함수"""
    import argparse
    
    parser = argparse.ArgumentParser(description='BizGO 통합 챗봇 테스트 도구')
    parser.add_argument('--url', default='http://127.0.0.1:8000', 
                       help='백엔드 서버 URL (기본값: http://127.0.0.1:8000)')
    
    args = parser.parse_args()
    
    tester = BizGOChatTester(base_url=args.url)
    tester.start_chat()

if __name__ == "__main__":
    main()