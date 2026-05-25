import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'Dashboard',
    component: () => import('@/views/DashboardView.vue'),
    meta: { title: '仪表盘', icon: 'DashboardOutlined' },
  },
  {
    path: '/training',
    name: 'Training',
    component: () => import('@/views/TrainingView.vue'),
    meta: { title: '训练', icon: 'ExperimentOutlined' },
  },
  {
    path: '/evaluation',
    name: 'Evaluation',
    component: () => import('@/views/EvaluationView.vue'),
    meta: { title: '评估', icon: 'AuditOutlined' },
  },
  {
    path: '/export',
    name: 'Export',
    component: () => import('@/views/ExportView.vue'),
    meta: { title: '导出', icon: 'ExportOutlined' },
  },
  {
    path: '/jobs/:id',
    name: 'JobDetail',
    component: () => import('@/views/JobDetailView.vue'),
    meta: { title: '任务详情' },
    props: true,
  },
  {
    path: '/datasets',
    name: 'Datasets',
    component: () => import('@/views/DatasetsView.vue'),
    meta: { title: '数据集', icon: 'DatabaseOutlined' },
  },
  {
    path: '/models',
    name: 'Models',
    component: () => import('@/views/ModelsView.vue'),
    meta: { title: '模型', icon: 'ClusterOutlined' },
  },
  {
    path: '/configs',
    name: 'Configs',
    component: () => import('@/views/ConfigsView.vue'),
    meta: { title: '配置', icon: 'SettingOutlined' },
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/',
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
