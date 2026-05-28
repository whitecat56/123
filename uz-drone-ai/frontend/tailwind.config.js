export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        void: "#050816",
        panel: "#0b1220",
        line: "#1b263b",
        neon: "#39ff88",
        cyanx: "#22d3ee",
        tactical: "#facc15",
        danger: "#ff3158",
      },
      boxShadow: {
        glow: "0 0 32px rgba(34, 211, 238, .28)",
        green: "0 0 34px rgba(57, 255, 136, .24)",
      },
      fontFamily: {
        tactical: ["Inter", "Segoe UI", "Arial", "sans-serif"],
      },
    },
  },
  plugins: [],
}
