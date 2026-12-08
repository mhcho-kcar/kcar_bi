import type { Component } from 'vue'
import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'
import { DEV_MENU_ITEM, MENU_ITEMS } from '@/config/menu'
import AutomationView from '@/views/AutomationView.vue'
import CompareView from '@/views/CompareView.vue'
import DashboardView from '@/views/DashboardView.vue'
import DesignView from '@/views/DesignView.vue'
import HomeView from '@/views/HomeView.vue'
import ListingsView from '@/views/ListingsView.vue'
import MarketView from '@/views/MarketView.vue'
import ProposalsView from '@/views/ProposalsView.vue'
import ReportsView from '@/views/ReportsView.vue'
import ServicesView from '@/views/ServicesView.vue'
import SourcesView from '@/views/SourcesView.vue'
import TimelineView from '@/views/TimelineView.vue'
import TrafficView from '@/views/TrafficView.vue'
import UxView from '@/views/UxView.vue'
import VocView from '@/views/VocView.vue'

// 경로·라벨은 config/menu.ts 가 기준이고, 여기서는 메뉴 id → 화면만 연결한다.
// /performance → 기존 CompareView, /market → MarketSection, /trends → 기존 TimelineView (이후 페이지 패키지에서 개선)
const VIEWS: Record<string, Component> = {
  home: HomeView,
  performance: CompareView,
  market: MarketView,
  listings: ListingsView,
  traffic: TrafficView,
  services: ServicesView,
  ux: UxView,
  voc: VocView,
  proposals: ProposalsView,
  reports: ReportsView,
  trends: TimelineView,
  sources: SourcesView,
  automation: AutomationView,
  design: DesignView,
}

const menuRoutes: RouteRecordRaw[] = [...MENU_ITEMS, DEV_MENU_ITEM].map((m) => ({
  path: m.path,
  name: m.id,
  component: VIEWS[m.id],
  meta: { title: m.label },
}))

export default createRouter({
  history: createWebHistory(),
  routes: [
    ...menuRoutes,
    // 기존 경로는 그대로 유지한다(리다이렉트 아님)
    { path: '/compare', name: 'compare', component: CompareView, meta: { title: '기업 비교' } },
    { path: '/dashboard', name: 'dashboard', component: DashboardView, meta: { title: '차트 대시보드' } },
    { path: '/timeline', name: 'timeline', component: TimelineView, meta: { title: '뉴스·변경 타임라인' } },
  ],
})
