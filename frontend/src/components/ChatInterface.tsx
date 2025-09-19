/**
 * 채팅 인터페이스 - 메인 레이아웃 컴포넌트
 * 사이드바, 채팅 패널, 정보 패널을 포함한 전체 레이아웃
 */

'use client'

import React, { useState } from 'react'
import Sidebar from './Sidebar'
import ChatPanel from './ChatPanel'
import InfoPanel from './InfoPanel'
import { chatAPI, projectAPI } from '@/services/api'
import type { Project, Message } from '@/types'

export default function ChatInterface() {
  // 프로젝트 목록 상태
  const [projects, setProjects] = useState<Project[]>([])
  
  // 선택된 프로젝트 상태
  const [selectedProject, setSelectedProject] = useState<string>('')
  
  // 메시지 목록 상태
  const [messages, setMessages] = useState<Message[]>([])

  // 새 프로젝트 추가 함수
  const addProject = async () => {
    const newProject = await projectAPI.createProject({
      name: '새 프로젝트',
    })
    setProjects([newProject, ...projects])
    setSelectedProject(newProject.id)
    setMessages([]) // 새 프로젝트는 빈 메시지로 시작
  }

  // 메시지 전송 함수
  const sendMessage = async (content: string) => {
    const newMessage: Message = {
      id: Date.now().toString(),
      projectId: selectedProject,
      content,
      role: 'user',
      timestamp: new Date()
    }
    setMessages([...messages, newMessage])

    try {
      // 백엔드 API 호출 - 단순한 형식으로 수정
      const response = await chatAPI.sendMessage({
        message: content,
        session_id: selectedProject || undefined // 세션 ID로 프로젝트 ID 사용
      })

      // 응답 메시지 추가
      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        projectId: selectedProject,
        content: response.response || response.message,
        role: 'assistant',
        timestamp: new Date()
      }
      setMessages(prev => [...prev, assistantMessage])
    } catch (error) {
      console.error('메시지 전송 실패:', error)
      // 에러 처리
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        projectId: selectedProject,
        content: '죄송합니다. 일시적인 오류가 발생했습니다. 잠시 후 다시 시도해주세요.',
        role: 'assistant',
        timestamp: new Date()
      }
      setMessages(prev => [...prev, errorMessage])
    }
  }

  return (
    <div className="flex h-screen bg-gray-50">
      <Sidebar 
        projects={projects}
        selectedProject={selectedProject}
        onSelectProject={setSelectedProject}
        onAddProject={addProject}
      />
      <ChatPanel 
        messages={messages}
        onSendMessage={sendMessage}
      />
      <InfoPanel 
        projectName={projects.find(p => p.id === selectedProject)?.name || ''}
      />
    </div>
  )
}