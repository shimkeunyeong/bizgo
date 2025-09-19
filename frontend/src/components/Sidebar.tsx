/**
 * 사이드바 컴포넌트
 * 프로젝트 목록과 네비게이션을 담당
 */

'use client'

import React from 'react'
import { Button } from '@/components/ui/button'
import { ScrollArea } from '@/components/ui/scroll-area'
import { cn } from '@/lib/utils'
import { Plus } from 'lucide-react'

interface Project {
  id: string
  name: string
  lastModified: Date
}

interface SidebarProps {
  projects: Project[]
  selectedProject: string
  onSelectProject: (projectId: string) => void
  onAddProject: () => void
}

export default function Sidebar({ projects, selectedProject, onSelectProject, onAddProject }: SidebarProps) {
  return (
    <aside className="w-60 bg-white border-r border-gray-200 flex flex-col">
      {/* 헤더 영역 */}
      <div className="p-6 flex items-center justify-between border-b border-gray-100">
        <h1 className="text-2xl font-bold text-gray-900">Biz-Go</h1>
        <Button
          onClick={onAddProject}
          size="icon"
          variant="ghost"
          className="h-8 w-8 rounded-full bg-blue-50 hover:bg-blue-100 text-blue-600"
        >
          <Plus className="h-4 w-4" />
        </Button>
      </div>
      
      {/* 프로젝트 목록 */}
      <div className="flex-1 p-4">
        <h3 className="text-sm font-medium text-gray-500 mb-3 px-2">최근 프로젝트 목록</h3>
        <ScrollArea className="h-[calc(100vh-140px)]">
          <ul className="space-y-1">
            {projects.map((project) => (
              <li key={project.id}>
                <button
                  onClick={() => onSelectProject(project.id)}
                  className={cn(
                    "w-full px-3 py-2.5 text-left text-sm rounded-lg transition-colors",
                    "hover:bg-gray-100",
                    selectedProject === project.id && "bg-blue-50 text-blue-700 font-medium hover:bg-blue-50"
                  )}
                >
                  {project.name}
                </button>
              </li>
            ))}
          </ul>
        </ScrollArea>
      </div>
    </aside>
  )
}