import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import re

def scrape_bizinfo_notice(url):
    """
    특정 URL에서 공고의 주요 정보를 스크래핑하는 함수 (Selenium 사용).
    
    Args:
        url (str): 스크래핑할 공고 페이지의 URL.
        
    Returns:
        dict: 스크래핑된 공고 정보를 담은 딕셔너리.
              정보 추출에 실패한 경우 None을 반환.
    """
    # Chrome 옵션 설정 (헤드리스 모드로 실행)
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")

    driver = None
    try:
        # WebDriver 설정
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        
        print(f"🔍 {url} 페이지 접속 중...")
        driver.get(url)
        time.sleep(3)  # 페이지가 완전히 로드될 때까지 넉넉하게 대기
        
        # Selenium으로 페이지 소스를 가져와 BeautifulSoup으로 파싱
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        
        print("✅ 페이지 접속 성공!")
        
        scraped_data = {}
        
        # 가장 안정적인 방법: '사업개요' 텍스트를 포함하는 div를 직접 찾기
        content_tag = soup.find(lambda tag: tag.name == 'div' and '사업개요' in tag.get_text())
        
        if not content_tag:
            print("❗ 경고: '사업개요' 텍스트를 포함하는 콘텐츠 영역을 찾을 수 없습니다.")
            return None

        full_text = content_tag.get_text(strip=True)
        
        # 키워드 위치를 기반으로 각 섹션의 내용 추출
        
        # 1. '사업개요' 추출
        # 첫 번째 키워드 '사업개요'의 시작 인덱스
        overview_start_idx = full_text.find('사업개요')
        # 다음 키워드 '사업신청 방법'의 시작 인덱스
        apply_start_idx = full_text.find('사업신청 방법')
        
        if overview_start_idx != -1:
            if apply_start_idx != -1:
                # '사업개요'와 '사업신청 방법' 사이의 내용 추출
                overview_text = full_text[overview_start_idx + len('사업개요'):apply_start_idx].strip()
            else:
                # '사업신청 방법'이 없으면 '사업개요'부터 끝까지 추출
                overview_text = full_text[overview_start_idx + len('사업개요'):].strip()
            scraped_data['사업개요'] = overview_text
        else:
            scraped_data['사업개요'] = None
            
        # 2. '사업신청 방법' 추출
        # '사업신청 방법'의 시작 인덱스
        apply_start_idx = full_text.find('사업신청 방법')
        # 다음 키워드 '문의처'의 시작 인덱스
        contact_start_idx = full_text.find('문의처')
        
        if apply_start_idx != -1:
            if contact_start_idx != -1:
                # '사업신청 방법'과 '문의처' 사이의 내용 추출
                apply_text = full_text[apply_start_idx + len('사업신청 방법'):contact_start_idx].strip()
            else:
                # '문의처'가 없으면 '사업신청 방법'부터 끝까지 추출
                apply_text = full_text[apply_start_idx + len('사업신청 방법'):].strip()
            scraped_data['사업신청 방법'] = apply_text
        else:
            scraped_data['사업신청 방법'] = None
        
        # 3. '문의처' 추출
        # '문의처'의 시작 인덱스
        contact_start_idx = full_text.find('문의처')
        
        if contact_start_idx != -1:
            # '문의처'부터 끝까지 추출
            contact_text = full_text[contact_start_idx + len('문의처'):].strip()
            scraped_data['문의처'] = contact_text
        else:
            scraped_data['문의처'] = None
        
        return scraped_data
            
    except Exception as e:
        print(f"❌ 예상치 못한 오류: {e}")
        return None
    finally:
        if driver:
            driver.quit()

if __name__ == "__main__":
    # 스크래핑할 공고 페이지 URL
    notice_url = "https://www.bizinfo.go.kr/web/lay1/bbs/S1T122C128/AS/74/view.do?pblancId=PBLN_000000000114404"
    
    # 공고 정보 스크래핑
    data = scrape_bizinfo_notice(notice_url)
    
    if data and any(data.values()): # 데이터가 있고, 하나라도 값이 있으면
        # 딕셔너리를 데이터프레임으로 변환
        df = pd.DataFrame([data])
        
        # CSV 파일로 저장
        try:
            df.to_csv("./data/bizinfo_notice_details.csv", index=False, encoding="utf-8-sig")
            print("\n✅ CSV 파일이 성공적으로 저장되었습니다!")
            print(f"파일명: bizinfo_notice_details.csv")
        except Exception as e:
            print(f"\n❌ CSV 파일 저장 실패: {e}")
    else:
        print("\n데이터를 수집하지 못했습니다. CSV 파일을 생성하지 않습니다.")
