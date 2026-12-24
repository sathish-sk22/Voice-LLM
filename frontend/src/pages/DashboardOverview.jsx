import { useEffect, useState } from "react";
import {
  Users,
  Megaphone,
  TrendingUp,
  CalendarClock,
  Activity,
} from "lucide-react";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from "recharts";
import api from "../services/api";

export default function DashboardOverview() {
  const [overview, setOverview] = useState(null);
  const [leadStats, setLeadStats] = useState(null);
  const [campaignStats, setCampaignStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([
      api.get("/dashboard/overview"),
      api.get("/dashboard/lead-statistics"),
      api.get("/dashboard/campaign-statistics"),
    ])
      .then(([ov, ls, cs]) => {
        setOverview(ov.data);
        setLeadStats(ls.data);
        setCampaignStats(cs.data);
      })
      .catch((err) =>
        setError(err.response?.data?.error || "Failed to load dashboard data.")
      )
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <p className="text-sm" style={{ color: "var(--text-secondary)" }}>
        Loading dashboard metrics...
      </p>
    );
  }

  if (error) {
    return (
      <div className="rounded-lg border border-rose-300 bg-rose-50 px-4 py-3 text-sm text-rose-800">
        {error}
      </div>
    );
  }

  const kpis = overview?.kpis || {};
  const cards = [
    { label: "Total Leads", value: kpis.total_leads ?? 0, icon: Users },
    { label: "Total Campaigns", value: kpis.total_campaigns ?? 0, icon: Megaphone },
    { label: "Interested Leads", value: kpis.interested_leads ?? 0, icon: TrendingUp },
    { label: "Pending Follow-ups", value: kpis.pending_followups ?? 0, icon: CalendarClock },
  ];

  const statusChartData = Object.entries(leadStats?.status_breakdown || {}).map(
    ([status, count]) => ({ status, count })
  );
  const campaignChartData = (campaignStats?.campaigns || []).map((c) => ({
    name: c.name,
    leads: c.lead_count,
  }));

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold">Dashboard</h2>
        <p className="text-sm" style={{ color: "var(--text-secondary)" }}>
          Real-time overview of leads, campaigns, follow-ups, and sales activity.
        </p>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {cards.map(({ label, value, icon: Icon }) => (
          <div
            key={label}
            className="rounded-xl border p-5 shadow-sm flex items-center justify-between"
            style={{
              backgroundColor: "var(--bg-surface)",
              borderColor: "var(--border-subtle)",
            }}
          >
            <div>
              <p className="text-xs font-medium" style={{ color: "var(--text-secondary)" }}>
                {label}
              </p>
              <p className="mt-1 text-2xl font-bold">{value}</p>
            </div>
            <div
              className="rounded-lg p-2.5 text-white"
              style={{ backgroundColor: "var(--btn-primary)" }}
            >
              <Icon className="h-5 w-5" />
            </div>
          </div>
        ))}
      </div>

      {/* Recharts Analytics */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div
          className="rounded-xl border p-6 shadow-sm space-y-4"
          style={{
            backgroundColor: "var(--bg-surface)",
            borderColor: "var(--border-subtle)",
          }}
        >
          <div className="flex items-center justify-between">
            <h3 className="text-base font-semibold">Lead Conversion Breakdown</h3>
            <span
              className="rounded-full px-3 py-1 text-xs font-semibold text-white"
              style={{ backgroundColor: "var(--btn-secondary)" }}
            >
              {leadStats?.conversion_rate ?? 0}% Conversion
            </span>
          </div>
          {statusChartData.length === 0 ? (
            <p className="text-sm" style={{ color: "var(--text-secondary)" }}>
              No lead data yet.
            </p>
          ) : (
            <div className="h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={statusChartData}>
                  <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
                  <XAxis dataKey="status" tick={{ fontSize: 11 }} />
                  <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="count" fill="var(--btn-primary)" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>

        <div
          className="rounded-xl border p-6 shadow-sm space-y-4"
          style={{
            backgroundColor: "var(--bg-surface)",
            borderColor: "var(--border-subtle)",
          }}
        >
          <h3 className="text-base font-semibold">Campaign Performance</h3>
          {campaignChartData.length === 0 ? (
            <p className="text-sm" style={{ color: "var(--text-secondary)" }}>
              No campaigns created yet.
            </p>
          ) : (
            <div className="h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={campaignChartData}>
                  <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
                  <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                  <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="leads" fill="var(--btn-secondary)" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>
      </div>

      {/* Recent Activity */}
      <div
        className="rounded-xl border p-6 shadow-sm space-y-3"
        style={{
          backgroundColor: "var(--bg-surface)",
          borderColor: "var(--border-subtle)",
        }}
      >
        <div className="flex items-center gap-2">
          <Activity className="h-4 w-4" style={{ color: "var(--accent)" }} />
          <h3 className="text-base font-semibold">Recent Activity</h3>
        </div>
        {(overview?.recent_activities || []).length === 0 ? (
          <p className="text-sm" style={{ color: "var(--text-secondary)" }}>
            No recent activity recorded yet.
          </p>
        ) : (
          <ul className="divide-y" style={{ borderColor: "var(--border-subtle)" }}>
            {overview.recent_activities.map((item) => (
              <li key={item.id} className="py-2.5 flex items-center justify-between text-sm">
                <span>{item.details || item.action}</span>
                <span className="text-xs" style={{ color: "var(--text-secondary)" }}>
                  {item.created_at ? new Date(item.created_at).toLocaleString() : ""}
                </span>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
