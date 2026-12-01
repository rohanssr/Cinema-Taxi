/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: "class",
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        // Dark Mode: Deep Cinema Charcoal (Letterboxd / MUBI inspired)
        midnight: {
          DEFAULT: "#0D0F12",
          card: "#13171D",
          elevated: "#181D26",
          border: "rgba(255, 255, 255, 0.08)",
          subtle: "rgba(255, 255, 255, 0.04)",
          muted: "#94A3B8"
        },
        // Light Mode: Daylight Matinee
        matinee: {
          DEFAULT: "#F8FAFC",
          card: "#FFFFFF",
          elevated: "#F1F5F9",
          border: "rgba(15, 23, 42, 0.08)",
          subtle: "rgba(15, 23, 42, 0.04)",
          muted: "#64748B"
        },
        // Accents - strictly reserved
        taxi: {
          DEFAULT: "#FACC15", // Taxi Yellow
          hover: "#EAB308",
          muted: "#FEF08A",
          glow: "rgba(250, 204, 21, 0.12)"
        },
        cinema: {
          DEFAULT: "#E11D48", // Cinema Red
          hover: "#BE123C",
          muted: "#FECDD3",
          glow: "rgba(225, 29, 72, 0.12)"
        }
      },
      fontFamily: {
        sans: ["var(--font-sans)", "Inter", "-apple-system", "BlinkMacSystemFont", "Segoe UI", "sans-serif"],
        serif: ["var(--font-serif)", "Instrument Serif", "Georgia", "serif"],
        display: ["var(--font-serif)", "Instrument Serif", "Georgia", "serif"]
      }
    },
  },
  plugins: [],
};
