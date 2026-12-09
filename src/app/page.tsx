"use client";

import { useEffect, useRef, useState, type ReactNode } from "react";
import { createPortal } from "react-dom";
import Image from "next/image";
import { AnimatePresence, motion } from "framer-motion";
import { WAVY_OUTER, WAVY_INNER } from "@/components/card-frame";

/* ============================================================
   Idea #1 — El sobre sobre el mantel
   Sobre cerrado (mostaza) -> clic -> sobre abierto (forro de limones)
   Limón girando detrás del sobre, asomando la mitad superior.
   Idea #2 — La carta debajo del sobre, oculta hasta abrirlo.
   Caja de limones bajo la carta: abre la ventana con la información de transferencias.
   ============================================================ */

function HeartSep({ className = "" }: { className?: string }) {
  return (
    <div className={`flex items-center justify-center gap-3 ${className}`} aria-hidden>
      <span className="h-px w-16 bg-[#F0B7C9]" />
      <svg width="13" height="13" viewBox="0 0 24 24" fill="#E36C8D">
        <path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z" />
      </svg>
      <span className="h-px w-16 bg-[#F0B7C9]" />
    </div>
  );
}

/* Panel de una cuenta dentro de la ventana de regalos: etiqueta
   caligráfica rosa + flecha amarilla (como en la tarjeta que envió la
   familia) y los datos a la derecha. El botón del círculo copia los
   datos de esa cuenta al portapapeles y avisa con una píldora
   "¡Copiado!" que se desvanece sola. */
function CuentaPanel({ label, labelW = "w-[68px]", copy, children }: { label: string; labelW?: string; copy: string; children: ReactNode }) {
  const [copiado, setCopiado] = useState(false);
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null);
  useEffect(() => () => clearTimeout(timer.current ?? undefined), []);

  const copiar = async () => {
    try {
      await navigator.clipboard.writeText(copy);
    } catch {
      /* Respaldo para navegadores sin Clipboard API (contexto no seguro):
         textarea oculta + execCommand, el método clásico. */
      const ta = document.createElement("textarea");
      ta.value = copy;
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      try {
        document.execCommand("copy");
      } catch {
        /* nada más: el usuario puede seleccionar a mano */
      }
      ta.remove();
    }
    setCopiado(true);
    if (timer.current) clearTimeout(timer.current);
    timer.current = setTimeout(() => setCopiado(false), 2000);
  };

  return (
    <div className="relative flex items-center gap-1.5 rounded-2xl bg-[#f1c3d9] px-3 py-3">
      <span
        aria-hidden
        className={`font-caligrafia ${labelW} shrink-0 text-right text-[24px] leading-none text-[#cd6a95]`}
      >
        {label}
      </span>
      <svg viewBox="0 0 56 22" aria-hidden className="h-[18px] w-9 shrink-0 rotate-6">
        <path d="M3 11h39" stroke="#f5d75e" strokeWidth="4" strokeLinecap="round" fill="none" />
        <path
          d="M37 3.5L51 11l-16 6.5"
          stroke="#f5d75e"
          strokeWidth="4"
          strokeLinecap="round"
          strokeLinejoin="round"
          fill="none"
        />
      </svg>
      <div className="min-w-0 flex-1 space-y-0.5 text-[12.5px] font-medium leading-snug text-[#33222e]">
        {children}
      </div>
      {/* Botón copiar: círculo blanco con el icono de portapapeles; al
          pulsar cambia a un check y suelta la píldora "¡Copiado!". */}
      <button
        type="button"
        onClick={copiar}
        aria-label={`Copiar los datos de la cuenta de ${label}`}
        className="absolute right-1.5 top-1.5 z-10 flex h-8 w-8 items-center justify-center rounded-full bg-white/85 text-[#cd6a95] shadow-[0_2px_7px_rgba(140,47,86,0.22)] transition hover:bg-white active:scale-90 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#cd6a95]"
      >
        {copiado ? (
          <svg viewBox="0 0 20 20" aria-hidden className="h-4 w-4">
            <path d="M4 10.5l4 4 8-9" stroke="#4a9d5c" strokeWidth="2.6" strokeLinecap="round" strokeLinejoin="round" fill="none" />
          </svg>
        ) : (
          <svg viewBox="0 0 20 20" aria-hidden className="h-4 w-4">
            <rect x="7" y="6.5" width="9" height="11" rx="2" stroke="currentColor" strokeWidth="1.8" fill="none" />
            <path d="M13 4.5H6.5A2.5 2.5 0 004 7v7" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" fill="none" />
          </svg>
        )}
      </button>
      <AnimatePresence>
        {copiado && (
          <motion.span
            initial={{ opacity: 0, y: 6, scale: 0.85 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: -6, scale: 0.9 }}
            transition={{ duration: 0.22, ease: "easeOut" }}
            className="pointer-events-none absolute -top-2.5 right-2 z-20 rounded-full bg-[#8c2f56] px-2.5 py-0.5 text-[11px] font-semibold text-white shadow-[0_3px_8px_rgba(58,16,36,0.35)]"
          >
            ¡Copiado!
          </motion.span>
        )}
      </AnimatePresence>
    </div>
  );
}

