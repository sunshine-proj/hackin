import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

export default defineConfig({
  plugins: [react()],
  server: {
    // `npm run dev` uses the API of the running Compose platform.
    proxy: { "/api": { target: "http://127.0.0.1:8480", ws: true } },
  },
  test: { environment: "jsdom" },
});
