import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup

def scrape_bizinfo_notice(url):
    """
    특정 URL에서 공고의 주요 정보를 스크래핑하는 함수 (Selenium 사용).
    제공된 원본 함수와 동일합니다.
    """
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev_shm_usage")

    driver = None
    try:
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        
        print(f"🔍 {url} 페이지 접속 중...")
        driver.get(url)
        time.sleep(3)
        
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        
        print("✅ 페이지 접속 성공!")
        
        scraped_data = {}
        content_tag = soup.find(lambda tag: tag.name == 'div' and '사업개요' in tag.get_text())
        
        if not content_tag:
            print("❗ 경고: '사업개요' 텍스트를 포함하는 콘텐츠 영역을 찾을 수 없습니다.")
            return None

        full_text = content_tag.get_text(strip=True)
        
        # 1. '사업개요' 추출
        overview_start_idx = full_text.find('사업개요')
        apply_start_idx = full_text.find('사업신청 방법')
        
        if overview_start_idx != -1:
            if apply_start_idx != -1:
                overview_text = full_text[overview_start_idx + len('사업개요'):apply_start_idx].strip()
            else:
                overview_text = full_text[overview_start_idx + len('사업개요'):].strip()
            scraped_data['사업개요'] = overview_text
        else:
            scraped_data['사업개요'] = None
            
        # 2. '사업신청 방법' 추출
        apply_start_idx = full_text.find('사업신청 방법')
        contact_start_idx = full_text.find('문의처')
        
        if apply_start_idx != -1:
            if contact_start_idx != -1:
                apply_text = full_text[apply_start_idx + len('사업신청 방법'):contact_start_idx].strip()
            else:
                apply_text = full_text[apply_start_idx + len('사업신청 방법'):].strip()
            scraped_data['사업신청 방법'] = apply_text
        else:
            scraped_data['사업신청 방법'] = None
        
        # 3. '문의처' 추출
        contact_start_idx = full_text.find('문의처')
        
        if contact_start_idx != -1:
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

def process_and_enrich_data(input_csv_path, output_csv_path):
    """
    기존 CSV 파일의 URL을 사용하여 웹 크롤링 후,
    새로운 열을 추가하여 데이터를 보강하고 새 파일로 저장합니다.
    
    Args:
        input_csv_path (str): 원본 CSV 파일 경로.
        output_csv_path (str): 보강된 데이터를 저장할 CSV 파일 경로.
    """
    try:
        # CSV 파일 읽기 (헤더가 있는 경우 names 옵션 없이 사용)
        df = pd.read_csv(input_csv_path)
        
        # 새로운 열 추가
        df['사업개요'] = ''
        df['사업신청 방법'] = ''
        df['문의처'] = ''
        
        # 테스트 : 첫 5개 행만 순회하며 데이터 추출 및 보강
        # for index, row in df.head(5).iterrows():
        for index, row in df.iterrows():
            url = row['공고상세URL']
            print(f"\n--- {index+1}번째 행 처리 중: {url} ---")
            
            # 스크래핑 함수 호출
            scraped_data = scrape_bizinfo_notice(url)
            
            if scraped_data:
                # 추출된 데이터를 해당 행의 새 열에 할당
                df.loc[index, '사업개요'] = scraped_data.get('사업개요', '')
                df.loc[index, '사업신청 방법'] = scraped_data.get('사업신청 방법', '')
                df.loc[index, '문의처'] = scraped_data.get('문의처', '')
                print("✅ 데이터 보강 완료!")
            else:
                print("❗ 데이터 추출에 실패했습니다. 해당 행은 비어 있습니다.")
                
        # 보강된 DataFrame을 새로운 CSV 파일로 저장
        df.to_csv(output_csv_path, index=False, encoding='utf-8-sig')
        
        print(f"\n✨ 모든 작업이 완료되었습니다!")
        print(f"새로운 파일이 성공적으로 저장되었습니다: '{output_csv_path}'")
        
    except FileNotFoundError:
        print(f"❌ 오류: 원본 CSV 파일이 존재하지 않습니다. 경로를 확인해주세요: '{input_csv_path}'")
    except Exception as e:
        print(f"❌ 전체 프로세스 중 오류가 발생했습니다: {e}")

if __name__ == "__main__":
    # 사용 예시:
    # 1. original_file : 원래의 csv 파일
    # 2. output_file : 새로 생성된 csv 파일
    original_file = "./data/grapro.csv"
    output_file = "./data/grapro2.csv"
    
    process_and_enrich_data(original_file, output_file)
