import { createRouter, createWebHistory } from 'vue-router'
import CompareView from '@/views/CompareView.vue'
import DashboardView from '@/views/DashboardView.vue'
import TimelineView from '@/views/TimelineView.vue'

export default createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/compare' },
    { path: '/compare', name: 'compare', component: CompareView, meta: { title: '기업 비교' } },
    { path: '/dashboard', name: 'dashboard', component: DashboardView, meta: { title: '차트 대시보드' } },
    { path: '/timeline', name: 'timeline', component: TimelineView, meta: { title: '뉴스·변경 타임라인' } },
  ],
})
