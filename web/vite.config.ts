import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

// The Twin API runs on the host; the proxy keeps the
// browser on one origin, so no CORS setup is needed.
export default defineConfig({
  plugins: [react(), tailwindcss()],
  // MapLibre starts its worker as an ES module.
  worker: { format: "es" },
  server: {
    proxy: {
      "/api": "http://127.0.0.1:8000"
    }
  }
});
