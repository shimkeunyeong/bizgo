/**
 * 채팅 패널 컴포넌트
 * 메시지 표시와 입력을 담당하는 중앙 패널
 */

'use client'

import React, { useState, useRef, useEffect } from 'react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { ScrollArea } from '@/components/ui/scroll-area'
import { Send, User, Bot } from 'lucide-react'
import { cn } from '@/lib/utils'

interface Message {
  id: string
  content: string
  role: 'user' | 'assistant'
  timestamp: Date
}

interface ChatPanelProps {
  messages: Message[]
  onSendMessage: (content: string) => void
}

export default function ChatPanel({ messages, onSendMessage }: ChatPanelProps) {
  const [inputValue, setInputValue] = useState('')
  const scrollAreaRef = useRef<HTMLDivElement>(null)

  // 새 메시지가 추가되면 스크롤을 아래로
  useEffect(() => {
    if (scrollAreaRef.current) {
      scrollAreaRef.current.scrollTop = scrollAreaRef.current.scrollHeight
    }
  }, [messages])

  // 메시지 전송 처리
  const handleSendMessage = () => {
    if (inputValue.trim()) {
      onSendMessage(inputValue.trim())
      setInputValue('')
    }
  }

  // 엔터 키로 전송
  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSendMessage()
    }
  }

  // Markdown 스타일 텍스트 렌더링 (간단한 구현)
  const renderMessageContent = (content: string) => {
    // **bold** 텍스트 처리
    const boldProcessed = content.split(/\*\*(.*?)\*\*/g).map((part, i) => 
      i % 2 === 1 ? <strong key={i}>{part}</strong> : part
    )
    
    // 줄바꿈 처리
    return boldProcessed.map((part, i) => {
      if (typeof part === 'string') {
        return part.split('\n').map((line, j) => (
          <React.Fragment key={`${i}-${j}`}>
            {j > 0 && <br />}
            {line}
          </React.Fragment>
        ))
      }
      return part
    })
  }

  return (
    <main className="flex-1 flex flex-col bg-white">
      {/* 메시지 영역 */}
      <ScrollArea className="flex-1 px-12 py-6" ref={scrollAreaRef}>
        <div className="max-w-3xl mx-auto space-y-6">
          {messages.map((message) => (
            <div key={message.id} className={cn(
              "flex gap-4",
              message.role === 'user' ? "flex-row-reverse justify-start" : "flex-row"
            )}>
              {/* 아바타 */}
              <div className={cn(
                "w-10 h-10 rounded-full flex items-center justify-center flex-shrink-0",
                message.role === 'user' ? "bg-blue-100" : "bg-gray-100"
              )}>
                {message.role === 'user' ? (
                  <User className="w-5 h-5 text-blue-600" />
                ) : (
                  <Bot className="w-5 h-5 text-gray-600" />
                )}
              </div>
              
              {/* 메시지 내용 */}
              <div className={cn(
                "flex flex-col max-w-md",
                message.role === 'user' ? "items-end" : "items-start"
              )}>
                <div className={cn(
                  "inline-block px-4 py-3 rounded-xl text-sm leading-relaxed",
                  message.role === 'user' 
                    ? "bg-blue-50 text-blue-900" 
                    : "bg-gray-100 text-gray-800"
                )}>
                  {renderMessageContent(message.content)}
                </div>
                <p className={cn(
                  "text-xs text-gray-400 mt-1",
                  message.role === 'user' ? "text-right" : "text-left"
                )}>
                  {new Date(message.timestamp).toLocaleTimeString('ko-KR', {
                    hour: '2-digit',
                    minute: '2-digit'
                  })}
                </p>
              </div>
            </div>
          ))}
        </div>
      </ScrollArea>

      {/* 입력 영역 */}
      <div className="border-t border-gray-200 px-12 py-4">
        <div className="max-w-3xl mx-auto">
          <div className="flex gap-2 items-center bg-gray-50 rounded-xl px-4 py-2 border border-gray-200">
            <Input
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="메시지를 입력하세요..."
              className="flex-1 bg-transparent border-none focus-visible:ring-0 focus-visible:ring-offset-0 text-sm"
            />
            <Button
              onClick={handleSendMessage}
              size="sm"
              className="h-8 w-8 rounded-lg bg-blue-600 hover:bg-blue-700 p-0"
              disabled={!inputValue.trim()}
            >
              <Send className="h-4 w-4" />
            </Button>
          </div>
        </div>
      </div>
    </main>
  )
}