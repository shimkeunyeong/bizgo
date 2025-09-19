/**
 * 정보 패널 컴포넌트
 * 프로젝트 상세 정보와 요약을 표시하는 우측 패널
 */

'use client'

import React from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { ScrollArea } from '@/components/ui/scroll-area'
import { Calendar, FileText, TrendingUp, AlertCircle } from 'lucide-react'

interface InfoPanelProps {
  projectName: string
}

export default function InfoPanel({ projectName }: InfoPanelProps) {
  // 프로젝트 정보가 없을 때의 기본 표시
  const hasProject = projectName && projectName.length > 0

  return (
    <aside className="w-80 bg-gray-50 border-l border-gray-200 p-6">
      <h2 className="text-lg font-semibold text-gray-900 mb-6">상세 정보</h2>
      
      <ScrollArea className="h-[calc(100vh-120px)]">
        <div className="space-y-4">
          {/* AI 핵심 요약 카드 */}
          {hasProject ? (
            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-0.5">
                <CardTitle className="text-base font-semibold">AI 핵심 요약</CardTitle>
              </CardHeader>
              <CardContent className="pt-0">
                <div className="text-sm text-gray-600 leading-relaxed">
                  <p className="text-muted-foreground">
                    프로젝트 분석 중...
                  </p>
                </div>
              </CardContent>
            </Card>
          ) : (
            <Card>
              <CardContent className="pt-6">
                <p className="text-sm text-muted-foreground text-center">
                  프로젝트를 선택하거나 생성해주세요
                </p>
              </CardContent>
            </Card>
          )}

          {/* 프로젝트 정보 카드 */}
          <Card>
            <CardHeader className="pb-0.5">
              <CardTitle className="text-base font-semibold flex items-center gap-2">
                <FileText className="h-4 w-4" />
                프로젝트 정보
              </CardTitle>
            </CardHeader>
            <CardContent className="pt-0">
              <div className="text-sm text-gray-600 space-y-2">
                <div>
                  <strong>프로젝트명:</strong> {projectName || '선택되지 않음'}
                </div>
                {hasProject && (
                  <>
                    <div>
                      <strong>분야:</strong> -
                    </div>
                    <div>
                      <strong>기술:</strong> -
                    </div>
                  </>
                )}
              </div>
            </CardContent>
          </Card>

          {/* 진행 상황 카드 */}
          <Card>
            <CardHeader className="pb-0.5">
              <CardTitle className="text-base font-semibold flex items-center gap-2">
                <TrendingUp className="h-4 w-4" />
                진행 상황
              </CardTitle>
            </CardHeader>
            <CardContent className="pt-0">
              {hasProject ? (
                <div className="space-y-3">
                  <div className="flex items-center justify-between text-sm">
                    <span className="text-gray-600">사업 분석</span>
                    <Badge className="bg-gray-100 text-gray-700">대기</Badge>
                  </div>
                  <div className="flex items-center justify-between text-sm">
                    <span className="text-gray-600">지원사업 매칭</span>
                    <Badge className="bg-gray-100 text-gray-700">대기</Badge>
                  </div>
                  <div className="flex items-center justify-between text-sm">
                    <span className="text-gray-600">사업계획서 작성</span>
                    <Badge className="bg-gray-100 text-gray-700">대기</Badge>
                  </div>
                  <div className="flex items-center justify-between text-sm">
                    <span className="text-gray-600">서류 준비</span>
                    <Badge className="bg-gray-100 text-gray-700">대기</Badge>
                  </div>
                </div>
              ) : (
                <p className="text-sm text-muted-foreground text-center">
                  프로젝트가 선택되지 않았습니다
                </p>
              )}
            </CardContent>
          </Card>

          {/* 주요 일정 카드 */}
          <Card>
            <CardHeader className="pb-0.5">
              <CardTitle className="text-base font-semibold flex items-center gap-2">
                <Calendar className="h-4 w-4" />
                주요 일정
              </CardTitle>
            </CardHeader>
            <CardContent className="pt-0">
              {hasProject ? (
                <div className="text-sm text-muted-foreground">
                  <p>일정 정보가 없습니다</p>
                </div>
              ) : (
                <p className="text-sm text-muted-foreground text-center">
                  프로젝트가 선택되지 않았습니다
                </p>
              )}
            </CardContent>
          </Card>
        </div>
      </ScrollArea>
    </aside>
  )
}