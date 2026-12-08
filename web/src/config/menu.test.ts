import { describe, expect, it } from '@jest/globals'
import { DEV_MENU_ITEM, isMenuActive, MENU_GROUPS, MENU_ITEMS } from '@/config/menu'

describe('menu config', () => {
  it('메뉴는 13개다', () => {
    expect(MENU_ITEMS).toHaveLength(13)
  })

  it('경로와 id 가 중복되지 않는다 (개발용 메뉴 포함)', () => {
    const all = [...MENU_ITEMS, DEV_MENU_ITEM]
    expect(new Set(all.map((m) => m.path)).size).toBe(all.length)
    expect(new Set(all.map((m) => m.id)).size).toBe(all.length)
  })

  it('모든 메뉴는 정의된 그룹에 속하고 경로는 / 로 시작한다', () => {
    const groups = MENU_GROUPS.map((g) => g.id)
    expect(MENU_GROUPS).toHaveLength(4)
    for (const m of MENU_ITEMS) {
      expect(groups).toContain(m.group)
      expect(m.path.startsWith('/')).toBe(true)
    }
  })

  it('활성 판정: / 는 정확히 일치할 때만, 기존 경로는 별칭으로 활성', () => {
    const home = MENU_ITEMS.find((m) => m.id === 'home')!
    const perf = MENU_ITEMS.find((m) => m.id === 'performance')!
    expect(isMenuActive(home, '/')).toBe(true)
    expect(isMenuActive(home, '/market')).toBe(false)
    expect(isMenuActive(perf, '/compare')).toBe(true)
    expect(isMenuActive(perf, '/market')).toBe(false)
  })
})