/* Ventana de información de regalos: recrea la tarjeta que envió la
   familia con el mismo formato, colores y fondo (rayas amarillo/rosa,
   panel nube con la nota, título y paneles de cuentas con etiqueta
   caligráfica y flecha amarilla). Se cierra con la X, clic fuera o
   Escape. Va con createPortal para escapar del translate del
   contenedor del sobre en escritorio: un position:fixed dentro de un
   ancestro con transform se centraría mal. */
function VentanaAbonos({ onClose }: { onClose: () => void }) {
  return (
    <div
      className="fixed inset-0 z-[80] flex items-center justify-center bg-[#402032]/50 p-4 backdrop-blur-[3px]"
      onClick={onClose}
      role="presentation"
    >
      <motion.div
        role="dialog"
        aria-modal="true"
        aria-label="Información para enviar tu regalo a Liora"
        className="relative w-full max-w-[440px] rounded-[26px] border-[3px] border-[#e79ec0] shadow-[0_24px_60px_rgba(58,16,36,0.45)]"
        style={{
          background:
            "repeating-linear-gradient(90deg, #fdf4bd 0px, #fdf4bd 46px, #f4c9dd 46px, #f4c9dd 92px)",
        }}
        onClick={(e) => e.stopPropagation()}
        initial={{ opacity: 0, scale: 0.9, y: 26 }}
        animate={{ opacity: 1, scale: 1, y: 0 }}
        transition={{ type: "spring", stiffness: 300, damping: 26 }}
      >
        {/* Decoración acuarela: reutiliza los limones y la cinta del sitio */}
        <Image
          src="/img/lemon-bunch.png"
          alt=""
          aria-hidden
          width={736}
          height={1104}
          className="pointer-events-none absolute -left-4 -top-6 z-0 w-20 -rotate-6 drop-shadow-[0_6px_10px_rgba(122,77,11,0.18)]"
        />
        <Image
          src="/img/bow-pink.png"
          alt=""
          aria-hidden
          width={582}
          height={580}
          className="pointer-events-none absolute -right-3 -top-4 z-0 w-16 rotate-12 drop-shadow-[0_6px_10px_rgba(122,77,11,0.18)]"
        />
        <Image
          src="/img/lemon-branch.png"
          alt=""
          aria-hidden
          width={654}
          height={725}
          className="pointer-events-none absolute -bottom-5 -right-4 z-0 w-24 rotate-[16deg] drop-shadow-[0_6px_10px_rgba(122,77,11,0.18)]"
        />
        <button
          type="button"
          onClick={onClose}
          aria-label="Cerrar la información de regalos"
          className="absolute right-3 top-3 z-20 flex h-9 w-9 items-center justify-center rounded-full bg-[#f1c3d9] text-[#8c2f56] shadow-[0_3px_10px_rgba(140,47,86,0.35)] transition hover:bg-[#eeb2cd] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#cd6a95]"
        >
          <svg viewBox="0 0 20 20" aria-hidden className="h-4 w-4">
            <path d="M5 5l10 10M15 5L5 15" stroke="currentColor" strokeWidth="2.6" strokeLinecap="round" />
          </svg>
        </button>
        <div className="relative z-10 max-h-[86dvh] space-y-3 overflow-y-auto rounded-[23px] px-4 pb-6 pt-7">
          {/* Panel nube con la nota de la familia */}
          <div className="rounded-[36px] rounded-tl-[52px] rounded-br-[52px] bg-[#f6dbe7] px-5 py-4 text-center text-[13px] leading-relaxed text-[#2b1a24]">
            <p>Hola,</p>
            <p>
              un placer saludarte nuevamente. Habilite esta opción de regalos para todas las
              personas, familiares y amistades que no pueden asistir pero que si gustarían dejar un
              presente para Liora.
            </p>
            <p>
              Cualquier transferencia que hagan, deben dejar la captura por mi WhatsApp por favor y
              muchas gracias por todo el cariño.
            </p>
          </div>
          <p className="text-center font-caligrafia text-[19px] leading-snug text-[#c26189]">
            "No es obligatorio y es lo que ustedes deseen"
          </p>
          <h2 className="text-center text-[22px] font-extrabold tracking-[0.04em] text-[#16090f]">
            CUENTAS DISPONIBLES
          </h2>
          <CuentaPanel
            label="Chile"
            copy={"Hecsandry Prada\nRUT: 27.371.540-1\nBanco de Chile · Cuenta Vista\nN°: 00-015-92230-44\nphanydjes@gmail.com"}
          >
            <p>Hecsandry Prada</p>
            <p>27.371.540-1</p>
            <p>Banco de Chile</p>
            <p>Cuenta Vista</p>
            <p>00-015-92230-44</p>
            <p className="break-all">phanydjes@gmail.com</p>
          </CuentaPanel>
          <CuentaPanel
            label="Venezuela"
            labelW="w-[86px]"
            copy={"Pago móvil:\nBDV (0102) 04242568835\nC.I.: 26766033"}
          >
            <p>Pago móvil:</p>
            <p>BDV (0102) 04242568835 26766033</p>
          </CuentaPanel>
          <CuentaPanel
            label="Binance"
            copy={"Binance\nID: 1216487020\nCorreo: phanydjes@gmail.com"}
          >
            <p>ID: 1216487020</p>
            <p>O Correo:</p>
            <p className="break-all">phanydjes@gmail.com</p>
          </CuentaPanel>
          <CuentaPanel
            label="PayPal"
            copy={"PayPal\nCorreo: phaniealexsa@outlook.com"}
          >
            <p>Correo:</p>
            <p className="break-all">phaniealexsa@outlook.com</p>
          </CuentaPanel>
          <CuentaPanel
            label="Zelle"
            copy={"Zelle de bebecitosenlinea (No coloques msj)\nOpción 1: 561 887 8621 — Iraiza Seijas\nOpción 2: Bebecitosenlineaimportcorp@gmail.com"}
          >
            <p>Opción 1:</p>
            <p>561 887 8621</p>
            <p>Iraiza Seijas</p>
            <p>No coloques msj</p>
            <p className="pt-1">Opción 2:</p>
            <p className="break-all">Bebecitosenlineaimportcorp@gmail.com</p>
            <p>Zelle de bebecitosenlinea</p>
            <p>No coloques msj</p>
          </CuentaPanel>
        </div>
      </motion.div>
    </div>
  );
}

