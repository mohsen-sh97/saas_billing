import { cookies } from "next/headers";
import { NextResponse } from "next/server";

export async function POST(req) {
  const base = process.env.DJANGO_API_BASE_URL;
  if (!base) return NextResponse.json({ error: "Missing DJANGO_API_BASE_URL" }, { status: 500 });

  // `cookies()` is async in route handlers — await it before accessing `.get`
  const access = (await cookies()).get("access")?.value;
  if (!access) return NextResponse.json({ error: "Not authenticated" }, { status: 401 });

  const body = await req.json();

  const res = await fetch(`${base}/api/billing/change-plan/`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${access}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify(body),
  });

  const data = await res.json().catch(() => ({}));
  return NextResponse.json(data, { status: res.status });
}
