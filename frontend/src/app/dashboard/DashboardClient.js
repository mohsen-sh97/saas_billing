"use client";

import useSWR from "swr";
import { useMemo, useState } from "react";
import { useSearchParams } from "next/navigation";

const fetcher = async (url) => {
  const res = await fetch(url, { method: "GET" });
  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    throw new Error(data?.error || `Request failed: ${res.status}`);
  }
  return await res.json();
};

function planLabel(plan) {
  if (plan === "basic") return "Basic";
  if (plan === "pro") return "Pro";
  return "None";
}

export default function DashboardPage() {
  const search = useSearchParams();
  const success = search.get("success") === "1";

  // Faster revalidate after checkout success
  const refreshInterval = success ? 3000 : 8000;

  const { data, error, isLoading, mutate } = useSWR("/api/billing/status", fetcher, {
    refreshInterval,
    revalidateOnFocus: true,
  });

  const [actionLoading, setActionLoading] = useState(null);
  const [msg, setMsg] = useState(success ? "Payment completed. Syncing status..." : null);

  const lifetimeSpend = useMemo(() => {
    const cents = data?.total_amount_paid_cents ?? 0;
    return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(cents / 100);
  }, [data?.total_amount_paid_cents]);

  async function changePlan(plan) {
    setMsg(null);
    setActionLoading(plan);

    try {
      const res = await fetch("/api/billing/change-plan", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ plan }),
      });

      const payload = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(payload?.error || "Plan change failed");

      if (payload?.checkout_url) {
        window.location.href = payload.checkout_url;
        return;
      }

      setMsg(`Plan updated to "${plan}". Syncing...`);
      await mutate();
    } catch (e) {
      setMsg(e.message || "Error");
    } finally {
      setActionLoading(null);
    }
  }

  return (
    <div style={{ maxWidth: 720 }}>
      <h2>Dashboard</h2>

      {error && (
        <div style={{ padding: 12, border: "1px solid #f3c", background: "#fff5ff", marginBottom: 12 }}>
          <div style={{ fontWeight: 700 }}>Not logged in (or token expired)</div>
          <div style={{ color: "#666" }}>
            Go to <a href="/login">/login</a>
          </div>
          <div style={{ color: "crimson", marginTop: 8 }}>{error.message}</div>
        </div>
      )}

      {msg && <div style={{ marginBottom: 12 }}>{msg}</div>}

      <div style={{ display: "grid", gap: 10, padding: 12, border: "1px solid #eee", borderRadius: 10 }}>
        <div>
          <b>Current Plan:</b> {isLoading ? "Loading..." : data ? planLabel(data.current_plan) : "-"}
        </div>
        <div>
          <b>Subscription Status:</b> {isLoading ? "Loading..." : data ? data.subscription_status : "-"}
        </div>
        <div>
          <b>Lifetime Spend:</b> {isLoading ? "Loading..." : lifetimeSpend}
        </div>
      </div>

      <h3 style={{ marginTop: 18 }}>Change Plan</h3>
      <div style={{ display: "flex", gap: 10, flexWrap: "wrap" }}>
        <button onClick={() => changePlan("basic")} disabled={!!actionLoading} style={{ padding: "10px 12px", cursor: "pointer" }}>
          {actionLoading === "basic" ? "Working..." : "Switch to Basic ($10)"}
        </button>

        <button onClick={() => changePlan("pro")} disabled={!!actionLoading} style={{ padding: "10px 12px", cursor: "pointer" }}>
          {actionLoading === "pro" ? "Working..." : "Switch to Pro ($20)"}
        </button>

        <button onClick={() => changePlan("none")} disabled={!!actionLoading} style={{ padding: "10px 12px", cursor: "pointer" }}>
          {actionLoading === "none" ? "Working..." : "Cancel Subscription"}
        </button>
      </div>

      <div style={{ marginTop: 18, color: "#666" }}>
        <p>
          <b>Real-time-ish:</b> auto refresh every {refreshInterval / 1000}s (faster after Checkout success).
        </p>
      </div>
    </div>
  );
}
