// Tema "Editorial Bento" — tokens de docs/design/SISTEMA_DISENO_EDITORIAL_BENTO.md §2 (fase 7).
import 'vuetify/styles'
import '@mdi/font/css/materialdesignicons.css'
import { createVuetify } from 'vuetify'
import { es } from 'vuetify/locale'

export const editorialBento = {
  dark: false,
  colors: {
    background: '#F8F7F4',
    surface: '#FFFFFF',
    'surface-soft': '#F1EFEA',
    primary: '#146C43',
    'primary-hover': '#0F5132',
    secondary: '#57534E',
    error: '#B91C1C',
    warning: '#B45309',
    success: '#146C43',
    'success-bg': '#DCFCE7',
    'on-background': '#161917',
    'on-surface': '#161917',
    border: '#E6E3DC',
  },
}

export const vuetify = createVuetify({
  locale: { locale: 'es', fallback: 'es', messages: { es } },
  theme: { defaultTheme: 'editorial-bento', themes: { 'editorial-bento': editorialBento } },
})