/* Puesto de limonada acuarela: la cesta de la base abre la ventana de
   información de transferencias y el cuadro del salón/hora abre Google
   Maps. */
function StandInfo({ className = "" }: { className?: string }) {
  const [abonosOpen, setAbonosOpen] = useState(false);

  /* Escape cierra y se bloquea el scroll de fondo mientras está abierta. */
  useEffect(() => {
    if (!abonosOpen) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") setAbonosOpen(false);
    };
    window.addEventListener("keydown", onKey);
    const prev = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => {
      window.removeEventListener("keydown", onKey);
      document.body.style.overflow = prev;
    };
  }, [abonosOpen]);

  return (
    <div className={`pointer-events-none ${className}`}>
      <div className="relative">
        <Image
          src="/img/puesto-limonada.png"
          alt=""
          width={640}
          height={842}
          className="h-auto w-full drop-shadow-[0_14px_26px_rgba(122,77,11,0.24)]"
        />
        {/* Decoración del techo: la osita de globos saltarina POSADA en la
            esquina superior izquierda del toldo (el cartel se quitó). El
            toldo tiene la barra alta con bordes verticales (14.4%..84.7%
            del ancho en las filas 0.6%..4%) y luego se abre en diagonal
            hasta 4.8%..94.8% (fila 18%) antes de cerrarse en el faldón
            ondulado. La osita (28% de ancho) centrada en (22.5%, 6.2%),
            SUBIDA un poco más a petición (antes 8%): la simulación fila a
            fila contra el borde real deja margen de ~1.25% a la izquierda
            en reposo y ~0.55% en el ápice del salto (para no rozar el
            borde diagonal se compensó +1% a la derecha, 21.5% -> 22.5%)
            y ~5.8% al fondo. Asoma ~5.8% del ALTO del contenedor por
            encima del borde superior del toldo en reposo y ~6.7% en el
            ápice (la puntita de los globos), como quien se sienta en la
            esquina; sobre el top del contenedor son ~5.2% y ~6.1% (≈27px
            en móvil), aún dentro del hueco mt-12 (48px) que separa el
            puesto de la carta. Su cuadrante superior izquierdo es
            transparente (los globos van arriba a la derecha), por eso
            puede pegarse tanto a la esquina. El cuadro de ubicación
            empieza en el 25.2% del alto: no chocan. */}
        <span
          aria-hidden
          className="pointer-events-none absolute left-[22.5%] top-[6.2%] z-0 w-[28%] -translate-x-1/2 -translate-y-1/2"
        >
          {/* Osita saltarina: mismo bucle sutil que "Presione aquí"
              (sube 4px y baja, 1.2s). El posicionamiento queda en el span
              exterior y el salto en el span interior, para que la
              animación nunca pise el centrado del toldo. */}
          <motion.span
            className="block"
            animate={{ y: [0, -4, 0] }}
            transition={{ duration: 1.2, repeat: Infinity, ease: "easeInOut", times: [0, 0.45, 1] }}
          >
            <Image
              src="/img/osita.png"
              alt=""
              aria-hidden
              width={892}
              height={962}
              className="h-auto w-full drop-shadow-[0_6px_10px_rgba(122,77,11,0.18)]"
            />
          </motion.span>
        </span>
        {/* Cesta de abonos en la base del puesto: ya no es un enlace
            externo; al pulsarla abre la ventana con la información de
            transferencias (VentanaAbonos). */}
        <button
          type="button"
          onClick={() => setAbonosOpen(true)}
          aria-label="Ver la información para enviar tu regalo a Liora"
          aria-haspopup="dialog"
          className="pointer-events-auto group absolute bottom-[-2%] left-[64%] w-[40%] -translate-x-1/2 cursor-pointer focus-visible:outline-none"
        >
          <motion.span
            className="block"
            whileHover={{ scale: 1.06, rotate: -2 }}
            whileTap={{ scale: 0.92, rotate: 1 }}
            transition={{ type: "spring", stiffness: 320, damping: 14 }}
          >
            <Image
              src="/img/caja-docs.png"
              alt=""
              aria-hidden
              width={700}
              height={709}
              className="w-full drop-shadow-[0_10px_18px_rgba(122,77,11,0.28)]"
            />
          </motion.span>
        </button>
        {/* Letrero "Abonos": señala la cesta de transferencias y salta para llamar la atención */}
        <motion.span
          aria-hidden
          className="pointer-events-none absolute left-[79%] top-[71%] z-10 block w-[34%]"
          animate={{ x: [0, -10, 0] }}
          transition={{ duration: 1.3, repeat: Infinity, ease: "easeInOut" }}
        >
          <Image
            src="/img/letrero-abonos.png"
            alt=""
            width={800}
            height={397}
            className="w-full drop-shadow-[0_8px_14px_rgba(122,77,11,0.22)]"
          />
        </motion.span>
        {/* Cuadro con ubicación y hora: imagen con el texto ya integrado
            (cuadro-ubicacion.png, limones + flor azahar a la izquierda).
            Ampliado y corrido a la derecha (44% -> 48% de ancho, centro
            47% -> 51%): más grande y legible, sin cubrir el toldo, el
            poste ni los vasos del puesto (verificado con simulación).
            Además es un BOTÓN: abre Google Maps. */}
        <a
          href="https://maps.app.goo.gl/Nb9ZfN7Y5V13pWHWA?g_st=ic"
          target="_blank"
          rel="noopener noreferrer"
          aria-label="Ver la ubicación del baby shower en Google Maps (enlace externo)"
          className="pointer-events-auto absolute left-[51%] top-[36%] z-20 w-[48%] -translate-x-1/2 -translate-y-1/2 focus-visible:outline-none"
        >
          <motion.span
            className="block"
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.94 }}
            transition={{ type: "spring", stiffness: 320, damping: 16 }}
          >
            <Image
              src="/img/cuadro-ubicacion.png"
              alt="Ubicación: Escanilla 1035, salón Sky-Gourmet torre B. Hora: 17:00"
              width={900}
              height={535}
              className="h-auto w-full drop-shadow-[0_10px_16px_rgba(122,77,11,0.22)]"
            />
          </motion.span>
        </a>
        {/* Aviso "Presione aquí" debajo del cuadro: mismo destino (Google
            Maps). Color vino (#ad324e) muestreado de las letras del propio
            cuadro y fuente caligráfica del sitio, a juego con el cuadro.
            Pegado al cuadro: el borde inferior que cruza el ancho del cuadro
            termina en el 41.2% del alto del contenedor (medido por píxeles),
            así que el texto arranca al 41.7% para quedar a ~2px de la madera.
            Y SALTA en bucle (-4px) para llamar la atención, rozando el cuadro
            en el punto más alto del salto, como el letrero de Abonos. */}
        <a
          href="https://maps.app.goo.gl/Nb9ZfN7Y5V13pWHWA?g_st=ic"
          target="_blank"
          rel="noopener noreferrer"
          aria-label="Presione aquí para ver la ubicación en Google Maps (enlace externo)"
          className="pointer-events-auto absolute left-[50%] top-[41.7%] z-20 -translate-x-1/2 whitespace-nowrap focus-visible:outline-none"
        >
          <motion.span
            className="block font-caligrafia leading-tight text-[#ad324e] text-[17px] lg:text-[13px] xl:text-[15px]"
            animate={{ y: [0, -4, 0] }}
            transition={{ duration: 1.2, repeat: Infinity, ease: "easeInOut", times: [0, 0.45, 1] }}
            whileHover={{ scale: 1.08, transition: { type: "spring", stiffness: 320, damping: 16 } }}
            whileTap={{ scale: 0.92, transition: { type: "spring", stiffness: 320, damping: 16 } }}
          >
            Presione aquí
          </motion.span>
        </a>
        {abonosOpen &&
          createPortal(<VentanaAbonos onClose={() => setAbonosOpen(false)} />, document.body)}
      </div>
    </div>
  );
}

