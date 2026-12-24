import { useCallback, useEffect, useState } from "react";
import {
  Plus,
  Search,
  Pencil,
  Trash2,
  ChevronLeft,
  ChevronRight,
  AlertCircle,
} from "lucide-react";
import api from "../services/api";
import Modal from "../components/Modal";

const LEAD_STATUSES = [
  "New",
  "Contacted",
  "Interested",
  "Not Interested",
  "Qualified",
  "Follow-up Required",
];

const STATUS_COLORS = {
  New: "bg-sky-50 text-sky-700 border-sky-200",
  Contacted: "bg-amber-50 text-amber-700 border-amber-200",
  Interested: "bg-emerald-50 text-emerald-700 border-emerald-200",
  "Not Interested": "bg-slate-100 text-slate-600 border-slate-200",
  Qualified: "bg-indigo-50 text-indigo-700 border-indigo-200",
  "Follow-up Required": "bg-rose-50 text-rose-700 border-rose-200",
};

const emptyForm = {
  full_name: "",
  business_name: "",
  phone: "",
  email: "",
  location: "",
  business_category: "",
  lead_source: "",
  status: "New",
  notes: "",
};

export default function LeadsPage() {
  const [leads, setLeads] = useState([]);
  const [pagination, setPagination] = useState({ page: 1, pages: 1, total: 0 });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const [filters, setFilters] = useState({
    search: "",
    status: "",
    location: "",
    business_category: "",
    sort_by: "created_at",
    sort_dir: "desc",
    page: 1,
  });

  const [selectedIds, setSelectedIds] = useState([]);
  const [bulkStatus, setBulkStatus] = useState("Qualified");
  const [detailLead, setDetailLead] = useState(null);

  const [modalOpen, setModalOpen] = useState(false);
  const [editingId, setEditingId] = useState(null);
  const [form, setForm] = useState(emptyForm);
  const [saving, setSaving] = useState(false);

  const fetchLeads = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const params = {
        page: filters.page,
        per_page: 10,
        sort_by: filters.sort_by,
        sort_dir: filters.sort_dir,
      };
      if (filters.search) params.search = filters.search;
      if (filters.status) params.status = filters.status;
      if (filters.location) params.location = filters.location;
      if (filters.business_category) {
        params.business_category = filters.business_category;
      }
      const res = await api.get("/leads", { params });
      setLeads(res.data.leads || []);
      setSelectedIds([]);
      setPagination(res.data.pagination || { page: 1, pages: 1, total: 0 });
    } catch (err) {
      setError(err.response?.data?.error || "Failed to load leads.");
    } finally {
      setLoading(false);
    }
  }, [filters]);

  useEffect(() => {
    fetchLeads();
  }, [fetchLeads]);

  const openCreate = () => {
    setEditingId(null);
    setForm(emptyForm);
    setModalOpen(true);
  };

  const openEdit = (lead) => {
    setEditingId(lead.id);
    setForm({
      full_name: lead.full_name || "",
      business_name: lead.business_name || "",
      phone: lead.phone || "",
      email: lead.email || "",
      location: lead.location || "",
      business_category: lead.business_category || "",
      lead_source: lead.lead_source || "",
      status: lead.status || "New",
      notes: lead.notes || "",
    });
    setModalOpen(true);
  };

  const handleSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    setError("");
    try {
      if (editingId) {
        await api.put(`/leads/${editingId}`, form);
        setNotice("Lead updated successfully.");
      } else {
        await api.post("/leads", form);
        setNotice("Lead created successfully.");
      }
      setModalOpen(false);
      fetchLeads();
    } catch (err) {
      setError(err.response?.data?.error || "Could not save lead.");
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (id, name) => {
    if (!window.confirm(`Delete lead "${name}"?`)) return;
    try {
      await api.delete(`/leads/${id}`);
      setNotice("Lead deleted.");
      fetchLeads();
    } catch (err) {
      setError(err.response?.data?.error || "Could not delete lead.");
    }
  };

  const updateFilter = (key) => (e) =>
    setFilters((prev) => ({ ...prev, [key]: e.target.value, page: 1 }));

  const toggleSelect = (id) => {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id]
    );
  };

  const toggleSelectAll = () => {
    if (selectedIds.length === leads.length) {
      setSelectedIds([]);
    } else {
      setSelectedIds(leads.map((l) => l.id));
    }
  };

  const handleBulkStatus = async () => {
    if (!selectedIds.length) return;
    setError("");
    try {
      const res = await api.patch("/leads/bulk-status", {
        lead_ids: selectedIds,
        status: bulkStatus,
      });
      setNotice(res.data.message);
      fetchLeads();
    } catch (err) {
      setError(err.response?.data?.error || "Bulk update failed.");
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-slate-900">Lead Management</h2>
          <p className="text-sm text-slate-600">
            Track, filter, and manage potential customers ({pagination.total} total).
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={async () => {
              const res = await api.get("/leads/export", { responseType: "blob" });
              const url = URL.createObjectURL(res.data);
              const a = document.createElement("a");
              a.href = url;
              a.download = "voicereach_leads.csv";
              a.click();
              URL.revokeObjectURL(url);
            }}
            className="rounded-lg border px-3.5 py-2.5 text-sm font-medium cursor-pointer"
            style={{ borderColor: "var(--border-subtle)", backgroundColor: "var(--bg-surface)" }}
          >
            Export CSV
          </button>
          <label
            className="rounded-lg border px-3.5 py-2.5 text-sm font-medium cursor-pointer"
            style={{ borderColor: "var(--border-subtle)", backgroundColor: "var(--bg-surface)" }}
          >
            Import CSV
            <input
              type="file"
              accept=".csv"
              className="hidden"
              onChange={async (e) => {
                const file = e.target.files?.[0];
                if (!file) return;
                const fd = new FormData();
                fd.append("file", file);
                try {
                  const res = await api.post("/leads/import", fd, {
                    headers: { "Content-Type": "multipart/form-data" },
                  });
                  setNotice(res.data.message);
                  fetchLeads();
                } catch (err) {
                  setError(err.response?.data?.error || "CSV import failed.");
                } finally {
                  e.target.value = "";
                }
              }}
            />
          </label>
          <button
            onClick={openCreate}
            className="inline-flex items-center gap-2 rounded-lg px-4 py-2.5 text-sm font-semibold text-white cursor-pointer"
            style={{ backgroundColor: "var(--btn-primary)" }}
          >
            <Plus className="h-4 w-4" />
            Add Lead
          </button>
        </div>
      </div>

      {notice && (
        <div className="rounded-lg border border-emerald-200 bg-emerald-50 px-4 py-2.5 text-sm text-emerald-700">
          {notice}
        </div>
      )}
      {error && (
        <div className="flex items-center gap-2 rounded-lg border border-rose-200 bg-rose-50 px-4 py-2.5 text-sm text-rose-700">
          <AlertCircle className="h-4 w-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Search, Filters & Sort */}
      <div className="grid grid-cols-1 gap-3 rounded-xl border border-slate-200 bg-white p-4 sm:grid-cols-5">
        <div className="relative">
          <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
          <input
            type="text"
            placeholder="Search name, email, phone..."
            value={filters.search}
            onChange={updateFilter("search")}
            className="w-full rounded-lg border border-slate-300 pl-9 pr-3 py-2 text-sm focus:border-indigo-500 focus:outline-none"
          />
        </div>
        <select
          value={filters.status}
          onChange={updateFilter("status")}
          className="rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none"
        >
          <option value="">All Statuses</option>
          {LEAD_STATUSES.map((s) => (
            <option key={s} value={s}>
              {s}
            </option>
          ))}
        </select>
        <input
          type="text"
          placeholder="Filter by location"
          value={filters.location}
          onChange={updateFilter("location")}
          className="rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none"
        />
        <input
          type="text"
          placeholder="Filter by category"
          value={filters.business_category}
          onChange={updateFilter("business_category")}
          className="rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none"
        />
        <select
          value={`${filters.sort_by}:${filters.sort_dir}`}
          onChange={(e) => {
            const [sort_by, sort_dir] = e.target.value.split(":");
            setFilters((p) => ({ ...p, sort_by, sort_dir, page: 1 }));
          }}
          className="rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none"
        >
          <option value="created_at:desc">Newest first</option>
          <option value="created_at:asc">Oldest first</option>
          <option value="full_name:asc">Name (A–Z)</option>
          <option value="status:asc">Status (A–Z)</option>
        </select>
      </div>

      {/* Bulk Action Bar */}
      {selectedIds.length > 0 && (
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm">
          <span className="font-medium">
            {selectedIds.length} lead(s) selected
          </span>
          <div className="flex items-center gap-2">
            <select
              value={bulkStatus}
              onChange={(e) => setBulkStatus(e.target.value)}
              className="rounded-lg border border-slate-300 px-3 py-1.5 text-sm"
            >
              {LEAD_STATUSES.map((s) => (
                <option key={s} value={s}>
                  {s}
                </option>
              ))}
            </select>
            <button
              type="button"
              onClick={handleBulkStatus}
              className="rounded-lg px-3.5 py-1.5 text-xs font-semibold text-white cursor-pointer"
              style={{ backgroundColor: "var(--btn-primary)" }}
            >
              Apply Status
            </button>
          </div>
        </div>
      )}

      {/* Table */}
      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 text-xs font-semibold uppercase text-slate-500 border-b border-slate-200">
              <tr>
                <th className="w-10 px-4 py-3">
                  <input
                    type="checkbox"
                    checked={leads.length > 0 && selectedIds.length === leads.length}
                    onChange={toggleSelectAll}
                    aria-label="Select all leads"
                  />
                </th>
                <th className="px-4 py-3">Lead / Business</th>
                <th className="px-4 py-3">Contact</th>
                <th className="px-4 py-3">Location & Category</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {loading ? (
                <tr>
                  <td colSpan={6} className="px-4 py-8 text-center text-slate-500">
                    Loading leads...
                  </td>
                </tr>
              ) : leads.length === 0 ? (
                <tr>
                  <td colSpan={6} className="px-4 py-8 text-center text-slate-500">
                    No leads found. Click &ldquo;Add Lead&rdquo; to create your first lead.
                  </td>
                </tr>
              ) : (
                leads.map((lead) => (
                  <tr key={lead.id} className="hover:bg-slate-50">
                    <td className="px-4 py-3">
                      <input
                        type="checkbox"
                        checked={selectedIds.includes(lead.id)}
                        onChange={() => toggleSelect(lead.id)}
                        aria-label={`Select ${lead.full_name}`}
                      />
                    </td>
                    <td
                      className="px-4 py-3 cursor-pointer"
                      onClick={() => setDetailLead(lead)}
                    >
                      <p className="font-semibold text-slate-900 hover:underline">
                        {lead.full_name}
                      </p>
                      <p className="text-xs text-slate-500">
                        {lead.business_name || "—"}
                      </p>
                    </td>
                    <td className="px-4 py-3 text-slate-600">
                      <p>{lead.phone || "—"}</p>
                      <p className="text-xs text-slate-500">{lead.email || "—"}</p>
                    </td>
                    <td className="px-4 py-3 text-slate-600">
                      <p>{lead.location || "—"}</p>
                      <p className="text-xs text-slate-500">
                        {lead.business_category || "—"}
                      </p>
                    </td>
                    <td className="px-4 py-3">
                      <span
                        className={`inline-flex rounded-full border px-2.5 py-0.5 text-xs font-medium ${
                          STATUS_COLORS[lead.status] || STATUS_COLORS.New
                        }`}
                      >
                        {lead.status}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-right">
                      <div className="inline-flex items-center gap-1">
                        <button
                          onClick={() => openEdit(lead)}
                          className="rounded-lg p-1.5 text-slate-500 hover:bg-slate-100 hover:text-indigo-600 cursor-pointer"
                          title="Edit"
                        >
                          <Pencil className="h-4 w-4" />
                        </button>
                        <button
                          onClick={() => handleDelete(lead.id, lead.full_name)}
                          className="rounded-lg p-1.5 text-slate-500 hover:bg-rose-50 hover:text-rose-600 cursor-pointer"
                          title="Delete"
                        >
                          <Trash2 className="h-4 w-4" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>

        {/* Pagination */}
        {pagination.pages > 1 && (
          <div className="flex items-center justify-between border-t border-slate-200 px-4 py-3 text-sm text-slate-600">
            <span>
              Page {pagination.page} of {pagination.pages}
            </span>
            <div className="flex items-center gap-2">
              <button
                disabled={!pagination.has_prev}
                onClick={() =>
                  setFilters((p) => ({ ...p, page: Math.max(1, p.page - 1) }))
                }
                className="inline-flex items-center gap-1 rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-medium disabled:opacity-40 cursor-pointer"
              >
                <ChevronLeft className="h-4 w-4" /> Prev
              </button>
              <button
                disabled={!pagination.has_next}
                onClick={() => setFilters((p) => ({ ...p, page: p.page + 1 }))}
                className="inline-flex items-center gap-1 rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-medium disabled:opacity-40 cursor-pointer"
              >
                Next <ChevronRight className="h-4 w-4" />
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Add/Edit Modal */}
      {modalOpen && (
        <Modal
          title={editingId ? "Edit Lead" : "Add New Lead"}
          onClose={() => setModalOpen(false)}
        >
          <form onSubmit={handleSave} className="space-y-3">
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">
                  Full Name *
                </label>
                <input
                  required
                  value={form.full_name}
                  onChange={(e) => setForm({ ...form, full_name: e.target.value })}
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">
                  Business Name
                </label>
                <input
                  value={form.business_name}
                  onChange={(e) =>
                    setForm({ ...form, business_name: e.target.value })
                  }
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">
                  Phone
                </label>
                <input
                  value={form.phone}
                  onChange={(e) => setForm({ ...form, phone: e.target.value })}
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">
                  Email
                </label>
                <input
                  type="email"
                  value={form.email}
                  onChange={(e) => setForm({ ...form, email: e.target.value })}
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">
                  Location
                </label>
                <input
                  value={form.location}
                  onChange={(e) => setForm({ ...form, location: e.target.value })}
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">
                  Business Category
                </label>
                <input
                  value={form.business_category}
                  onChange={(e) =>
                    setForm({ ...form, business_category: e.target.value })
                  }
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">
                  Lead Source
                </label>
                <input
                  value={form.lead_source}
                  onChange={(e) =>
                    setForm({ ...form, lead_source: e.target.value })
                  }
                  placeholder="Website, Referral, Cold Outreach..."
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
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
                  {LEAD_STATUSES.map((s) => (
                    <option key={s} value={s}>
                      {s}
                    </option>
                  ))}
                </select>
              </div>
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
                className="rounded-lg border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50 cursor-pointer"
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={saving}
                className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-60 cursor-pointer"
              >
                {saving ? "Saving..." : editingId ? "Update Lead" : "Create Lead"}
              </button>
            </div>
          </form>
        </Modal>
      )}

      {/* Lead Details Side Panel */}
      {detailLead && (
        <div className="fixed inset-0 z-40 flex justify-end bg-black/30">
          <div
            className="w-full max-w-md h-full overflow-y-auto border-l p-6 shadow-xl space-y-4"
            style={{
              backgroundColor: "var(--bg-surface)",
              borderColor: "var(--border-subtle)",
            }}
          >
            <div className="flex items-start justify-between">
              <div>
                <h3 className="text-lg font-bold">{detailLead.full_name}</h3>
                <p className="text-sm" style={{ color: "var(--text-secondary)" }}>
                  {detailLead.business_name || "No business name"}
                </p>
              </div>
              <button
                type="button"
                onClick={() => setDetailLead(null)}
                className="rounded-lg border px-2.5 py-1 text-xs font-medium cursor-pointer"
                style={{ borderColor: "var(--border-subtle)" }}
              >
                Close
              </button>
            </div>
            <dl className="space-y-2 text-sm">
              <div><dt className="font-medium">Status</dt><dd>{detailLead.status}</dd></div>
              <div><dt className="font-medium">Phone</dt><dd>{detailLead.phone || "—"}</dd></div>
              <div><dt className="font-medium">Email</dt><dd>{detailLead.email || "—"}</dd></div>
              <div><dt className="font-medium">Location</dt><dd>{detailLead.location || "—"}</dd></div>
              <div><dt className="font-medium">Category</dt><dd>{detailLead.business_category || "—"}</dd></div>
              <div><dt className="font-medium">Source</dt><dd>{detailLead.lead_source || "—"}</dd></div>
              <div><dt className="font-medium">Notes</dt><dd>{detailLead.notes || "—"}</dd></div>
              <div><dt className="font-medium">Created</dt><dd>{detailLead.created_at ? new Date(detailLead.created_at).toLocaleString() : "—"}</dd></div>
            </dl>
          </div>
        </div>
      )}
    </div>
  );
}
