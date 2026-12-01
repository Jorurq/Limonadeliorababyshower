import type { Metadata } from "next";
import { Great_Vibes, Cormorant_Garamond, Yesteryear } from "next/font/google";
import "./globals.css";
import { Toaster as SonnerToaster } from "@/components/ui/sonner";

// Tipografía script (caligrafía rosa, estilo limonada de verano)
const scriptFont = Great_Vibes({
  weight: "400",
  subsets: ["latin"],
  variable: "--font-script",
  display: "swap",
});

// Tipografía serif elegante (textos en versalitas)
const serifFont = Cormorant_Garamond({
  weight: ["400", "500", "600", "700"],
  subsets: ["latin"],
  variable: "--font-serif",
  display: "swap",
});

// Tipografía caligráfica retro vintage (etiquetas: lista de regalos, toca el sobre)
const caligrafiaFont = Yesteryear({
  weight: "400",
  subsets: ["latin"],
  variable: "--font-caligrafia",
  display: "swap",
});

export const metadata: Metadata = {
  title: "Baby Shower de Liora Virginia · Invitaoriente",
  description:
    "Cuando la vida te da limones... ¡se celebra un bebé! Acompáñanos en el baby shower de Liora Virginia: sobre, carta, puesto de limonada y picnic de verano. Domingo 27 de diciembre de 2026.",
  keywords: [
    "baby shower",
    "invitación digital",
    "limonada",
    "limones",
    "picnic de verano",
    "Liora Virginia",
    "Invitaoriente",
  ],
  openGraph: {
    title: "Baby Shower de Liora Virginia",
    description:
      "Cuando la vida te da limones... ¡se celebra un bebé! Toca el sobre y abre la invitación. Domingo 27 de diciembre de 2026, 3:30 pm.",
    type: "website",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="es" suppressHydrationWarning>
      <body
        className={`${scriptFont.variable} ${serifFont.variable} ${caligrafiaFont.variable} antialiased bg-background text-foreground`}
      >
        {children}
        <SonnerToaster position="top-center" richColors />
      </body>
    </html>
  );
}
