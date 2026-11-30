import { NextRequest, NextResponse } from "next/server";
import { db } from "@/lib/db";
import { z } from "zod";

const rsvpSchema = z.object({
  name: z.string().trim().min(2, "Escribe tu nombre").max(80),
  guests: z.number().int().min(0).max(10),
  attends: z.boolean(),
  message: z.string().trim().max(300).optional().nullable(),
});

// POST /api/rsvp — guardar una confirmación de asistencia
export async function POST(req: NextRequest) {
  try {
    const body = await req.json();
    const parsed = rsvpSchema.safeParse(body);
    if (!parsed.success) {
      const firstError = parsed.error.issues[0]?.message ?? "Datos inválidos";
      return NextResponse.json({ ok: false, error: firstError }, { status: 400 });
    }
    const { name, guests, attends, message } = parsed.data;
    const rsvp = await db.rsvp.create({
      data: {
        name,
        guests,
        attends,
        message: message && message.length > 0 ? message : null,
      },
    });
    return NextResponse.json({ ok: true, rsvp }, { status: 201 });
  } catch (err) {
    console.error("POST /api/rsvp error:", err);
    return NextResponse.json(
      { ok: false, error: "No pudimos guardar tu confirmación. Intenta de nuevo." },
      { status: 500 }
    );
  }
}

// GET /api/rsvp — listar confirmaciones (las más recientes primero)
export async function GET() {
  try {
    const [rsvps, totalYes, guestsSum] = await Promise.all([
      db.rsvp.findMany({
        orderBy: { createdAt: "desc" },
        take: 50,
      }),
      db.rsvp.count({ where: { attends: true } }),
      db.rsvp.aggregate({ where: { attends: true }, _sum: { guests: true } }),
    ]);
    return NextResponse.json({
      ok: true,
      rsvps,
      attendingCount: totalYes,
      totalGuests: (guestsSum._sum.guests ?? 0) + totalYes,
    });
  } catch (err) {
    console.error("GET /api/rsvp error:", err);
    return NextResponse.json({ ok: false, error: "Error al leer confirmaciones" }, { status: 500 });
  }
}
