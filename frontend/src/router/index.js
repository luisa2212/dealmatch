import { createRouter, createWebHistory } from 'vue-router'

export const routes = [
  { path: '/', name: 'inicio', component: () => import('@/views/HomeView.vue'), meta: { titulo: 'Inicio' } },
  { path: '/buscar', name: 'buscar', component: () => import('@/views/ResultadosView.vue'), meta: { titulo: 'Resultados' } },
  { path: '/categoria/:id', name: 'categoria', component: () => import('@/views/CategoriaView.vue'), meta: { titulo: 'Categoría' } },
  { path: '/producto/:id', name: 'producto', component: () => import('@/views/DetalleView.vue'), meta: { titulo: 'Producto' } },
  { path: '/favoritos', name: 'favoritos', component: () => import('@/views/FavoritosView.vue'), meta: { titulo: 'Favoritos' } },
  { path: '/:pathMatch(.*)*', name: 'no-encontrada', component: () => import('@/views/NoEncontradaView.vue') },
]

export const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior(to) {
    if (to.hash) return { el: to.hash, behavior: 'smooth' }
    return { top: 0 }
  },
})

router.afterEach((to) => {
  if (typeof document !== 'undefined') document.title = to.meta.titulo ? `${to.meta.titulo} · DealMatch` : 'DealMatch'
})
