import logging
import os
from pythonjsonlogger import jsonlogger

def setup_logging():
    """로깅 설정"""
    log_level = os.getenv("LOG_LEVEL", "INFO").upper()
    
    # 로거 설정
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, log_level))
    
    # 기존 핸들러 제거
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
    
    # JSON 포맷터 생성
    formatter = jsonlogger.JsonFormatter(
        '%(asctime)s %(name)s %(levelname)s %(message)s'
    )
    
    # 콘솔 핸들러
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # 파일 핸들러 (선택사항)
    if not os.path.exists("logs"):
        os.makedirs("logs")
    
    file_handler = logging.FileHandler("logs/bizgo.log")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    # FastAPI 관련 로거 레벨 조정
    logging.getLogger("uvicorn").setLevel(logging.INFO)
    logging.getLogger("uvicorn.access").setLevel(logging.INFO)
    
    logger.info("로깅 시스템이 초기화되었습니다", extra={"log_level": log_level})