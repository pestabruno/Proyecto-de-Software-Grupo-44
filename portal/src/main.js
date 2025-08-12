import './assets/main.css'

import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue';
import router from './router';
import axios from 'axios';


const baseURL = import.meta.env.MODE === 'development'
    ? import.meta.env.VITE_API_BASE_URL // Desde `.env.development`
    : import.meta.env.VITE_API_BASE_URL; // Desde `.env.production`

axios.defaults.baseURL = baseURL;


const app = createApp(App)

app.use(createPinia())
app.use(router)

app.mount('#app')
