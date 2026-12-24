import { useCallback, useEffect, useState } from "react";
import { Plus, Search, AlertCircle } from "lucide-react";
import api from "../services/api";
import Modal from "../components/Modal";

const TYPES = ["Phone", "Email", "Meeting", "WhatsApp", "Other"];

export default function InteractionsPage() {
  const [items, setItems] = useState([]);
  const [leads, setLeads] = useState([]);
  const [search, setSearch] = useState("");
  const [typeFilter, setTypeFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [modalOpen, setModalOpen] = useState(false);
  const [form, setForm] = useState({
    lead_id: "",
    interaction_type: "Phone",
    outcome: "",
    next_action: "",
    notes: "",
  });

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const [intRes, leadRes] = await Promise.all([
        api.get("/interactions", {
          params: {
            ...(search && { search }),
            ...(typeFilter && { interaction_type: typeFilter }),
          },
        }),
        api.get("/leads", { params: { per_page: 50 } }),
      ]);
      setItems(intRes.data.interactions || []);
      setLeads(leadRes.data.leads || []);
    } catch (err) {
      setError(err.response?.data?.error || "Failed to load interactions.");
    } finally {
      setLoading(false);
    }
  }, [search, typeFilter]);

  useEffect(() => {
    load();
  }, [load]);

  const handleCreate = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await api.post("/interactions", form);
      setModalOpen(false);
      setForm({ lead_id: "", interaction_type: "Phone", outcome: "", next_action: "", notes: "" });
      load();
    } catch (err) {
      setError(err.response?.data?.error || "Could not save interaction.");
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold">Customer Interactions</h2>
          <p className="text-sm" style={{ color: "var(--text-secondary)" }}>
            Manually recorded phone, email, meeting, and WhatsApp touchpoints.
          </p>
        </div>
        <button
          onClick={() => setModalOpen(true)}
          className="inline-flex items-center gap-2 rounded-xl px-4 py-2.5 text-sm font-semibold text-white cursor-pointer"
          style={{ backgroundColor: "var(--btn-primary)" }}
        >
          <Plus className="h-4 w-4" /> Record Interaction
        </button>
      </div>

      {error && (
        <div className="flex items-center gap-2 rounded-lg border border-rose-300 bg-rose-50 px-4 py-2.5 text-sm text-rose-800">
          <AlertCircle className="h-4 w-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      <div
        className="grid grid-cols-1 gap-3 rounded-xl border p-4 sm:grid-cols-2"
        style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}
      >
        <div className="relative">
          <Search className="absolute left-3 top-2.5 h-4 w-4 opacity-50" />
          <input
            type="text"
            placeholder="Search notes, outcome, next action..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full rounded-lg border pl-9 pr-3 py-2 text-sm"
            style={{ borderColor: "var(--border-subtle)" }}
          />
        </div>
        <select
          value={typeFilter}
          onChange={(e) => setTypeFilter(e.target.value)}
          className="rounded-lg border px-3 py-2 text-sm"
          style={{ borderColor: "var(--border-subtle)" }}
        >
          <option value="">All Interaction Types</option>
          {TYPES.map((t) => (
            <option key={t} value={t}>{t}</option>
          ))}
        </select>
      </div>

      <div
        className="rounded-xl border divide-y"
        style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}
      >
        {loading ? (
          <p className="p-6 text-sm" style={{ color: "var(--text-secondary)" }}>Loading interactions...</p>
        ) : items.length === 0 ? (
          <p className="p-6 text-sm" style={{ color: "var(--text-secondary)" }}>No interactions recorded yet.</p>
        ) : (
          items.map((item) => (
            <div key={item.id} className="p-4 flex flex-wrap items-start justify-between gap-4">
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <span className="font-semibold text-sm">{item.lead_name || `Lead #${item.lead_id}`}</span>
                  <span
                    className="rounded-full px-2.5 py-0.5 text-xs font-medium text-white"
                    style={{ backgroundColor: "var(--btn-secondary)" }}
                  >
                    {item.interaction_type}
                  </span>
                </div>
                <p className="text-sm" style={{ color: "var(--text-secondary)" }}>{item.notes || "No notes"}</p>
                {item.next_action && (
                  <p className="text-xs font-medium">Next: {item.next_action}</p>
                )}
              </div>
              <div className="text-right text-xs" style={{ color: "var(--text-secondary)" }}>
                <p>{item.outcome || "—"}</p>
                <p>{item.interaction_date ? new Date(item.interaction_date).toLocaleString() : ""}</p>
              </div>
            </div>
          ))
        )}
      </div>

      {modalOpen && (
        <Modal title="Record Interaction" onClose={() => setModalOpen(false)}>
          <form onSubmit={handleCreate} className="space-y-4">
            <div>
              <label className="block text-xs font-medium mb-1">Lead</label>
              <select
                required
                value={form.lead_id}
                onChange={(e) => setForm({ ...form, lead_id: e.target.value })}
                className="w-full rounded-lg border px-3 py-2 text-sm"
              >
                <option value="">Select a lead...</option>
                {leads.map((l) => (
                  <option key={l.id} value={l.id}>{l.full_name}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Interaction Type</label>
              <select
                value={form.interaction_type}
                onChange={(e) => setForm({ ...form, interaction_type: e.target.value })}
                className="w-full rounded-lg border px-3 py-2 text-sm"
              >
                {TYPES.map((t) => (
                  <option key={t} value={t}>{t}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Outcome</label>
              <input
                value={form.outcome}
                onChange={(e) => setForm({ ...form, outcome: e.target.value })}
                placeholder="e.g. Requested proposal"
                className="w-full rounded-lg border px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Next Action</label>
              <input
                value={form.next_action}
                onChange={(e) => setForm({ ...form, next_action: e.target.value })}
                placeholder="e.g. Send pricing PDF"
                className="w-full rounded-lg border px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Notes</label>
              <textarea
                rows={3}
                value={form.notes}
                onChange={(e) => setForm({ ...form, notes: e.target.value })}
                className="w-full rounded-lg border px-3 py-2 text-sm"
              />
            </div>
            <div className="flex justify-end gap-2">
              <button type="button" onClick={() => setModalOpen(false)} className="rounded-lg border px-4 py-2 text-sm">
                Cancel
              </button>
              <button
                type="submit"
                className="rounded-lg px-4 py-2 text-sm font-semibold text-white cursor-pointer"
                style={{ backgroundColor: "var(--btn-primary)" }}
              >
                Save
              </button>
            </div>
          </form>
        </Modal>
      )}
    </div>
  );
}
