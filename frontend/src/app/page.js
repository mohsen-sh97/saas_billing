import Link from "next/link";

export default function HomePage() {
  return (
    <div style={{ maxWidth: 720 }}>
      <h1>SaaS Billing Portal</h1>
      <p>
        Go to <Link href="/login">Login</Link> then <Link href="/dashboard">Dashboard</Link>.
      </p>
    </div>
  );
}
