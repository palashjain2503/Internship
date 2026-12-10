import { defineConfig } from "vite";

export default defineConfig({
  server: {
    port: 5174,
    host: "0.0.0.0",
    open: "/LiveCase.ai.html",
    allowedHosts: true,
  },
  build: {
    rollupOptions: {
      input: "LiveCase.ai.html"
    }
  }
});
