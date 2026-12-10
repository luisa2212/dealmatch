// Tema "Madriguera" — tokens de docs/design/DESIGN.md (pendiente de aprobación DS-01).
import 'vuetify/styles'
import '@mdi/font/css/materialdesignicons.css'
import { createVuetify } from 'vuetify'
import { es } from 'vuetify/locale'

export const madriguera = {
  dark: false,
  colors: {
    background: '#F1ECE4', // tierra
    surface: '#FFFFFF',    // papel
    primary: '#24694A',    // musgo
    secondary: '#6F5444',  // pelaje
    error: '#A8321F',
    warning: '#7A5410',    // laton-oscuro (texto de aviso)
    info: '#1E5785',       // enlace
    'on-background': '#2E221C', // tinta
    'on-surface': '#2E221C',
    tinta: '#2E221C',
    laton: '#B07D22',      // solo la lente del Mejor precio; nunca texto
    'laton-claro': '#F7EBD3',
    'musgo-claro': '#E3EFE7',
    'error-claro': '#F8E4DF',
    borde: '#DCD3C7',
  },
}

export const vuetify = createVuetify({
  locale: { locale: 'es', fallback: 'es', messages: { es } },
  theme: { defaultTheme: 'madriguera', themes: { madriguera } },
})
