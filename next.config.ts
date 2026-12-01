import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "standalone",
  /* config options here */
  typescript: {
    ignoreBuildErrors: true,
  },
  reactStrictMode: false,
  /* El indicador de desarrollo (badge "N") vive por defecto en la esquina
     inferior izquierda, justo donde va el crédito del logo; lo movemos a
     la derecha. Solo afecta a `next dev`, nunca a producción. */
  devIndicators: {
    position: "bottom-right",
  },
};

export default nextConfig;
