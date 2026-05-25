import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        space: {
          50: "#f5f7fb",
          100: "#e6ebf5",
          800: "#0f172a",
          900: "#0a0e1a",
          950: "#05070f",
        },
        stardust: {
          400: "#fbbf24",
          500: "#f59e0b",
          600: "#d97706",
        },
        nebula: {
          400: "#a78bfa",
          500: "#8b5cf6",
        },
      },
      fontFamily: {
        sans: ["ui-sans-serif", "system-ui", "-apple-system", "Segoe UI", "Roboto", "sans-serif"],
        mono: ["ui-monospace", "Menlo", "Monaco", "Consolas", "monospace"],
      },
    },
  },
  plugins: [],
};

export default config;
