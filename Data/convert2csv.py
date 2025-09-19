import pandas as pd

def convert_excel_to_csv(input_excel_path, output_csv_path):
    """
    Excel 파일을 읽어 CSV 파일로 변환하여 저장합니다.
    
    Args:
        input_excel_path (str): 변환할 Excel 파일의 경로 (.xlsx 또는 .xls).
        output_csv_path (str): 저장할 CSV 파일의 경로.
    """
    try:
        # 1. Excel 파일 읽기
        df = pd.read_excel("./data/grapro.xlsx")
        
        # 2. DataFrame을 CSV 파일로 저장
        # 한글 깨짐을 방지하기 위해 'utf-8-sig' 인코딩을 사용합니다.
        df.to_csv("./data/grapro.csv", index=False, encoding='utf-8-sig')
        
        print(f"✅ 성공적으로 변환되었습니다! '{output_csv_path}' 파일이 생성되었습니다.")
        
    except FileNotFoundError:
        print(f"❌ 오류: 파일이 존재하지 않습니다. 경로를 다시 확인해주세요: '{input_excel_path}'")
    except Exception as e:
        print(f"❌ 변환 중 오류가 발생했습니다: {e}")

# 사용 예시:
if __name__ == "__main__":
    # 변환할 엑셀 파일 경로와 저장할 CSV 파일 경로를 지정하세요.
    input_file = "./data/grapro.xlsx"  # 본인의 파일명으로 변경
    output_file = "./data/grapro.csv"
    
    convert_excel_to_csv(input_file, output_file)