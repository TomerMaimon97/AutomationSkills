import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react()],
  // Embedded files would be blocked by the content security policy.
  // The licences of the packages ask us to publish their notices.
  build: { assetsInlineLimit: 0, license: { fileName: "licenses.md" } },
  cacheDir: "../../.cache/vite",
  server: { proxy: { "/api": { target: "http://127.0.0.1:8000", changeOrigin: true } } },
});
