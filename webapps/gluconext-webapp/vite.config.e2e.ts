import { defineConfig, loadEnv } from 'vite'
import { fileURLToPath, URL } from 'node:url'
import react from '@vitejs/plugin-react-swc'
import tailwindcss from '@tailwindcss/vite'

/** Vite para Playwright: sustituye AuthService por el stub de e2e/stubs. */
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '')
  return {
    plugins: [react(), tailwindcss()],
    resolve: {
      // El alias de AuthService debe ir ANTES que `@`, si no Vite resuelve a src/services/AuthService.ts
      alias: [
        {
          find: '@/services/AuthService',
          replacement: fileURLToPath(
            new URL('./e2e/stubs/AuthService.e2e.ts', import.meta.url)
          ),
        },
        {
          find: '@',
          replacement: fileURLToPath(new URL('./src', import.meta.url)),
        },
      ],
    },
    base: env.VITE_BASE_URL || '/',
    define: {
      'import.meta.env.VITE_HIDE_QUERY_DEVTOOLS': JSON.stringify('true'),
    },
  }
})
