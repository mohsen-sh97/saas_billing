import { NextResponse } from "next/server";

export async function POST(req) {
  const base = process.env.DJANGO_API_BASE_URL;
  if (!base) return NextResponse.json({ error: "Missing DJANGO_API_BASE_URL" }, { status: 500 });

  const { username, password } = await req.json();

  const res = await fetch(`${base}/api/auth/token/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });

  const data = await res.json().catch(() => ({}));

  if (!res.ok) {
    return NextResponse.json({ error: data?.detail || "Invalid credentials" }, { status: 401 });
  }

  const response = NextResponse.json({ ok: true });

  response.cookies.set("access", data.access, {
    httpOnly: true,
    secure: process.env.NODE_ENV === "production",
    sameSite: "lax",
    path: "/",
  });
  response.cookies.set("refresh", data.refresh, {
    httpOnly: true,
    secure: process.env.NODE_ENV === "production",
    sameSite: "lax",
    path: "/",
  });

  return response;
}
