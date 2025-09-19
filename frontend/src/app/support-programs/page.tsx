/**
 * 정부지원사업 검색 페이지
 * /support-programs 경로로 접근 가능
 */

import SupportProgramSearch from '@/components/SupportProgramSearch'

export default function SupportProgramsPage() {
  return (
    <main className="min-h-screen bg-background">
      <SupportProgramSearch />
    </main>
  )
}

// 메타데이터 설정
export const metadata = {
  title: '정부지원사업 검색 | BizGO',
  description: '귀하의 비즈니스에 맞는 정부지원사업을 검색하고 확인하세요',
}