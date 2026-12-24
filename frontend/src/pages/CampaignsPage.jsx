import { useCallback, useEffect, useState } from "react";
import { Plus, Play, Pause, Pencil, Trash2, Users, BarChart3 } from "lucide-react";
import api from "../services/api";
import Modal from "../components/Modal";

const CAMPAIGN_STATUSES = ["Draft", "Active", "Paused", "Completed"];

const emptyForm = {
  name: "",
  description: "",
  target_location: "",
  target_business_category: "",
  status: "Draft",
  start_date: "",
  end_date: "",
};

export default function CampaignsPage() {
  const [campaigns, setCampaigns] = useState([]);
  const [leads, setLeads] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const [modalOpen, setModalOpen] = useState(false);
  const [editingId, setEditingId] = useState(null);
  const [form, setForm] = useState(emptyForm);

  const [assignModal, setAssignModal] = useState(null); // campaign object
  const [selectedLeadIds, setSelectedLeadIds] = useState([]);
  const [statsModal, setStatsModal] = useState(null);

  const fetchData = useCallback(async () => {
    setLoading(true);
    try {
      const [cRes, lRes] = await Promise.all([
        api.get("/campaigns"),
        api.get("/leads", { params: { per_page: 100 } }),
      ]);
      setCampaigns(cRes.data.campaigns || []);
      setLeads(lRes.data.leads || []);
    } catch (err) {
      setError(err.response?.data?.error || "Failed to load campaigns.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  const openCreate = () => {
    setEditingId(null);
    setForm(emptyForm);
    setModalOpen(true);
  };

  const openEdit = (c) => {
    setEditingId(c.id);
    setForm({
      name: c.name || "",
      description: c.description || "",
      target_location: c.target_location || "",
      target_business_category: c.target_business_category || "",
      status: c.status || "Draft",
      start_date: c.start_date || "",
      end_date: c.end_date || "",
    });
    setModalOpen(true);
  };

  const handleSave = async (e) => {
    e.preventDefault();
    setError("");
    try {
      if (editingId) {
        await api.put(`/campaigns/${editingId}`, form);
        setNotice("Campaign updated.");
      } else {
        await api.post("/campaigns", form);
        setNotice("Campaign created.");
      }
      setModalOpen(false);
      fetchData();
    } catch (err) {
      setError(err.response?.data?.error || "Could not save campaign.");
    }
  };

  const toggleStatus = async (c) => {
    const next = c.status === "Active" ? "Paused" : "Active";
    try {
      await api.patch(`/campaigns/${c.id}/status`, { status: next });
      setNotice(`Campaign "${c.name}" is now ${next}.`);
      fetchData();
    } catch (err) {
      setError(err.response?.data?.error || "Status update failed.");
    }
  };

  const handleDelete = async (id, name) => {
    if (!window.confirm(`Delete campaign "${name}"?`)) return;
    try {
      await api.delete(`/campaigns/${id}`);
      setNotice("Campaign deleted.");
      fetchData();
    } catch (err) {
      setError(err.response?.data?.error || "Delete failed.");
    }
  };

  const handleAssignLeads = async (e) => {
    e.preventDefault();
    if (!assignModal || selectedLeadIds.length === 0) return;
    try {
      const res = await api.post(`/campaigns/${assignModal.id}/leads`, {
        lead_ids: selectedLeadIds,
      });
      setNotice(res.data.message);
      setAssignModal(null);
      setSelectedLeadIds([]);
      fetchData();
    } catch (err) {
      setError(err.response?.data?.error || "Failed to assign leads.");
    }
  };

  const openStats = async (id) => {
    try {
      const res = await api.get(`/campaigns/${id}`);
      setStatsModal(res.data);
    } catch (err) {
      setError(err.response?.data?.error || "Failed to load statistics.");
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-slate-900">Campaign Management</h2>
          <p className="text-sm text-slate-600">
            Organize outreach campaigns and associate target leads.
          </p>
        </div>
        <button
          onClick={openCreate}
          className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700 cursor-pointer"
        >
          <Plus className="h-4 w-4" /> New Campaign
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

      {loading ? (
        <p className="text-sm text-slate-500">Loading campaigns...</p>
      ) : campaigns.length === 0 ? (
        <div className="rounded-xl border border-dashed border-slate-300 bg-white p-8 text-center text-sm text-slate-500">
          No campaigns yet. Click &ldquo;New Campaign&rdquo; to get started.
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          {campaigns.map((c) => (
            <div
              key={c.id}
              className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm flex flex-col justify-between gap-4"
            >
              <div>
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <h3 className="text-base font-semibold text-slate-900">
                      {c.name}
                    </h3>
                    <p className="text-xs text-slate-500 mt-0.5">
                      {c.target_location || "Any location"} •{" "}
                      {c.target_business_category || "Any category"}
                    </p>
                  </div>
                  <span
                    className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${
                      c.status === "Active"
                        ? "bg-emerald-50 text-emerald-700"
                        : c.status === "Paused"
                        ? "bg-amber-50 text-amber-700"
                        : "bg-slate-100 text-slate-700"
                    }`}
                  >
                    {c.status}
                  </span>
                </div>
                {c.description && (
                  <p className="mt-2 text-sm text-slate-600 line-clamp-2">
                    {c.description}
                  </p>
                )}
              </div>

              <div className="flex flex-wrap items-center justify-between gap-2 border-t border-slate-100 pt-3">
                <span className="text-xs font-medium text-slate-600">
                  {c.lead_count} associated lead(s)
                </span>
                <div className="flex items-center gap-1">
                  <button
                    onClick={() => toggleStatus(c)}
                    className="rounded-lg p-1.5 text-slate-600 hover:bg-slate-100 cursor-pointer"
                    title={c.status === "Active" ? "Pause" : "Activate"}
                  >
                    {c.status === "Active" ? (
                      <Pause className="h-4 w-4 text-amber-600" />
                    ) : (
                      <Play className="h-4 w-4 text-emerald-600" />
                    )}
                  </button>
                  <button
                    onClick={() => {
                      setAssignModal(c);
                      setSelectedLeadIds([]);
                    }}
                    className="rounded-lg p-1.5 text-slate-600 hover:bg-slate-100 cursor-pointer"
                    title="Associate Leads"
                  >
                    <Users className="h-4 w-4" />
                  </button>
                  <button
                    onClick={() => openStats(c.id)}
                    className="rounded-lg p-1.5 text-slate-600 hover:bg-slate-100 cursor-pointer"
                    title="Campaign Statistics"
                  >
                    <BarChart3 className="h-4 w-4" />
                  </button>
                  <button
                    onClick={() => openEdit(c)}
                    className="rounded-lg p-1.5 text-slate-600 hover:bg-slate-100 cursor-pointer"
                    title="Edit"
                  >
                    <Pencil className="h-4 w-4" />
                  </button>
                  <button
                    onClick={() => handleDelete(c.id, c.name)}
                    className="rounded-lg p-1.5 text-slate-600 hover:bg-rose-50 hover:text-rose-600 cursor-pointer"
                    title="Delete"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {modalOpen && (
        <Modal
          title={editingId ? "Edit Campaign" : "Create Campaign"}
          onClose={() => setModalOpen(false)}
        >
          <form onSubmit={handleSave} className="space-y-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">
                Campaign Name *
              </label>
              <input
                required
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">
                  Target Location
                </label>
                <input
                  value={form.target_location}
                  onChange={(e) =>
                    setForm({ ...form, target_location: e.target.value })
                  }
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">
                  Target Category
                </label>
                <input
                  value={form.target_business_category}
                  onChange={(e) =>
                    setForm({ ...form, target_business_category: e.target.value })
                  }
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">
                  Start Date
                </label>
                <input
                  type="date"
                  value={form.start_date}
                  onChange={(e) =>
                    setForm({ ...form, start_date: e.target.value })
                  }
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">
                  End Date
                </label>
                <input
                  type="date"
                  value={form.end_date}
                  onChange={(e) => setForm({ ...form, end_date: e.target.value })}
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </div>
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">
                Status
              </label>
              <select
                value={form.status}
                onChange={(e) => setForm({ ...form, status: e.target.value })}
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
              >
                {CAMPAIGN_STATUSES.map((s) => (
                  <option key={s} value={s}>
                    {s}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">
                Description
              </label>
              <textarea
                rows={3}
                value={form.description}
                onChange={(e) =>
                  setForm({ ...form, description: e.target.value })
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
                {editingId ? "Update" : "Create"}
              </button>
            </div>
          </form>
        </Modal>
      )}

      {assignModal && (
        <Modal
          title={`Associate Leads with "${assignModal.name}"`}
          onClose={() => setAssignModal(null)}
        >
          <form onSubmit={handleAssignLeads} className="space-y-4">
            {leads.length === 0 ? (
              <p className="text-sm text-slate-500">
                No leads available yet. Create leads first.
              </p>
            ) : (
              <div className="max-h-60 overflow-y-auto space-y-2 border border-slate-200 rounded-lg p-3">
                {leads.map((l) => (
                  <label
                    key={l.id}
                    className="flex items-center gap-2.5 text-sm text-slate-700 cursor-pointer"
                  >
                    <input
                      type="checkbox"
                      checked={selectedLeadIds.includes(l.id)}
                      onChange={(e) => {
                        setSelectedLeadIds((prev) =>
                          e.target.checked
                            ? [...prev, l.id]
                            : prev.filter((id) => id !== l.id)
                        );
                      }}
                    />
                    <span>
                      {l.full_name}{" "}
                      <span className="text-xs text-slate-400">
                        ({l.status})
                      </span>
                    </span>
                  </label>
                ))}
              </div>
            )}
            <div className="flex justify-end gap-2">
              <button
                type="button"
                onClick={() => setAssignModal(null)}
                className="rounded-lg border border-slate-300 px-4 py-2 text-sm"
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={selectedLeadIds.length === 0}
                className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white disabled:opacity-50 cursor-pointer"
              >
                Add Selected Leads
              </button>
            </div>
          </form>
        </Modal>
      )}

      {statsModal && (
        <Modal
          title={`Statistics: ${statsModal.campaign.name}`}
          onClose={() => setStatsModal(null)}
        >
          <div className="space-y-4 text-sm">
            <p className="font-medium text-slate-800">
              Total Associated Leads: {statsModal.statistics.total_leads}
            </p>
            <div className="space-y-1.5">
              <p className="text-xs font-semibold uppercase text-slate-500">
                Lead Status Breakdown
              </p>
              {Object.entries(statsModal.statistics.status_breakdown || {})
                .length === 0 ? (
                <p className="text-slate-500">No leads associated yet.</p>
              ) : (
                Object.entries(statsModal.statistics.status_breakdown).map(
                  ([st, cnt]) => (
                    <div
                      key={st}
                      className="flex justify-between rounded-lg bg-slate-50 px-3 py-2"
                    >
                      <span>{st}</span>
                      <span className="font-semibold">{cnt}</span>
                    </div>
                  )
                )
              )}
            </div>
          </div>
        </Modal>
      )}
    </div>
  );
}
