import { NextResponse } from "next/server";

export function middleware(req) {
  const access = req.cookies.get("access")?.value;

  if (req.nextUrl.pathname.startsWith("/premium") && !access) {
    const url = req.nextUrl.clone();
    url.pathname = "/login";
    url.searchParams.set("next", "/premium");
    return NextResponse.redirect(url);
  }

  return NextResponse.next();
}

export const config = { matcher: ["/premium/:path*"] };