/* Piezas de la decoración flotante: rodajas de limón amarillas y rosas
   GIRANDO alrededor de toda la página. Cada una con su posición (clases
   literales para que el JIT de Tailwind las compile), tamaño variado —
   algunas GRANDES y otras pequeñas para dar dinamismo — la dirección del
   giro (horaria/antihoraria), la duración y un desfase para que no vayan
   sincronizadas. Alternan rosa/amarilla y lado izquierdo/derecho en dos
   columnas para que nunca se repitan dos iguales seguidas. */
const PIEZAS_DECOR = [
  { src: "/img/rodaja-rosa.png",  w: 571, h: 571, clase: "left-[2%] top-[2.5%] w-[64px] lg:w-[96px]",   dir: 1,  dur: 12,   delay: 0 },
  { src: "/img/rodaja-limon.png", w: 536, h: 536, clase: "right-[2.5%] top-[7%] w-[34px] lg:w-[50px]",  dir: -1, dur: 14,   delay: 0.8 },
  { src: "/img/rodaja-limon.png", w: 536, h: 536, clase: "left-[1.5%] top-[18%] w-[36px] lg:w-[54px]",  dir: 1,  dur: 11,   delay: 0.4 },
  { src: "/img/rodaja-rosa.png",  w: 571, h: 571, clase: "right-[2%] top-[27%] w-[58px] lg:w-[86px]",   dir: -1, dur: 13,   delay: 1.1 },
  { src: "/img/rodaja-rosa.png",  w: 571, h: 571, clase: "left-[2.5%] top-[37%] w-[42px] lg:w-[62px]",  dir: 1,  dur: 12.5, delay: 0.6 },
  { src: "/img/rodaja-limon.png", w: 536, h: 536, clase: "right-[3%] top-[46%] w-[46px] lg:w-[68px]",   dir: 1,  dur: 14.5, delay: 0.2 },
  { src: "/img/rodaja-limon.png", w: 536, h: 536, clase: "left-[2%] top-[55%] w-[60px] lg:w-[90px]",    dir: -1, dur: 11.5, delay: 0.9 },
  { src: "/img/rodaja-rosa.png",  w: 571, h: 571, clase: "right-[1.5%] top-[65%] w-[36px] lg:w-[54px]", dir: 1,  dur: 12,   delay: 1.3 },
  { src: "/img/rodaja-rosa.png",  w: 571, h: 571, clase: "left-[3%] top-[75%] w-[34px] lg:w-[52px]",    dir: -1, dur: 13.5, delay: 0.5 },
  { src: "/img/rodaja-limon.png", w: 536, h: 536, clase: "right-[2.5%] top-[85%] w-[62px] lg:w-[92px]", dir: 1,  dur: 14,   delay: 0.7 },
  { src: "/img/rodaja-limon.png", w: 536, h: 536, clase: "left-[2%] top-[93%] w-[46px] lg:w-[68px]",    dir: -1, dur: 11,   delay: 1.5 },
];

