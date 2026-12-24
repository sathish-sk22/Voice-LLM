import { useCallback, useEffect, useState } from "react";
import { Plus, CheckCircle2, Trash2, CalendarClock } from "lucide-react";
import api from "../services/api";
import Modal from "../components/Modal";

export default function FollowupsPage() {
  const [followups, setFollowups] = useState([]);
  const [leads, setLeads] = useState([]);
  const [statusFilter, setStatusFilter] = useState("Pending");
  const [modalOpen, setModalOpen] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const [form, setForm] = useState({
    lead_id: "",
    followup_date: "",
    notes: "",
  });

  const fetchData = useCallback(async () => {
    try {
      const params = {};
      if (statusFilter) params.status = statusFilter;
      const [fRes, lRes] = await Promise.all([
        api.get("/followups", { params }),
        api.get("/leads", { params: { per_page: 100 } }),
      ]);
      setFollowups(fRes.data.followups || []);
      setLeads(lRes.data.leads || []);
    } catch (err) {
      setError(err.response?.data?.error || "Failed to load follow-ups.");
    }
  }, [statusFilter]);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  const handleCreate = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await api.post("/followups", {
        lead_id: Number(form.lead_id),
        followup_date: new Date(form.followup_date).toISOString(),
        notes: form.notes,
      });
      setNotice("Follow-up scheduled.");
      setModalOpen(false);
      setForm({ lead_id: "", followup_date: "", notes: "" });
      fetchData();
    } catch (err) {
      setError(err.response?.data?.error || "Failed to schedule follow-up.");
    }
  };

  const markStatus = async (id, status) => {
    try {
      await api.put(`/followups/${id}`, { status });
      setNotice(`Follow-up marked as ${status}.`);
      fetchData();
    } catch (err) {
      setError(err.response?.data?.error || "Failed to update follow-up.");
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm("Delete this follow-up?")) return;
    try {
      await api.delete(`/followups/${id}`);
      setNotice("Follow-up deleted.");
      fetchData();
    } catch (err) {
      setError(err.response?.data?.error || "Delete failed.");
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-slate-900">Follow-ups</h2>
          <p className="text-sm text-slate-600">
            Manage upcoming and completed customer follow-up tasks.
          </p>
        </div>
        <button
          onClick={() => setModalOpen(true)}
          className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700 cursor-pointer"
        >
          <Plus className="h-4 w-4" /> Schedule Follow-up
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

      <div className="flex gap-2">
        {["Pending", "Completed", "Cancelled", ""].map((st) => (
          <button
            key={st || "all"}
            onClick={() => setStatusFilter(st)}
            className={`rounded-lg px-3.5 py-1.5 text-sm font-medium border cursor-pointer ${
              statusFilter === st
                ? "bg-indigo-600 text-white border-indigo-600"
                : "bg-white text-slate-600 border-slate-200 hover:bg-slate-50"
            }`}
          >
            {st || "All"}
          </button>
        ))}
      </div>

      <div className="space-y-3">
        {followups.length === 0 ? (
          <div className="rounded-xl border border-dashed border-slate-300 bg-white p-8 text-center text-sm text-slate-500">
            No follow-ups in this view.
          </div>
        ) : (
          followups.map((f) => (
            <div
              key={f.id}
              className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-slate-200 bg-white p-4 shadow-sm"
            >
              <div className="flex items-start gap-3">
                <CalendarClock className="h-5 w-5 text-indigo-600 mt-0.5" />
                <div>
                  <p className="font-semibold text-slate-900">
                    {f.lead_name || `Lead #${f.lead_id}`}
                    {f.lead_phone ? ` • ${f.lead_phone}` : ""}
                  </p>
                  <p className="text-xs text-slate-500">
                    Due: {new Date(f.followup_date).toLocaleString()} • Status:{" "}
                    <span className="font-medium text-slate-700">{f.status}</span>
                  </p>
                  {f.notes && (
                    <p className="mt-1 text-sm text-slate-600">{f.notes}</p>
                  )}
                </div>
              </div>

              <div className="flex items-center gap-2">
                {f.status !== "Completed" && (
                  <button
                    onClick={() => markStatus(f.id, "Completed")}
                    className="inline-flex items-center gap-1 rounded-lg bg-emerald-50 px-3 py-1.5 text-xs font-semibold text-emerald-700 hover:bg-emerald-100 cursor-pointer"
                  >
                    <CheckCircle2 className="h-4 w-4" /> Mark Completed
                  </button>
                )}
                <button
                  onClick={() => handleDelete(f.id)}
                  className="rounded-lg p-1.5 text-slate-500 hover:bg-rose-50 hover:text-rose-600 cursor-pointer"
                  title="Delete"
                >
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            </div>
          ))
        )}
      </div>

      {modalOpen && (
        <Modal title="Schedule Follow-up" onClose={() => setModalOpen(false)}>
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
                Follow-up Date & Time *
              </label>
              <input
                type="datetime-local"
                required
                value={form.followup_date}
                onChange={(e) =>
                  setForm({ ...form, followup_date: e.target.value })
                }
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">
                Notes
              </label>
              <textarea
                rows={3}
                value={form.notes}
                onChange={(e) => setForm({ ...form, notes: e.target.value })}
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
                Schedule
              </button>
            </div>
          </form>
        </Modal>
      )}
    </div>
  );
}
