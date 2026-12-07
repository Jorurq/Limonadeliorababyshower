"use client";

import { useSyncExternalStore, useState } from "react";
import Image from "next/image";
import { AnimatePresence, motion } from "framer-motion";
import { WAVY_OUTER, WAVY_INNER } from "@/components/card-frame";

/* ============================================================
   Idea #1 — El sobre sobre el mantel
   Sobre cerrado (mostaza) -> clic -> sobre abierto (forro de limones)
   Limón girando detrás del sobre, asomando la mitad superior.
   Idea #2 — La carta debajo del sobre, oculta hasta abrirlo.
   Caja de limones bajo la carta: abre la lista de regalos (enlace externo Listful).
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

/* Cuenta regresiva hasta el día del baby shower (27 dic 2026, hora local).
   Cada número va sobre el marco de limones (disco blanco con anillo azul). */
const TARGET_DATE = new Date(2026, 11, 27, 0, 0, 0);

function useNow() {
  const seconds = useSyncExternalStore(
    (cb) => {
      const id = setInterval(cb, 1000);
      return () => clearInterval(id);
    },
    () => Math.floor(Date.now() / 1000),
    () => 0,
  );
  return seconds === 0 ? null : seconds * 1000;
}

/* Un grupo de la cuenta: marco de limones con el número centrado en el
   disco blanco interior (centro del anillo azul detectado al procesar la
   imagen: 52.8% / 51.6%) y la etiqueta debajo. El tamaño de la cifra se
   escala con el ancho del marco (unidades cqw). */
function CountdownBadge({
  value,
  label,
  sm = false,
}: {
  value: string;
  label: string;
  sm?: boolean;
}) {
  return (
    <div className="flex w-[23.5%] flex-col items-center">
      <div className="[container-type:inline-size] relative w-full scale-[1.02]">
        <Image
          src="/img/marco-cuenta.png"
          alt=""
          aria-hidden
          width={300}
          height={300}
          unoptimized
          className="h-auto w-full drop-shadow-[0_6px_12px_rgba(122,77,11,0.22)]"
        />
        <span
          className="absolute -translate-x-1/2 -translate-y-1/2 font-caligrafia leading-none text-[#32326A]"
          style={{ left: "52.8%", top: "51.6%", fontSize: "34cqw" }}
        >
          {value}
        </span>
      </div>
      <span
        className={`font-caligrafia mt-1 text-[#a97891] ${
          sm ? "lg:text-[11px] xl:text-[12px]" : "text-[12px]"
        }`}
      >
        {label}
      </span>
    </div>
  );
}

/* Puesto de limonada acuarela: la cuenta regresiva va sobre el toldo
   (techo, y ≈ 0–23% del dibujo) y la caja de limones en la base es un
   enlace al documento de información. */
/* variant "md": bloque grande bajo el sobre en móvil (w ≈ 330px).
   variant "sm": al lado de la carta en escritorio (w 240–300px). */
