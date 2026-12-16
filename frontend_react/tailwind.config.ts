import type { Config } from "tailwindcss";

export default {
  darkMode: "class",
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        navy: {
          DEFAULT: "#101A29",
          light: "#192940",
          card: "#152338"
        },
        ivory: {
          DEFAULT: "#FAF5E9",
          soft: "#F2EBD9",
          card: "#FFFFFF"
        },
        gold: {
          DEFAULT: "#C6A064",
          soft: "#E8D5B2"
        },
        saffron: {
          DEFAULT: "#D68B42",
          deep: "#B9712B"
        },
        sage: {
          DEFAULT: "#426B58",
          soft: "#E9F2EE"
        }
      },
      fontFamily: {
        sans: [
          "Noto Sans",
          "Noto Sans Telugu",
          "Noto Sans Devanagari",
          "Segoe UI",
          "system-ui",
          "sans-serif"
        ]
      }
    }
  },
  plugins: []
} satisfies Config;