function PiezaDecor({ p, i }: { p: (typeof PIEZAS_DECOR)[number]; i: number }) {
  return (
    <motion.span
      className={`absolute block opacity-95 ${p.clase}`}
      initial={{ opacity: 0, scale: 0.5 }}
      animate={{ opacity: 0.95, scale: 1 }}
      transition={{ duration: 0.5, ease: "easeOut", delay: 0.12 * i }}
    >
      {/* Giro continuo: linear para velocidad constante, cada rodaja con su
          dirección y su desfase para que no vayan al unísono. */}
      <motion.span
        className="block"
        animate={{ rotate: p.dir === -1 ? -360 : 360 }}
        transition={{ duration: p.dur, repeat: Infinity, ease: "linear", delay: p.delay }}
      >
        <Image
          src={p.src}
          alt=""
          width={p.w}
          height={p.h}
          className="h-auto w-full drop-shadow-[0_5px_9px_rgba(122,77,11,0.16)]"
        />
      </motion.span>
    </motion.span>
  );
}

export default function Home() {
  const [open, setOpen] = useState(false);

  return (
    <main className="plaid-bg relative isolate min-h-dvh overflow-x-hidden">
      {/* Decoración flotante alrededor de toda la página: al abrir el sobre
          aparecen rodajas de limón amarillas y rosas GIRANDO por los bordes,
          en tamaños variados (algunas grandes y otras pequeñas) para dar
          dinamismo. Va con -z-10 (main lleva isolate) para quedar SOBRE el
          fondo plaid y DETRÁS de todo el contenido, asomando por los bordes;
          no captura el clic y se desvanece al cerrar el sobre. */}
      <AnimatePresence>
        {open && (
          <motion.div
            key="decoracion"
            aria-hidden
            className="pointer-events-none absolute inset-0 -z-10"
            exit={{ opacity: 0, transition: { duration: 0.35, ease: "easeOut" } }}
          >
            {PIEZAS_DECOR.map((p, i) => (
              <PiezaDecor key={`${p.src}-${i}`} p={p} i={i} />
            ))}
          </motion.div>
        )}
      </AnimatePresence>
      {/* ---------- Idea #1 · El sobre ---------- */}
      <section
        id="sobre"
        className="flex min-h-dvh flex-col items-center justify-center px-4 pt-8 pb-10"
      >
        {/* Contenedor base: el sobre (y, al abrirlo, la carta colgada de su borde
            derecho y el puesto a la derecha de la carta). Al abrir, el conjunto
            se desliza a la izquierda para que [sobre · carta · puesto] quede
            centrado y el puesto quede AL LADO de la carta sin tapar el sobre. */}
        <div
          className={`relative flex w-fit flex-col items-center transition-transform duration-700 ease-out ${
            open
              ? "delay-300 lg:-translate-x-[250px] xl:-translate-x-[294px] xl:translate-y-[12px]"
              : ""
          }`}
        >
          <button
          type="button"
          onClick={() => setOpen((v) => !v)}
          aria-label={open ? "Cerrar el sobre" : "Abrir el sobre"}
          aria-pressed={open}
          className="relative h-[calc(min(78vw,480px)*1.2841)] w-[min(78vw,480px)] transition-transform duration-300 hover:scale-[1.02] focus-visible:outline-none"
        >
          <AnimatePresence mode="wait" initial={false}>
            {open ? (
              <motion.div
                key="abierto"
                className="absolute inset-0 flex items-center justify-center"
                initial={{ opacity: 0, scale: 0.78, y: 34, rotate: 5 }}
                animate={{ opacity: 1, scale: 1, y: 0, rotate: 0 }}
                exit={{ opacity: 0, scale: 0.9, y: 18, rotate: -2 }}
                transition={{ type: "spring", stiffness: 210, damping: 17, mass: 0.9 }}
              >
                {/* Bloque con la MISMA geometría del estado cerrado (limón + sobre):
                    alto = 0.5W (zona del limón) + 0.7841W (sobre) -> aspect 820/1053.
                    Así el cuerpo del sobre abierto cae exactamente donde está el cerrado. */}
                <div className="float-soft relative w-full">
                  <div aria-hidden className="aspect-[820/1053] w-full" />

                  {/* Racimo de limones — parte superior, pegado al borde izquierdo */}
                  <Image
                    src="/img/lemon-bunch.png"
                    alt=""
                    aria-hidden
                    width={736}
                    height={1104}
                    className="pointer-events-none absolute left-[-34px] top-[6%] z-0 w-[20vw] drop-shadow-[0_10px_16px_rgba(122,77,11,0.2)] sm:left-[-88px] sm:top-[-4%] sm:w-[132px] lg:left-[-4%] lg:top-[-4%] lg:w-[32%]"
                  />
                  {/* Cesta de limones — parte inferior, pegada al borde izquierdo */}
                  <Image
                    src="/img/basket.png"
                    alt=""
                    aria-hidden
                    width={736}
                    height={736}
                    className="pointer-events-none absolute bottom-[2%] left-[-36px] z-0 w-[20vw] drop-shadow-[0_10px_16px_rgba(122,77,11,0.2)] sm:bottom-[1%] sm:left-[-84px] sm:w-[128px] lg:bottom-0 lg:left-[-6%] lg:w-[27%] xl:left-[-12%]"
                  />

                  {/* Cuerpo del sobre abierto: mismo ancho de cuerpo y misma base que el cerrado */}
                  <div className="envelope-shadow absolute bottom-0 left-1/2 z-10 w-[101%] -translate-x-1/2">
                    <Image
                      src="/img/envelope-open.png"
                      alt="Sobre abierto de Liora Virginia con forro de limones acuarela"
                      width={537}
                      height={642}
                      priority
                      className="h-auto w-full"
                    />
                  </div>
                </div>
              </motion.div>
            ) : (
              <motion.div
                key="cerrado"
                className="absolute inset-0 flex items-center justify-center"
                initial={{ opacity: 0, scale: 0.94 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 0.9, y: -16, rotate: -4 }}
                transition={{ duration: 0.32, ease: "easeOut" }}
              >
                <div className="float-soft relative w-full">
                  {/* Limón girando: la mitad inferior queda detrás del sobre */}
                  <div
                    aria-hidden
                    className="pointer-events-none absolute inset-x-0 top-0 z-0"
                  >
                    <Image
                      src="/img/lemon-spin.png"
                      alt=""
                      width={480}
                      height={480}
                      className="spin-slow h-auto w-full"
                    />
                    {/* Texto arqueado fijo pegado al BORDE de la rodaja (no gira con él).
                        La rodaja es un círculo perfecto: centro (240,238), radio ~204.
                        La línea base del texto va en r=198 para que las letras se
                        apoyen justo sobre el borde exterior, sin cubrir la pulpa. */}
                    <svg
                      viewBox="0 0 480 480"
                      className="absolute inset-0 h-full w-full overflow-visible"
                    >
                      <path
                        id="arco-invitacion"
                        d="M 45.1 203.6 A 198 198 0 0 1 434.9 203.6"
                        fill="none"
                      />
                      <text
                        fill="#ED8AA8"
                        fontSize="54"
                        stroke="#FFF7E6"
                        strokeWidth="9"
                        strokeLinejoin="round"
                        className="font-script"
                        style={{ paintOrder: "stroke" }}
                      >
                        <textPath href="#arco-invitacion" startOffset="50%" textAnchor="middle">Estás invitado</textPath>
                      </text>
                    </svg>
                  </div>
                  <div aria-hidden className="aspect-square w-full" />
                  <div className="envelope-shadow relative z-10 -mt-[50%]">
                    <Image
                      src="/img/envelope-closed.png"
                      alt="Sobre cerrado color mostaza de Liora Virginia"
                      width={820}
                      height={643}
                      priority
                      className="h-auto w-full"
                    />
                    {/* Lazo de cuadros en el pliegue de cierre (punta de la solapa) */}
                    <Image
                      src="/img/bow-gingham.png"
                      alt=""
                      aria-hidden
                      width={681}
                      height={693}
                      className="pointer-events-none absolute left-1/2 top-[67%] w-[26%] -translate-x-1/2 -translate-y-1/2 drop-shadow-[0_5px_9px_rgba(122,77,11,0.35)]"
                    />
                  </div>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </button>

        {/* Puesto de limonada en móvil: bloque grande y legible DEBAJO de la carta
            (order-last lo manda después de la carta, que queda justo tras el sobre).
            El mt-12 separa el puesto de la carta. */}
        {open && (
          <div id="puesto-movil" className="order-last mt-12 flex w-full justify-center lg:hidden">
            <StandInfo className="w-[min(86vw,380px)]" />
          </div>
        )}

        {/* ---------- Idea #2 · La carta ----------
            Alineada a la DERECHA del sobre y tocando su esquina inferior derecha:
            en móvil queda justo debajo del sobre (antes del puesto de limonada);
            en escritorio cuelga del borde derecho del sobre,
            apoyada en su misma base. */}
        <AnimatePresence>
          {open && (
            <motion.div
              id="carta"
              className="relative z-20 mt-5 w-[min(68vw,270px)] lg:absolute lg:-mt-[26px] lg:top-auto lg:bottom-0 lg:left-full lg:right-auto lg:-ml-[36px] lg:mr-0 lg:w-[260px] xl:w-[300px]"
              initial={{ opacity: 0, y: 56, scale: 0.97 }}
              animate={{
                opacity: 1,
                y: 0,
                scale: 1,
                transition: { type: "spring", stiffness: 170, damping: 20, delay: 0.2 },
              }}
              exit={{
                opacity: 0,
                y: 28,
                scale: 0.98,
                transition: { duration: 0.28, ease: "easeOut" },
              }}
            >
              <div className="relative flex w-full flex-col items-center">
          {/* Puesto de limonada AL LADO de la carta (a su derecha), apoyado en
              la misma base que el sobre. En móvil pasa a ser un bloque grande
              debajo del sobre (ver abajo). */}
          <StandInfo
            className="absolute bottom-0 left-full z-0 hidden ml-4 w-[240px] lg:block xl:ml-6 xl:w-[300px]"
          />
          {/* Tarjeta estilo "Ciao Bella": marco ondulado doble rosa sobre crema */}
          <div className="relative w-full drop-shadow-[0_16px_30px_rgba(122,77,11,0.24)]">
            <svg
              viewBox="0 0 800 1000"
              preserveAspectRatio="none"
              aria-hidden
              className="absolute inset-0 h-full w-full"
            >
              <path
                d={WAVY_OUTER}
                fill="#FFFAF2"
                stroke="#F0A2C0"
                strokeWidth="10"
                strokeLinejoin="round"
              />
              <path d={WAVY_INNER} fill="none" stroke="#F3B9CF" strokeWidth="3" />
            </svg>

            <div className="relative z-10 px-7 pb-12 pt-16 text-center sm:px-10">
              <p className="font-script text-[44px] leading-[1.05] text-[#E36C8D]">
                Ciao Bella
              </p>
              <HeartSep className="mt-2" />
              <p className="smallcaps mt-4 text-[11px] font-semibold tracking-[0.5em] text-[#D98CA6]">
                WELCOME TO
              </p>
              <p className="font-serif2 mt-4 text-[26px] font-semibold tracking-[0.14em] text-[#E36C8D] lg:text-[28px]">
                {"LIORA"}
              </p>
              <p className="font-serif2 mt-1 text-[26px] font-semibold tracking-[0.14em] text-[#E36C8D] lg:text-[28px]">
                {"VIRGINIA’S"}
              </p>
              <p className="font-script mt-1 text-[36px] leading-tight text-[#E36C8D]">
                baby shower
              </p>
              <HeartSep className="mt-4" />
              <p className="smallcaps font-serif2 mt-4 text-[13px] font-semibold tracking-[0.32em] text-[#a97891]">
                DEC. 27, 2026
              </p>
            </div>

            {/* Moño rosa sobre el borde superior */}
            <Image
              src="/img/bow-pink.png"
              alt=""
              aria-hidden
              width={582}
              height={580}
              className="absolute -top-9 left-1/2 z-20 w-[84px] -translate-x-1/2 drop-shadow-[0_6px_10px_rgba(122,77,11,0.25)]"
            />
            {/* Rama de limones esquina superior derecha */}
            <Image
              src="/img/lemon-branch.png"
              alt=""
              aria-hidden
              width={654}
              height={725}
              className="absolute -right-6 -top-6 z-20 w-24 -scale-x-100 drop-shadow-[0_8px_14px_rgba(122,77,11,0.18)]"
            />
            {/* Rama de limones esquina inferior izquierda */}
            <Image
              src="/img/lemon-branch.png"
              alt=""
              aria-hidden
              width={654}
              height={725}
              className="absolute -bottom-6 -left-6 z-20 w-28 rotate-180 -scale-x-100 drop-shadow-[0_8px_14px_rgba(122,77,11,0.18)]"
            />
          </div>

          {/* Botón de la lista de regalos. */}
          <div className="mt-8 flex items-end justify-center gap-2.5">
            {/* Caja de regalos: abre la lista de regalos (enlace externo) */}
            <a
              href="https://www.listful.com/babyshowerlv/list/baby-shower-liora-f6410dd6"
              target="_blank"
              rel="noopener noreferrer"
              aria-label="Abrir la lista de regalos de Liora (enlace externo)"
              className="group flex w-fit flex-col items-center gap-1.5 focus-visible:outline-none"
            >
              {/* Título animado: cada letra flota en ola (desfase progresivo)
                  para llamar la atención sin distraer del estilo vintage. */}
              <span className="font-caligrafia text-[22px] leading-tight text-[#6e3b47]">
                {"Listas de regalo".split("").map((letra, i) => (
                  <motion.span
                    key={`${letra}-${i}`}
                    className="inline-block"
                    animate={{ y: [0, -4, 0] }}
                    transition={{
                      duration: 1.8,
                      repeat: Infinity,
                      ease: "easeInOut",
                      delay: i * 0.09,
                    }}
                  >
                    {letra === " " ? "\u00A0" : letra}
                  </motion.span>
                ))}
              </span>
              <motion.span
                className="block"
                whileHover={{ scale: 1.06, rotate: -2 }}
                whileTap={{ scale: 0.92, rotate: 1 }}
                transition={{ type: "spring", stiffness: 320, damping: 14 }}
              >
                <Image
                  src="/img/caja-lista.png"
                  alt=""
                  aria-hidden
                  width={700}
                  height={793}
                  className="w-[185px] xl:w-[130px] drop-shadow-[0_10px_18px_rgba(122,77,11,0.28)]"
                />
              </motion.span>
            </a>

            </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
        </div>

        <p
          className={`${open ? "invisible lg:visible " : ""}font-caligrafia mt-6 lg:mt-12 text-[24px] leading-tight text-[#6e3b47]`}
        >
          {open ? "Toca de nuevo para cerrarlo" : "Toca el sobre para abrirlo"}
        </p>
      </section>

      {/* Crédito discreto de la creadora: fijo en la esquina inferior
          izquierda de la página, pequeño y translúcido para que no compita
          con la invitación; pointer-events-none para no bloquear nada. */}
      <div
        aria-label="Creado por Invita Oriente — Creaciones digitales, cumpleaños y eventos"
        className="pointer-events-none fixed bottom-2 left-3 z-30 flex items-center gap-2 opacity-60"
      >
        <span className="font-serif2 text-[11px] italic tracking-wide text-[#6e3b47]">
          creado por:
        </span>
        <Image
          src="/img/logo-invitaoriente.png"
          alt=""
          aria-hidden
          width={993}
          height={312}
          unoptimized
          className="h-6 w-auto sm:h-7"
        />
      </div>

    </main>
  );
}
