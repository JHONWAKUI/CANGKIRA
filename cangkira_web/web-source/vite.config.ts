import { defineConfig, loadEnv } from "vite";
import react from "@vitejs/plugin-react";

// Saat `npm run dev`, panggilan /api diteruskan ke engine (default http://localhost:8000).
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), "");
  const target = env.VITE_ENGINE_URL || "http://localhost:8000";
  return { plugins: [react()], build: { outDir: process.env.VERCEL ? "dist" : "../engine/web", emptyOutDir: true },
    server: { proxy: { "/api": { target, changeOrigin: true } } } };
});
