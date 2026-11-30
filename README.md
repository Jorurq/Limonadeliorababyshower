# Invitación digital Baby Shower — Liora Virginia

Invitación web interactiva con tema de limonada para el baby shower de **Liora Virginia** (27 de diciembre de 2026 · Invitaoriente).

## Qué incluye

- **Sobre interactivo**: al tocarlo se abre y muestra la carta de invitación (animaciones con resorte).
- **Puesto de limonada** con la **cuenta regresiva en vivo** sobre el toldo hasta el día del evento.
- **Caja de "Abonos"** en la base del puesto: enlace al documento de información (Google Docs), con flecha animada que lo señala.
- **Cesta de limones "Listas de regalo"**: enlace a la lista de regalos en Listful (abre en pestaña nueva).
- Diseño responsive: se adapta a móvil y escritorio.

## Tecnología

- Next.js (App Router) + React 19 + TypeScript
- Tailwind CSS 4
- framer-motion (animaciones)

## Cómo correr el proyecto

Necesitas Node.js 20 o superior (o Bun).

```bash
npm install     # o: bun install
npm run dev     # o: bun run dev
```

Abre http://localhost:3000 en el navegador.

Para producción:

```bash
npm run build
npm start
```

## Estructura

| Ruta | Contenido |
| --- | --- |
| `src/app/page.tsx` | Toda la invitación: sobre, carta, puesto de limonada, cuenta regresiva y enlaces |
| `src/app/globals.css` | Estilos globales y fondo de mantel |
| `src/components/` | Componentes auxiliares (marco de la carta) |
| `public/img/` | Ilustraciones acuarela procesadas (con transparencia) |
| `scripts/` | Utilidades en Python usadas para preparar las imágenes (quitar fondo blanco, recortar) |

## Despliegue

La forma más simple es **Vercel**: importa el repositorio y Vercel detecta Next.js automáticamente, sin configuración adicional.

## Créditos

Ilustraciones acuarela de estilo limonada/limones. Fecha del evento: 27 de diciembre de 2026.
