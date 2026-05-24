import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'Dashboard',
    component: () => import('@/views/DashboardView.vue'),
    meta: { title: 'Dashboard', icon: 'DashboardOutlined' },
  },
  {
    path: '/training',
    name: 'Training',
    component: () => import('@/views/TrainingView.vue'),
    meta: { title: 'Training', icon: 'ExperimentOutlined' },
  },
  {
    path: '/evaluation',
    name: 'Evaluation',
    component: () => import('@/views/EvaluationView.vue'),
    meta: { title: 'Evaluation', icon: 'AuditOutlined' },
  },
  {
    path: '/export',
    name: 'Export',
    component: () => import('@/views/ExportView.vue'),
    meta: { title: 'Export', icon: 'ExportOutlined' },
  },
  {
    path: '/jobs/:id',
    name: 'JobDetail',
    component: () => import('@/views/JobDetailView.vue'),
    meta: { title: 'Job Detail' },
    props: true,
  },
  {
    path: '/datasets',
    name: 'Datasets',
    component: () => import('@/views/DatasetsView.vue'),
    meta: { title: 'Datasets', icon: 'DatabaseOutlined' },
  },
  {
    path: '/models',
    name: 'Models',
    component: () => import('@/views/ModelsView.vue'),
    meta: { title: 'Models', icon: 'ClusterOutlined' },
  },
  {
    path: '/configs',
    name: 'Configs',
    component: () => import('@/views/ConfigsView.vue'),
    meta: { title: 'Configs', icon: 'SettingOutlined' },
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
