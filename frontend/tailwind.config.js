/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        pit: {
          bg: '#080B12',
          surface: '#111827',
          card: '#151F2E',
          border: '#263244',
          accent: '#E10600',
          text: '#F9FAFB',
          muted: '#9CA3AF',
        },
      },
      fontFamily: {
        sans: ['Inter', 'ui-sans-serif', 'system-ui', 'sans-serif'],
        display: ['Rajdhani', 'Inter', 'ui-sans-serif', 'system-ui', 'sans-serif'],
      },
      boxShadow: {
        card: '0 18px 45px rgba(0,0,0,0.28)',
        glow: '0 0 28px rgba(225,6,0,0.18)',
      },
    },
  },
  plugins: [],
}
