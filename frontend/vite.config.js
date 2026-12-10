import { defineConfig } from "vite";

export default defineConfig({
  server: {
    port: 5174,
    host: "0.0.0.0",
    open: "/LiveCase.ai.html",
    allowedHosts: true,
    proxy: {
      "/api": {
        target: "http://127.0.0.1:5050",
        changeOrigin: true
      },
      "/socket.io": {
        target: "http://127.0.0.1:5050",
        ws: true,
        changeOrigin: true
      }
    }
  },
  build: {
    rollupOptions: {
      input: "LiveCase.ai.html"
    }
  }
});
