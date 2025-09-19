/**
 * 정부지원사업 검색 컴포넌트
 * 사용자가 키워드로 정부지원사업을 검색하고 결과를 확인할 수 있는 UI
 */

'use client'

import { useState } from 'react'
import { Search, Loader2, Calendar, Phone, Building, ExternalLink } from 'lucide-react'
import { supportProgramAPI, type SupportProgram } from '@/services/api'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Badge } from '@/components/ui/badge'
import { ScrollArea } from '@/components/ui/scroll-area'

export default function SupportProgramSearch() {
  // 상태 관리
  const [query, setQuery] = useState('')
  const [category, setCategory] = useState('')
  const [results, setResults] = useState<SupportProgram[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [totalCount, setTotalCount] = useState(0)

  // 카테고리 목록
  const categories = [
    '전체',
    '수출지원',
    '기술개발',
    '인력양성',
    '자금지원',
    '판로개척',
    '창업지원',
    '기타'
  ]

  /**
   * 검색 실행 함수
   */
  const handleSearch = async () => {
    // 검색어가 비어있으면 실행하지 않음
    if (!query.trim()) {
      setError('검색어를 입력해주세요')
      return
    }

    setLoading(true)
    setError(null)

    try {
      // API 호출
      const response = await supportProgramAPI.search(
        query,
        category === '전체' ? undefined : category,
        20
      )

      // 결과 설정
      setResults(response.results)
      setTotalCount(response.total)

      // 검색 결과가 없을 때 메시지 표시
      if (response.total === 0) {
        setError('검색 결과가 없습니다. 다른 키워드로 검색해보세요.')
      }
    } catch (err) {
      console.error('검색 중 오류 발생:', err)
      setError('검색 중 오류가 발생했습니다. 잠시 후 다시 시도해주세요.')
    } finally {
      setLoading(false)
    }
  }

  /**
   * 엔터키 입력 처리
   */
  const handleKeyPress = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter') {
      handleSearch()
    }
  }

  /**
   * 날짜 포맷 함수
   */
  const formatDate = (dateString: string) => {
    const date = new Date(dateString)
    return date.toLocaleDateString('ko-KR', {
      year: 'numeric',
      month: 'long',
      day: 'numeric'
    })
  }

  return (
    <div className="w-full max-w-6xl mx-auto p-6 space-y-6">
      {/* 제목 섹션 */}
      <div className="text-center space-y-2">
        <h2 className="text-3xl font-bold">정부지원사업 검색</h2>
        <p className="text-muted-foreground">
          귀하의 비즈니스에 맞는 정부지원사업을 검색해보세요
        </p>
      </div>

      {/* 검색 섹션 */}
      <Card>
        <CardContent className="pt-6 space-y-4">
          {/* 카테고리 선택 */}
          <div className="flex flex-wrap gap-2">
            {categories.map((cat) => (
              <Button
                key={cat}
                variant={category === cat ? 'default' : 'outline'}
                size="sm"
                onClick={() => setCategory(cat)}
              >
                {cat}
              </Button>
            ))}
          </div>

          {/* 검색 입력 */}
          <div className="flex gap-2">
            <Input
              type="text"
              placeholder="검색어를 입력하세요 (예: 중소기업 수출 지원)"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyPress={handleKeyPress}
              className="flex-1"
            />
            <Button onClick={handleSearch} disabled={loading}>
              {loading ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <Search className="h-4 w-4" />
              )}
              검색
            </Button>
          </div>

          {/* 에러 메시지 */}
          {error && (
            <div className="text-sm text-red-500 mt-2">{error}</div>
          )}
        </CardContent>
      </Card>

      {/* 검색 결과 섹션 */}
      {results.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>검색 결과</CardTitle>
            <CardDescription>
              총 {totalCount}개의 지원사업을 찾았습니다
            </CardDescription>
          </CardHeader>
          <CardContent>
            <ScrollArea className="h-[600px] pr-4">
              <div className="space-y-4">
                {results.map((program) => (
                  <Card key={program.id} className="hover:shadow-md transition-shadow">
                    <CardHeader>
                      <div className="flex justify-between items-start">
                        <div className="space-y-1">
                          <CardTitle className="text-lg">{program.title}</CardTitle>
                          <div className="flex gap-2 text-sm text-muted-foreground">
                            <div className="flex items-center gap-1">
                              <Building className="h-3 w-3" />
                              {program.department}
                            </div>
                            <span>•</span>
                            <span>{program.organization}</span>
                          </div>
                        </div>
                        <Badge variant="secondary">{program.category}</Badge>
                      </div>
                    </CardHeader>
                    <CardContent className="space-y-3">
                      {/* 설명 */}
                      <p className="text-sm text-muted-foreground line-clamp-3">
                        {program.description}
                      </p>

                      {/* 기간 정보 */}
                      <div className="flex items-center gap-4 text-sm">
                        <div className="flex items-center gap-1">
                          <Calendar className="h-3 w-3" />
                          <span>
                            {formatDate(program.start_date)} ~ {formatDate(program.end_date)}
                          </span>
                        </div>
                      </div>

                      {/* 연락처 및 상세보기 */}
                      <div className="flex justify-between items-center">
                        <div className="flex items-center gap-1 text-sm">
                          <Phone className="h-3 w-3" />
                          <span>{program.contact}</span>
                        </div>
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => window.open(program.url, '_blank')}
                        >
                          <ExternalLink className="h-3 w-3 mr-1" />
                          상세보기
                        </Button>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            </ScrollArea>
          </CardContent>
        </Card>
      )}

      {/* 검색 결과가 없을 때 */}
      {!loading && results.length === 0 && totalCount === 0 && query && (
        <Card>
          <CardContent className="py-12 text-center">
            <p className="text-muted-foreground">
              검색 결과가 없습니다. 다른 키워드로 검색해보세요.
            </p>
          </CardContent>
        </Card>
      )}
    </div>
  )
}