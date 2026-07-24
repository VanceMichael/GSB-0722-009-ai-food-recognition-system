import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'
import History from '../views/History.vue'
import HistoryDetail from '../views/HistoryDetail.vue'
import FoodDatabase from '../views/FoodDatabase.vue'
import FoodDetail from '../views/FoodDetail.vue'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home,
    meta: { title: '菜品识别' }
  },
  {
    path: '/history',
    name: 'History',
    component: History,
    meta: { title: '识别历史' }
  },
  {
    path: '/history/:id',
    name: 'HistoryDetail',
    component: HistoryDetail,
    meta: { title: '历史详情' }
  },
  {
    path: '/database',
    name: 'FoodDatabase',
    component: FoodDatabase,
    meta: { title: '菜品数据库' }
  },
  {
    path: '/database/:name',
    name: 'FoodDetail',
    component: FoodDetail,
    meta: { title: '菜品详情' }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  document.title = to.meta.title || 'AI菜品识别系统'
  next()
})

export default router
