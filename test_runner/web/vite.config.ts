import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react()],
  // Embedded files would be blocked by the content security policy.
  build: { assetsInlineLimit: 0 },
  cacheDir: "../../.cache/vite",
  server: { proxy: { "/api": { target: "http://127.0.0.1:8000", changeOrigin: true } } },
});
