/**
 * API 서비스
 * 백엔드와의 통신을 담당하는 서비스 레이어
 */

import { ChatRequest, ChatResponse, Project, Message } from '@/types'

// API 베이스 URL (환경변수로 관리)
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

// API 헬퍼 함수
async function fetchAPI(endpoint: string, options?: RequestInit) {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
    ...options,
  })

  if (!response.ok) {
    throw new Error(`API Error: ${response.status} ${response.statusText}`)
  }

  return response.json()
}

// 채팅 API
export const chatAPI = {
  /**
   * 채팅 메시지 전송
   * Python 백엔드의 /chat 엔드포인트와 통신
   */
  async sendMessage(request: ChatRequest): Promise<ChatResponse> {
    try {
      // 백엔드가 요구하는 형식으로 전송 (message_type 필수)
      const response = await fetchAPI('/chat', {
        method: 'POST',
        body: JSON.stringify({
          message: request.message,
          message_type: request.message_type || 'chat', // 기본값 'chat'
          session_id: request.session_id
        }),
      })
      return response
    } catch (error) {
      console.error('Chat API Error:', error)
      // 개발 중 임시 응답 (백엔드 미연결시)
      return {
        response: '죄송합니다. 일시적인 오류가 발생했습니다. 잠시 후 다시 시도해주세요.',
        message: '죄송합니다. 일시적인 오류가 발생했습니다. 잠시 후 다시 시도해주세요.',
      }
    }
  },
}

// 프로젝트 API
export const projectAPI = {
  /**
   * 프로젝트 목록 조회
   */
  async getProjects(): Promise<Project[]> {
    try {
      return await fetchAPI('/projects')
    } catch (error) {
      console.error('Project List API Error:', error)
      // 개발 중 임시 데이터
      return []
    }
  },

  /**
   * 프로젝트 생성
   */
  async createProject(project: Partial<Project>): Promise<Project> {
    try {
      return await fetchAPI('/projects', {
        method: 'POST',
        body: JSON.stringify(project),
      })
    } catch (error) {
      console.error('Project Create API Error:', error)
      // 개발 중 임시 응답
      return {
        id: Date.now().toString(),
        name: project.name || '새 프로젝트',
        createdAt: new Date(),
        lastModified: new Date(),
      } as Project
    }
  },

  /**
   * 프로젝트 업데이트
   */
  async updateProject(id: string, updates: Partial<Project>): Promise<Project> {
    try {
      return await fetchAPI(`/projects/${id}`, {
        method: 'PUT',
        body: JSON.stringify(updates),
      })
    } catch (error) {
      console.error('Project Update API Error:', error)
      throw error
    }
  },

  /**
   * 프로젝트 삭제
   */
  async deleteProject(id: string): Promise<void> {
    try {
      await fetchAPI(`/projects/${id}`, {
        method: 'DELETE',
      })
    } catch (error) {
      console.error('Project Delete API Error:', error)
      throw error
    }
  },
}

// 메시지 API
export const messageAPI = {
  /**
   * 프로젝트의 메시지 히스토리 조회
   */
  async getMessages(projectId: string): Promise<Message[]> {
    try {
      return await fetchAPI(`/projects/${projectId}/messages`)
    } catch (error) {
      console.error('Messages API Error:', error)
      return []
    }
  },
}

// 정부지원사업 검색 API 타입 정의
export interface SupportProgram {
  id: string
  title: string
  department: string
  organization: string
  category: string
  description: string
  start_date: string
  end_date: string
  contact: string
  url: string
}

export interface SearchProgramsResponse {
  query: string
  total: number
  results: SupportProgram[]
}

// 지원사업 API
export const supportProgramAPI = {
  /**
   * 추천 지원사업 조회
   */
  async getRecommendations(projectId: string) {
    try {
      return await fetchAPI(`/projects/${projectId}/recommendations`)
    } catch (error) {
      console.error('Recommendations API Error:', error)
      return []
    }
  },

  /**
   * 정부지원사업 검색 (backend.md 명세 기반)
   * POST /support-programs/search
   */
  async search(query: string, category?: string, limit: number = 10): Promise<SearchProgramsResponse> {
    try {
      const response = await fetchAPI('/support-programs/search', {
        method: 'POST',
        body: JSON.stringify({
          query,
          category,
          limit
        }),
      })
      return response
    } catch (error) {
      console.error('Support Program Search API Error:', error)
      // 오류 발생 시 빈 결과 반환
      return {
        query,
        total: 0,
        results: []
      }
    }
  },
}