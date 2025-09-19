# scripts/clean_csv.py
import pandas as pd
import unicodedata
import re
from pathlib import Path

SRC = Path("data/grapro2.csv")           # 원본
DST = Path("data/grapro2_clean.csv")     # 정리본

# 제거/치환 대상 (제로폭/포맷/소프트 하이픈/논브레이킹 스페이스 등)
INVIS_REGEX = re.compile(r"[\u200B\u200C\u200D\u2060\uFEFF\u00AD]")
NBSP_REGEX   = re.compile(r"[\u00A0\u202F]")

# 사이트 노이즈(원한다면 추가)
NOISE_PATTERNS = [
    r"해시태그더보기.*$", 
    r"이 공고를 열람한 사용자가 함께 본 공고.*$",
    r"목록공지사항개인정보처리방침.*$",
]

def clean_text(s: str) -> str:
    if not isinstance(s, str):
        return s
    # BOM/제로폭/소프트하이픈 제거
    s = INVIS_REGEX.sub("", s)
    # NBSP류 → 일반 공백
    s = NBSP_REGEX.sub(" ", s)
    # 제어문자(Cf/Cc) 제거(탭/개행은 유지)
    s = "".join(ch for ch in s
                if not (unicodedata.category(ch) in ("Cf","Cc") and ch not in "\t\n\r"))
    # 정규화
    s = unicodedata.normalize("NFC", s)
    # 사이트 노이즈 컷(멀티라인에 적용)
    for pat in NOISE_PATTERNS:
        s = re.sub(pat, "", s, flags=re.DOTALL)
    # 공백 정리
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"\s+\n", "\n", s)
    s = re.sub(r"\n\s+", "\n", s)
    return s.strip()

def main():
    if not SRC.exists():
        raise FileNotFoundError(f"원본 CSV 없음: {SRC}")

    df = pd.read_csv(SRC, encoding="utf-8-sig")

    # object 컬럼(문자열)만 정리
    obj_cols = df.select_dtypes(include=["object"]).columns
    for col in obj_cols:
        df[col] = df[col].astype(str).apply(clean_text)

    # 완전 동일 행 중복 제거(선택)
    df.drop_duplicates(inplace=True)

    DST.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(DST, index=False, encoding="utf-8-sig")
    print(f"✅ 정리 완료 → {DST}")

if __name__ == "__main__":
    main()
