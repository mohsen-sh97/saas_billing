import "./globals.css";
import Link from "next/link";
import LogoutButton from "../../components/LogoutButton";

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body style={{ fontFamily: "system-ui, Arial", margin: 0 }}>
        <header
          style={{
            padding: 16,
            borderBottom: "1px solid #eee",
            display: "flex",
            gap: 12,
            alignItems: "center",
          }}
        >
          <Link href="/">Home</Link>
          <Link href="/dashboard">Dashboard</Link>
          <Link href="/premium">Premium</Link>

          <div style={{ marginLeft: "auto" }}>
            <LogoutButton />
          </div>
        </header>

        <main style={{ padding: 16 }}>{children}</main>
      </body>
    </html>
  );
}
