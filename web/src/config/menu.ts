// 메뉴 정의의 단일 기준. 사이드바와 라우터가 함께 쓴다. (AUTO_BI_MASTER_PLAN.md §6)
import type { IconName } from '@/components/AppIcon.vue'

export type MenuGroupId = 'analysis' | 'data' | 'planning' | 'operations'
/** ready = 구현됨, partial = 일부 구현, planned = 준비 중 */
export type MenuStatus = 'ready' | 'partial' | 'planned'

export interface MenuGroup {
  id: MenuGroupId
  label: string
}

export interface MenuItem {
  id: string
  label: string
  path: string
  group: MenuGroupId
  status: MenuStatus
  description: string
  icon: IconName
  /** 같은 화면을 가리키는 기존 경로(활성 표시용) */
  alsoActiveOn?: string[]
}

export const MENU_GROUPS: MenuGroup[] = [
  { id: 'analysis', label: '분석' },
  { id: 'data', label: '데이터' },
  { id: 'planning', label: '기획' },
  { id: 'operations', label: '운영' },
]

export const MENU_STATUS_LABEL: Record<MenuStatus, string> = {
  ready: '구현됨',
  partial: '일부 구현',
  planned: '준비 중',
}

export const MENU_ITEMS: MenuItem[] = [
  { id: 'home', label: '종합 대시보드', path: '/', group: 'analysis', status: 'planned', icon: 'home', description: '오늘 봐야 할 변화를 한 화면에서 봅니다.' },
  { id: 'performance', label: '기업 실적 분석', path: '/performance', group: 'analysis', status: 'ready', icon: 'chart', alsoActiveOn: ['/compare', '/dashboard'], description: '기업별 매출·영업이익 등 실적을 비교합니다.' },
  { id: 'market', label: '중고차 시장 분석', path: '/market', group: 'analysis', status: 'partial', icon: 'market', description: '시장 규모·거래량 추이를 지표별로 봅니다.' },
  { id: 'listings', label: '경쟁사 매물 분석', path: '/listings', group: 'analysis', status: 'planned', icon: 'car', description: '매물 수·가격 변화를 봅니다.' },
  { id: 'traffic', label: '트래픽·사용자', path: '/traffic', group: 'analysis', status: 'planned', icon: 'globe', description: 'MAU·검색량 등 공개 지표를 봅니다.' },
  { id: 'services', label: '경쟁사 서비스 분석', path: '/services', group: 'data', status: 'planned', icon: 'layers', description: '기업별 기능 지원 여부와 변경 이력을 비교합니다.' },
  { id: 'ux', label: 'UI/UX 벤치마킹', path: '/ux', group: 'data', status: 'planned', icon: 'layout', description: '화면 변경과 사용자 여정을 비교합니다.' },
  { id: 'voc', label: '고객 VOC', path: '/voc', group: 'data', status: 'planned', icon: 'message', description: '공개 리뷰의 불편·만족 분류를 봅니다.' },
  { id: 'trends', label: '산업·기술 동향', path: '/trends', group: 'data', status: 'ready', icon: 'news', alsoActiveOn: ['/timeline'], description: '뉴스·정책·투자 이벤트 타임라인.' },
  { id: 'proposals', label: 'AI 기획 제안', path: '/proposals', group: 'planning', status: 'planned', icon: 'bulb', description: '근거가 연결된 기획 제안 초안을 봅니다.' },
  { id: 'reports', label: '보고서·자료실', path: '/reports', group: 'planning', status: 'planned', icon: 'file', description: '일간·주간·월간 보고서를 열람합니다.' },
  { id: 'sources', label: '데이터 소스 관리', path: '/sources', group: 'operations', status: 'planned', icon: 'database', description: '소스 상태와 약관 확인 현황을 봅니다.' },
  { id: 'automation', label: '자동화 관리', path: '/automation', group: 'operations', status: 'planned', icon: 'cog', description: '수집 실행 이력과 오류를 봅니다.' },
]

/** 개발용 메뉴(스타일가이드). 운영 그룹 하단에만 표시한다. */
export const DEV_MENU_ITEM: MenuItem = {
  id: 'design',
  label: '스타일가이드',
  path: '/design',
  group: 'operations',
  status: 'ready',
  icon: 'palette',
  description: '디자인 토큰과 공통 컴포넌트(개발용).',
}

export function isMenuActive(item: MenuItem, currentPath: string): boolean {
  const paths = [item.path, ...(item.alsoActiveOn ?? [])]
  return paths.some((p) => (p === '/' ? currentPath === '/' : currentPath === p || currentPath.startsWith(`${p}/`)))
}
