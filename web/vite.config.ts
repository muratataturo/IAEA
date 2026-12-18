import { defineConfig } from 'vite'
import { copyFileSync, mkdirSync } from 'node:fs'

export default defineConfig({
  base: './',
  build: { rolldownOptions: { input: { index: 'index.html', examples: 'examples/index.html' } } },
  plugins: [
    {
      name: 'include-open-source-licenses',
      buildStart() {
        mkdirSync('public/licenses', { recursive: true })
        for (const dependency of [
          '@fontsource-variable/inter',
          '@fontsource/ibm-plex-mono',
          'react',
          'react-dom',
          'scheduler',
          'lucide-react',
        ]) {
          copyFileSync(
            'node_modules/' + dependency + '/LICENSE',
            'public/licenses/' + dependency.split('/').pop() + '.txt',
          )
        }
      },
    },
  ],
})
