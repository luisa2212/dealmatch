import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import { vuetify } from './plugins/vuetify'
import { router } from './router'
import '@fontsource-variable/literata'
import '@fontsource-variable/source-sans-3'
import './styles/madriguera.css'

createApp(App).use(createPinia()).use(router).use(vuetify).mount('#app')
