import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

# 1. 로깅 설정 함수를 가장 먼저 임포트하고 실행합니다.
from core.logging_config import setup_logging
setup_logging()

from api import chat
from api import programs
from api import business_plan
from api import unified_chat
from api import agent_chat
from services.rag_service import BizGoRAG
from core.state import app_state



# 2. 로거 객체를 가져와 서버 시작/종료 로그를 남깁니다.
logger = logging.getLogger(__name__)


# 👈 3. 서버 시작/종료 시 동작을 정의하는 lifespan 함수
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("BizGO 서버 시작", extra={"event": "server_startup"})
    try:
        logger.info("RAG 시스템 초기화 시작")
        rag_system = BizGoRAG()
        rag_system.setup() # Vector DB 로드
        app_state["rag_system"] = rag_system
        logger.info("RAG 시스템 준비 완료")
    except Exception as e:
        logger.error(f"RAG 시스템 초기화 실패: {str(e)}", exc_info=True, extra={"event": "initialization_failed"})
        # 실제 운영 환경에서는 raise를 통해 서버 시작을 중단시킬 수 있습니다.
        # raise e
    
    yield
    
    logger.info("BizGO 서버 종료", extra={"event": "server_shutdown"})


# FastAPI 앱 생성
app = FastAPI(lifespan=lifespan)

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 라우터들을 메인 앱에 포함
app.include_router(chat.router)
app.include_router(programs.router)
app.include_router(business_plan.router)
app.include_router(unified_chat.router)
app.include_router(agent_chat.router)

# 루트 및 헬스 체크 엔드포인트는 main.py에 유지
@app.get("/")
def read_root():
    return {"message": "BizGO API 서버에 오신 것을 환영합니다!"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}


# python main.py로 실행하기 위한 부분
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)