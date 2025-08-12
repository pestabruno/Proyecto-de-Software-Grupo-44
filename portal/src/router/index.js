import { createRouter, createWebHistory } from 'vue-router'
import Home from '@/views/Home.vue';
import ArticlesList from '@/views/ArticlesList.vue';
import ArticleDetail from '@/views/ArticleDetail.vue';
import Contacto from '@/views/Contacto.vue';


const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home,
  },
  {
    path: '/articles',
    name: 'ArticlesList',
    component: ArticlesList,
  },
  {
    path: '/article/:id',
    name: 'ArticleDetail',
    component: ArticleDetail,
  },
  {
    path:'/contacts',
    name:'Contacto',
    component: Contacto,
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

export default router;