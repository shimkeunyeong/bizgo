import pandas as pd
import numpy as np
import json
import pickle
from datetime import datetime
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.vectorstores import FAISS
from langchain.docstore.document import Document

# 1. 데이터 로드
print("1. CSV 파일 로딩 중...")
df = pd.read_csv('grapro2_clean.csv')
print(f"   - 총 {len(df)}개의 지원사업 데이터 로드 완료")

# 2. 임베딩 모델 초기화
print("\n2. 한국어 임베딩 모델 로딩 중...")
print("   - 모델: jhgan/ko-sbert-nli")
embeddings = HuggingFaceEmbeddings(
    model_name="jhgan/ko-sbert-nli",
    model_kwargs={'device': 'cpu'},
    encode_kwargs={'normalize_embeddings': True}
)
print("   - 임베딩 모델 로드 완료")

# 3. Document 생성
print("\n3. 벡터화를 위한 문서 생성 중...")
documents = []
metadata_list = []

for idx, row in df.iterrows():
    # 벡터화할 텍스트 생성 (핵심 정보)
    vectorize_text = f"""
    소관부처: {row['소관부처']}
    사업수행기관: {row['사업수행기관']}
    지원분야: {row['지원분야']}
    공고명: {row['공고명']}
    사업개요: {row['사업개요']}
    """
    
    # 메타데이터 구성
    metadata = {
        'id': str(row['번호']),  # 각 행의 번호를 ID로 사용
        '번호': row['번호'],
        '소관부처': row['소관부처'],
        '사업수행기관': row['사업수행기관'],
        '지원분야': row['지원분야'],
        '공고명': row['공고명'],
        '신청시작일자': row['신청시작일자'],
        '신청종료일자': row['신청종료일자'],
        '등록일자': row['등록일자'],
        '공고상세URL': row['공고상세URL'],
        '사업신청_방법': row['사업신청 방법'],
        '문의처': row['문의처']
    }
    
    # Document 객체 생성
    doc = Document(
        page_content=vectorize_text.strip(),
        metadata=metadata
    )
    
    documents.append(doc)
    metadata_list.append(metadata)
    
    if (idx + 1) % 5 == 0:
        print(f"   - {idx + 1}/{len(df)} 문서 처리 완료")

print(f"   - 총 {len(documents)}개 문서 생성 완료")

# 4. FAISS 인덱스 생성
print("\n4. FAISS 벡터 인덱스 생성 중...")
print("   - 임베딩 벡터 생성 및 인덱싱 진행 (시간이 소요됩니다)...")
vectorstore = FAISS.from_documents(
    documents=documents,
    embedding=embeddings
)
print("   - FAISS 인덱스 생성 완료")

# 5. FAISS 인덱스 저장
print("\n5. 파일 저장 중...")
faiss_index_path = "government_support_vectordb.faiss"
vectorstore.save_local(faiss_index_path)
print(f"   - FAISS 인덱스 저장 완료: {faiss_index_path}/")

# 6. 메타데이터 별도 저장 (pkl 파일)
metadata_pkl_path = "government_support_metadata.pkl"
with open(metadata_pkl_path, 'wb') as f:
    pickle.dump(metadata_list, f)
print(f"   - 메타데이터 PKL 저장 완료: {metadata_pkl_path}")

# 7. 개발자용 JSON 파일 생성 (가독성을 위해)
json_path = "government_support_metadata.json"
# datetime 객체를 문자열로 변환
json_metadata = []
for meta in metadata_list:
    json_meta = {}
    for key, value in meta.items():
        if pd.isna(value):
            json_meta[key] = None
        else:
            json_meta[key] = str(value)
    json_metadata.append(json_meta)

with open(json_path, 'w', encoding='utf-8') as f:
    json.dump(json_metadata, f, ensure_ascii=False, indent=2)
print(f"   - 개발자용 JSON 저장 완료: {json_path}")

# 8. 생성된 DB 통계 정보
print("\n6. Vector DB 생성 완료!")
print("=" * 50)
print(f"총 문서 수: {len(documents)}")
print(f"벡터 차원: {len(embeddings.embed_query('테스트'))}")
print("\n생성된 파일:")
print(f"  1. FAISS 인덱스: {faiss_index_path}/")
print(f"  2. 메타데이터 PKL: {metadata_pkl_path}")
print(f"  3. 개발자용 JSON: {json_path}")
print("=" * 50)

# 9. 테스트 검색 수행
print("\n7. 테스트 검색 수행 중...")
test_query = "중소기업 수출 지원"
results = vectorstore.similarity_search(test_query, k=3)

print(f"\n테스트 쿼리: '{test_query}'")
print("검색 결과 (상위 3개):")
print("-" * 50)
for i, doc in enumerate(results, 1):
    print(f"\n[결과 {i}]")
    print(f"공고명: {doc.metadata['공고명']}")
    print(f"소관부처: {doc.metadata['소관부처']}")
    print(f"지원분야: {doc.metadata['지원분야']}")
    print(f"신청마감: {doc.metadata['신청종료일자']}")

print("\n✅ Vector DB 생성이 완료되었습니다!")