import { useCallback, useEffect, useState } from "react";
import { Plus, PhoneCall } from "lucide-react";
import api from "../services/api";
import Modal from "../components/Modal";

const CALL_STATUSES = ["Completed", "Missed", "No Answer", "Voicemail", "Busy"];
const INTEREST_LEVELS = ["High", "Medium", "Low", "None"];

export default function CallsPage() {
  const [calls, setCalls] = useState([]);
  const [leads, setLeads] = useState([]);
  const [campaigns, setCampaigns] = useState([]);
  const [statusFilter, setStatusFilter] = useState("");
  const [modalOpen, setModalOpen] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const [form, setForm] = useState({
    lead_id: "",
    campaign_id: "",
    call_status: "Completed",
    call_duration: 60,
    customer_interest_level: "Medium",
    followup_required: false,
    conversation_summary: "",
  });

  const fetchData = useCallback(async () => {
    try {
      const params = {};
      if (statusFilter) params.call_status = statusFilter;
      const [callsRes, leadsRes, campsRes] = await Promise.all([
        api.get("/calls", { params }),
        api.get("/leads", { params: { per_page: 100 } }),
        api.get("/campaigns"),
      ]);
      setCalls(callsRes.data.calls || []);
      setLeads(leadsRes.data.leads || []);
      setCampaigns(campsRes.data.campaigns || []);
    } catch (err) {
      setError(err.response?.data?.error || "Failed to load call records.");
    }
  }, [statusFilter]);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  const handleCreate = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await api.post("/calls", {
        ...form,
        lead_id: Number(form.lead_id),
        campaign_id: form.campaign_id ? Number(form.campaign_id) : null,
        call_duration: Number(form.call_duration),
      });
      setNotice("Call record logged.");
      setModalOpen(false);
      fetchData();
    } catch (err) {
      setError(err.response?.data?.error || "Failed to record call.");
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-slate-900">Call History</h2>
          <p className="text-sm text-slate-600">
            Log and review manual/simulated customer call interactions.
          </p>
        </div>
        <button
          onClick={() => setModalOpen(true)}
          className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700 cursor-pointer"
        >
          <Plus className="h-4 w-4" /> Log Call Record
        </button>
      </div>

      {notice && (
        <div className="rounded-lg border border-emerald-200 bg-emerald-50 px-4 py-2.5 text-sm text-emerald-700">
          {notice}
        </div>
      )}
      {error && (
        <div className="rounded-lg border border-rose-200 bg-rose-50 px-4 py-2.5 text-sm text-rose-700">
          {error}
        </div>
      )}

      <div className="flex items-center gap-3">
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
        >
          <option value="">All Call Statuses</option>
          {CALL_STATUSES.map((s) => (
            <option key={s} value={s}>
              {s}
            </option>
          ))}
        </select>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white shadow-sm overflow-hidden">
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-50 text-xs font-semibold uppercase text-slate-500 border-b border-slate-200">
            <tr>
              <th className="px-4 py-3">Lead / Campaign</th>
              <th className="px-4 py-3">Status & Duration</th>
              <th className="px-4 py-3">Interest</th>
              <th className="px-4 py-3">Summary</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {calls.length === 0 ? (
              <tr>
                <td colSpan={4} className="px-4 py-8 text-center text-slate-500">
                  No call records logged yet.
                </td>
              </tr>
            ) : (
              calls.map((c) => (
                <tr key={c.id} className="hover:bg-slate-50">
                  <td className="px-4 py-3">
                    <p className="font-semibold text-slate-900 flex items-center gap-1.5">
                      <PhoneCall className="h-3.5 w-3.5 text-indigo-600" />
                      {c.lead_name || `Lead #${c.lead_id}`}
                    </p>
                    <p className="text-xs text-slate-500">
                      {c.campaign_name || "No campaign"}
                    </p>
                  </td>
                  <td className="px-4 py-3">
                    <span className="font-medium text-slate-800">
                      {c.call_status}
                    </span>
                    <p className="text-xs text-slate-500">
                      {c.call_duration}s •{" "}
                      {c.followup_required ? "Follow-up needed" : "No follow-up"}
                    </p>
                  </td>
                  <td className="px-4 py-3 text-slate-700">
                    {c.customer_interest_level || "—"}
                  </td>
                  <td className="px-4 py-3 text-slate-600 max-w-xs truncate">
                    {c.conversation_summary || "—"}
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {modalOpen && (
        <Modal title="Log Call Record" onClose={() => setModalOpen(false)}>
          <form onSubmit={handleCreate} className="space-y-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">
                Lead *
              </label>
              <select
                required
                value={form.lead_id}
                onChange={(e) => setForm({ ...form, lead_id: e.target.value })}
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
              >
                <option value="">Select a lead...</option>
                {leads.map((l) => (
                  <option key={l.id} value={l.id}>
                    {l.full_name}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">
                Campaign (optional)
              </label>
              <select
                value={form.campaign_id}
                onChange={(e) =>
                  setForm({ ...form, campaign_id: e.target.value })
                }
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
              >
                <option value="">None</option>
                {campaigns.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name}
                  </option>
                ))}
              </select>
            </div>
            <div className="grid grid-cols-3 gap-3">
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">
                  Status
                </label>
                <select
                  value={form.call_status}
                  onChange={(e) =>
                    setForm({ ...form, call_status: e.target.value })
                  }
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                >
                  {CALL_STATUSES.map((s) => (
                    <option key={s} value={s}>
                      {s}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">
                  Duration (sec)
                </label>
                <input
                  type="number"
                  min={0}
                  value={form.call_duration}
                  onChange={(e) =>
                    setForm({ ...form, call_duration: e.target.value })
                  }
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">
                  Interest
                </label>
                <select
                  value={form.customer_interest_level}
                  onChange={(e) =>
                    setForm({ ...form, customer_interest_level: e.target.value })
                  }
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                >
                  {INTEREST_LEVELS.map((lv) => (
                    <option key={lv} value={lv}>
                      {lv}
                    </option>
                  ))}
                </select>
              </div>
            </div>
            <label className="flex items-center gap-2 text-sm text-slate-700">
              <input
                type="checkbox"
                checked={form.followup_required}
                onChange={(e) =>
                  setForm({ ...form, followup_required: e.target.checked })
                }
              />
              Follow-up required
            </label>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">
                Conversation Summary
              </label>
              <textarea
                rows={3}
                value={form.conversation_summary}
                onChange={(e) =>
                  setForm({ ...form, conversation_summary: e.target.value })
                }
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <div className="flex justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={() => setModalOpen(false)}
                className="rounded-lg border border-slate-300 px-4 py-2 text-sm"
              >
                Cancel
              </button>
              <button
                type="submit"
                className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white cursor-pointer"
              >
                Save Call
              </button>
            </div>
          </form>
        </Modal>
      )}
    </div>
  );
}
