import { cookies } from "next/headers";
import { redirect } from "next/navigation";

async function getStatusServer() {
  const cookieStore = await cookies();
  const access = cookieStore.get("access")?.value;
  if (!access) return null;

  const base = process.env.DJANGO_API_BASE_URL;
  const res = await fetch(`${base}/api/billing/status/`, {
    headers: { Authorization: `Bearer ${access}` },
    cache: "no-store",
  });

  if (!res.ok) return null;
  return await res.json();
}

export default async function PremiumPage() {
  const status = await getStatusServer();
  if (!status) redirect("/login?next=/premium");
  if (status.subscription_status !== "active") redirect("/dashboard");

  return (
    <div style={{ maxWidth: 720 }}>
      <h2>Premium Area</h2>
      <p>You have an active subscription ✅</p>

      <div style={{ padding: 12, border: "1px solid #eee", borderRadius: 10 }}>
        <div>
          <b>Plan:</b> {status.current_plan}
        </div>
        <div>
          <b>Status:</b> {status.subscription_status}
        </div>
      </div>
    </div>
  );
}
