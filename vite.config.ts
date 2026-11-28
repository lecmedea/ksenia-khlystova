import {defineConfig} from 'vite';
export default defineConfig({base:'/ksenia-khlystova/',build:{outDir:'docs',chunkSizeWarningLimit:800,rollupOptions:{output:{manualChunks:{three:['three'],react:['react','react-dom']}}}}});