function StandInfo({
  className = "",
  variant = "md",
}: {
  className?: string;
  variant?: "md" | "sm";
}) {
  const sm = variant === "sm";
  const now = useNow();
  let days = "--";
  let hours = "--";
  let minutes = "--";
  let seconds = "--";
  if (now !== null) {
    const total = Math.max(0, Math.floor((TARGET_DATE.getTime() - now) / 1000));
    days = String(Math.floor(total / 86400));
    hours = String(Math.floor((total % 86400) / 3600)).padStart(2, "0");
    minutes = String(Math.floor((total % 3600) / 60)).padStart(2, "0");
    seconds = String(total % 60).padStart(2, "0");
  }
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
        {/* Caja de limones en la base del puesto: enlace al documento */}
        <a
          href="https://docs.google.com/document/d/1-7MruaHzqhIPiipFAtWkbQgzRhYrmNnzC5CVvovA_SU/edit?tab=t.0"
          target="_blank"
          rel="noopener noreferrer"
          aria-label="Abrir el documento del baby shower de Liora (enlace externo)"
          className="pointer-events-auto group absolute bottom-[-2%] left-[64%] w-[40%] -translate-x-1/2 focus-visible:outline-none"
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
        </a>
        {/* Letrero "Abonos": señala la caja del documento y salta para llamar la atención */}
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
        {/* Cuenta regresiva sobre el toldo (techo) del puesto */}
        <div
          aria-hidden
          className="absolute left-1/2 top-[11.5%] flex w-[66%] -translate-x-1/2 -translate-y-1/2 items-start justify-between"
        >
          <CountdownBadge value={days} label="Días" sm={sm} />
          <CountdownBadge value={hours} label="Horas" sm={sm} />
          <CountdownBadge value={minutes} label="Min" sm={sm} />
          <CountdownBadge value={seconds} label="Seg" sm={sm} />
        </div>
        {/* Cuadro con ubicación y hora: imagen con el texto ya integrado
            (cuadro-ubicacion.png, limones + flor azahar a la izquierda).
            Ampliado (35% -> 44%) y subido (top 40% -> 36%) para que el
            texto se lea mejor, sin cubrir el toldo ni los vasos del puesto.
            Además es un BOTÓN: abre Google Maps, la misma dirección que el
            pin de ubicación de la carta. */}
        <a
          href="https://maps.app.goo.gl/Nb9ZfN7Y5V13pWHWA?g_st=ic"
          target="_blank"
          rel="noopener noreferrer"
          aria-label="Ver la ubicación del baby shower en Google Maps (enlace externo)"
          className="pointer-events-auto absolute left-[47%] top-[36%] z-20 w-[44%] -translate-x-1/2 -translate-y-1/2 focus-visible:outline-none"
        >
          <motion.span
            className="block"
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.94 }}
            transition={{ type: "spring", stiffness: 320, damping: 16 }}
          >
            <Image
              src="/img/cuadro-ubicacion.png"
              alt="Ubicación: Escanilla 1035, salón Gourmet torre B. Hora: 17:00"
              width={900}
              height={535}
              className="h-auto w-full drop-shadow-[0_10px_16px_rgba(122,77,11,0.22)]"
            />
          </motion.span>
        </a>
        {/* Pin de ubicación + palabra: botón que abre Google Maps (misma
            dirección que llevaba el pin de la carta). La palabra va justo
            DEBAJO del cuadro de texto y ENCIMA del pin; el pin queda entre
            las jarras y el mostrador, un poco más arriba del mostrador.
            Palabra y pin saltan juntos (por eso la palabra vive dentro del
            span animado) y el salto es de 5px para no rozar el cuadro
            (el marco sólido del cuadro termina antes: su borde inferior
            tiene sombra suave integrada). */}
        <a
          href="https://maps.app.goo.gl/Nb9ZfN7Y5V13pWHWA?g_st=ic"
          target="_blank"
          rel="noopener noreferrer"
          aria-label="Ver la ubicación del baby shower en Google Maps (enlace externo)"
          className="pointer-events-auto absolute left-[47%] top-[55.5%] z-20 w-[13%] -translate-x-1/2 -translate-y-1/2 focus-visible:outline-none"
        >
          <motion.span
            className="relative block"
            animate={{ y: [0, -5, 0] }}
            transition={{ duration: 1.4, repeat: Infinity, ease: "easeInOut" }}
            whileHover={{ scale: 1.08, rotate: -2 }}
            whileTap={{ scale: 0.92, rotate: 1 }}
          >
            <span
              className={`font-caligrafia absolute bottom-full left-1/2 mb-1 -translate-x-1/2 whitespace-nowrap leading-tight text-[#6e3b47] ${
                sm ? "text-[13px] xl:text-[15px]" : "text-[17px]"
              }`}
            >
              Ubicación
            </span>
            <Image
              src="/img/ubicacion.png"
              alt=""
              aria-hidden
              width={748}
              height={911}
              className="w-full drop-shadow-[0_10px_18px_rgba(122,77,11,0.28)]"
            />
          </motion.span>
        </a>
      </div>
    </div>
  );
}

export default function Home() {
  const [open, setOpen] = useState(false);

  return (
    <main className="plaid-bg relative min-h-dvh overflow-x-hidden">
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
            El mt-12 deja aire para la etiqueta "Ubicación" que cuelga del botón. */}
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
            variant="sm"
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

          {/* Botón de la lista de regalos. El pin de "Ubicación" se movió
              al centro del puesto de limonada (justo debajo del cuadro con
              el salón y la hora). */}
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
