# BizGO Frontend

## 프로젝트 개요
BizGO(비즈고)는 중소기업, 소상공인, 자영업자가 정부 지원사업을 쉽게 찾고 사업계획서 작성을 도와주는 AI 기반 서비스입니다.

## 기술 스택
- **Framework**: Next.js 15.5.2 (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS + ShadCN UI
- **Font**: Noto Sans KR
- **API**: RESTful API (Python 백엔드 연동)

## 주요 기능
1. **프로젝트 관리**: 여러 사업 아이템을 프로젝트로 관리
2. **AI 챗봇**: 자연어로 사업 정보를 입력하면 맞춤형 지원사업 추천
3. **사업계획서 자동 생성**: 평가 기준에 맞는 사업계획서 초안 작성
4. **정보 패널**: 프로젝트 진행 상황, 마감일, 핵심 정보 표시

## 프로젝트 구조

### 폴더 구조 및 역할
```
frontend/
├── src/                   # 소스 코드 디렉토리
│   ├── app/              # Next.js 15 App Router 기반 페이지 및 라우팅
│   │   ├── layout.tsx    # 루트 레이아웃 (폰트, 메타데이터 설정)
│   │   ├── page.tsx      # 메인 페이지 (ChatInterface 렌더링)
│   │   └── globals.css   # 전역 CSS 스타일 (Tailwind 설정 포함)
│   │
│   ├── components/        # React 컴포넌트 (UI 구성요소)
│   │   ├── ChatInterface.tsx  # 메인 레이아웃 컨테이너
│   │   ├── Sidebar.tsx        # 좌측 프로젝트 목록 패널
│   │   ├── ChatPanel.tsx      # 중앙 채팅 인터페이스
│   │   ├── InfoPanel.tsx      # 우측 정보/요약 패널
│   │   └── ui/                # 재사용 가능한 UI 컴포넌트
│   │       ├── button.tsx     # 버튼 컴포넌트
│   │       ├── input.tsx      # 입력 필드 컴포넌트
│   │       ├── card.tsx       # 카드 레이아웃 컴포넌트
│   │       ├── badge.tsx      # 뱃지/태그 컴포넌트
│   │       └── scroll-area.tsx # 스크롤 영역 컴포넌트
│   │
│   ├── services/          # 외부 서비스 통신 로직
│   │   └── api.ts        # 백엔드 API 통신 함수 (axios 기반)
│   │
│   ├── types/            # TypeScript 타입 정의
│   │   └── index.ts      # 공통 인터페이스 및 타입 정의
│   │
│   └── lib/              # 유틸리티 및 헬퍼 함수
│       └── utils.ts      # 클래스명 병합 등 헬퍼 함수
│
├── public/               # 정적 자산 (이미지, 파비콘 등)
│   └── favicon.ico       # 사이트 파비콘
│
├── .env.local           # 환경 변수 설정 파일
├── package.json         # 프로젝트 의존성 및 스크립트
├── tsconfig.json        # TypeScript 설정
├── tailwind.config.ts   # Tailwind CSS 설정
└── components.json      # ShadCN UI 설정
```

### 각 디렉토리의 역할

#### `/src/app`
- Next.js 15의 App Router를 사용하는 페이지 디렉토리
- 파일 기반 라우팅 시스템으로 페이지 구성
- 레이아웃, 메타데이터, 전역 스타일 관리

#### `/src/components`
- 애플리케이션의 모든 React 컴포넌트
- 기능별로 분리된 독립적인 컴포넌트
- UI/UX 로직과 상태 관리 포함

#### `/src/components/ui`
- ShadCN UI 기반의 재사용 가능한 기본 UI 컴포넌트
- 일관된 디자인 시스템 구현
- Radix UI primitives 기반으로 접근성 보장

#### `/src/services`
- 백엔드 API와의 통신 로직 집중 관리
- HTTP 요청/응답 처리
- 에러 핸들링 및 데이터 변환

#### `/src/types`
- TypeScript 타입 정의 중앙 관리
- 컴포넌트 간 공유되는 인터페이스
- API 응답 타입 정의

#### `/src/lib`
- 공통 유틸리티 함수
- 헬퍼 함수 및 상수
- 클래스명 병합 등 편의 기능

## 설치 및 실행

### 1. 패키지 설치
```bash
npm install
```

### 2. 환경 변수 설정
`.env.local` 파일에 다음 내용 설정:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api
NEXT_PUBLIC_ENV=development
```

### 3. 개발 서버 실행
```bash
npm run dev
```
브라우저에서 http://localhost:3000 접속

### 4. 프로덕션 빌드
```bash
npm run build
npm run start
```

## API 연동
Python 백엔드와 연동을 위한 API 엔드포인트:
- `POST /api/chat` - 챗봇 메시지 처리
- `GET /api/projects` - 프로젝트 목록 조회
- `POST /api/projects` - 프로젝트 생성
- `GET /api/projects/:id/messages` - 메시지 히스토리 조회
- `GET /api/support-programs/search` - 지원사업 검색

## 컴포넌트 설명

### ChatInterface
메인 레이아웃 컴포넌트로 전체 화면을 구성합니다.
- 사이드바, 채팅 패널, 정보 패널 포함
- 프로젝트와 메시지 상태 관리
- API 통신 처리

### Sidebar
좌측 프로젝트 목록 패널
- 프로젝트 목록 표시
- 새 프로젝트 생성
- 프로젝트 선택

### ChatPanel
중앙 채팅 인터페이스
- 메시지 표시 (사용자/AI)
- 메시지 입력 및 전송
- Markdown 형식 지원

### InfoPanel
우측 정보 패널
- AI 핵심 요약
- 프로젝트 정보
- 진행 상황
- 주요 일정

## 개발 팀
- 프론트엔드: 배재명
- 백엔드: 심근영
- AI/PM: 문수경

## 라이선스
MIT
