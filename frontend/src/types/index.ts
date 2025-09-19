/**
 * 타입 정의 파일
 * 프로젝트 전체에서 사용되는 타입들을 정의
 */

// 프로젝트 타입
export interface Project {
  id: string
  name: string
  description?: string
  industry?: string // 산업 분야
  technology?: string // 기술 분야
  lastModified: Date
  createdAt: Date
}

// 메시지 타입
export interface Message {
  id: string
  projectId: string
  content: string
  role: 'user' | 'assistant'
  timestamp: Date
}

// 지원사업 정보 타입
export interface SupportProgram {
  id: string
  name: string
  organization: string // 주관기관
  budget: string // 지원금액
  deadline: Date // 마감일
  requirements: string[] // 지원자격
  preferredFields: string[] // 우대분야
  evaluationCriteria: string[] // 평가기준
  url?: string // 상세정보 링크
}

// 사업계획서 섹션 타입
export interface BusinessPlanSection {
  id: string
  title: string
  content: string
  status: 'draft' | 'review' | 'completed'
}

// 채팅 요청 타입 - backend.md 기반 단순화
export interface ChatRequest {
  message: string
  message_type?: string // 메시지 타입 (chat, question 등)
  session_id?: string // 세션 기반 대화를 위한 ID
}

// 채팅 응답 타입
export interface ChatResponse {
  response?: string // 백엔드가 response 필드를 사용할 가능성
  message?: string // 호환성을 위해 유지
  session_id?: string // 세션 ID 반환
  sources?: Array<{
    title: string
    url: string
  }>
}