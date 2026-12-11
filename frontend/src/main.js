import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import { vuetify } from './plugins/vuetify'
import { router } from './router'
import '@fontsource-variable/newsreader'
import '@fontsource-variable/plus-jakarta-sans'
import './styles/editorial-bento.css'

createApp(App).use(createPinia()).use(router).use(vuetify).mount('#app')
