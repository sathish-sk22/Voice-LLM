import { useEffect, useState } from "react";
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

export default function AnalyticsPage() {
  const [leadStats, setLeadStats] = useState(null);
  const [campaignStats, setCampaignStats] = useState(null);
  const [interactionStats, setInteractionStats] = useState(null);
  const [followupStats, setFollowupStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.get("/analytics/leads"),
      api.get("/analytics/campaigns"),
      api.get("/analytics/interactions"),
      api.get("/analytics/followups"),
    ])
      .then(([l, c, i, f]) => {
        setLeadStats(l.data);
        setCampaignStats(c.data);
        setInteractionStats(i.data);
        setFollowupStats(f.data);
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return <p className="text-sm" style={{ color: "var(--text-secondary)" }}>Loading analytics...</p>;
  }

  const industryData = leadStats?.by_industry || [];
  const interactionData = Object.entries(interactionStats?.by_type || {}).map(([type, count]) => ({
    type,
    count,
  }));

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold">Analytics &amp; Reporting</h2>
        <p className="text-sm" style={{ color: "var(--text-secondary)" }}>
          Database-backed insights across leads, campaigns, interactions, and follow-ups.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {[
          ["Total Leads", leadStats?.total_leads ?? 0],
          ["Qualified Leads", leadStats?.qualified_leads ?? 0],
          ["Total Interactions", interactionStats?.total_interactions ?? 0],
          ["Follow-up Completion", `${followupStats?.completion_rate ?? 0}%`],
        ].map(([label, val]) => (
          <div
            key={label}
            className="rounded-xl border p-5"
            style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}
          >
            <p className="text-xs font-medium" style={{ color: "var(--text-secondary)" }}>{label}</p>
            <p className="mt-1 text-2xl font-bold">{val}</p>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div
          className="rounded-xl border p-6 space-y-4"
          style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}
        >
          <h3 className="text-base font-semibold">Leads by Industry</h3>
          {industryData.length === 0 ? (
            <p className="text-sm" style={{ color: "var(--text-secondary)" }}>No industry data yet.</p>
          ) : (
            <div className="h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={industryData}>
                  <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
                  <XAxis dataKey="industry" tick={{ fontSize: 11 }} />
                  <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="count" fill="var(--btn-primary)" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>

        <div
          className="rounded-xl border p-6 space-y-4"
          style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}
        >
          <h3 className="text-base font-semibold">Interactions by Type</h3>
          {interactionData.length === 0 ? (
            <p className="text-sm" style={{ color: "var(--text-secondary)" }}>No interactions recorded yet.</p>
          ) : (
            <div className="h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={interactionData}>
                  <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
                  <XAxis dataKey="type" tick={{ fontSize: 11 }} />
                  <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="count" fill="var(--btn-secondary)" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>
      </div>

      <div
        className="rounded-xl border p-6 space-y-3"
        style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}
      >
        <h3 className="text-base font-semibold">Campaign Summary ({campaignStats?.total_campaigns ?? 0})</h3>
        {(campaignStats?.campaigns || []).length === 0 ? (
          <p className="text-sm" style={{ color: "var(--text-secondary)" }}>No campaigns yet.</p>
        ) : (
          <div className="divide-y" style={{ borderColor: "var(--border-subtle)" }}>
            {campaignStats.campaigns.map((c) => (
              <div key={c.id} className="py-2.5 flex items-center justify-between text-sm">
                <span className="font-medium">{c.name}</span>
                <span style={{ color: "var(--text-secondary)" }}>
                  {c.status} · {c.lead_count} lead(s)
                </span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
