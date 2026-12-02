/** @type {import('tailwindcss').Config} */
export default {
  darkMode: ["class"],
  content: [
    "./index.html",
    "./src/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        navy: {
          DEFAULT: '#1e3a5f',
          light: '#2a5080',
          dark: '#152b46',
        },
        parchment: '#fafaf8',
        rule: '#d0d0cc',
      },
      fontFamily: {
        mono: ['"IBM Plex Mono"', 'ui-monospace', 'monospace'],
        sans: ['"IBM Plex Sans Condensed"', 'ui-sans-serif', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
