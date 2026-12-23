import { createApp } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'
import App from './App.vue'
import PstackPage from './components/PstackPage.vue'
import MattpocockPage from './components/MattpocockPage.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/pstack' },
    {
      path: '/pstack',
      name: 'pstack',
      component: PstackPage
    },
    {
      path: '/mattpocock',
      name: 'mattpocock',
      component: MattpocockPage
    },
    { path: '/:pathMatch(.*)*', redirect: '/pstack' }
  ]
})

createApp(App).use(router).mount('#app')
