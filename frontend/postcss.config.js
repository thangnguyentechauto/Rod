import type { Config } from "tailwindcss"
import tailwindcss from "tailwindcss"
import autoprefixer from "autoprefixer"

export default {
  plugins: [tailwindcss, autoprefixer],
} satisfies Config
