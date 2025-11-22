module.exports = {
  content: [
    "./src/**/*.{js,jsx,ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        neon: {
          pink: '#FF006E',
          cyan: '#00D9FF',
          purple: '#B537F2',
          green: '#39FF14',
          blue: '#0077FF',
        },
      },
      textShadow: {
        neon: '0 0 10px rgba(255, 0, 110, 0.8), 0 0 20px rgba(0, 217, 255, 0.8)',
      },
      boxShadow: {
        neon: '0 0 20px rgba(255, 0, 110, 0.6), 0 0 40px rgba(0, 217, 255, 0.4)',
      },
    },
  },
  plugins: [],
}
