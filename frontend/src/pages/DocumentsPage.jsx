import { useCallback, useEffect, useState } from "react";
import { Upload, Download, Trash2, FileText } from "lucide-react";
import api from "../services/api";

export default function DocumentsPage() {
  const [docs, setDocs] = useState([]);
  const [campaigns, setCampaigns] = useState([]);
  const [file, setFile] = useState(null);
  const [campaignId, setCampaignId] = useState("");
  const [description, setDescription] = useState("");
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const fetchData = useCallback(async () => {
    try {
      const [dRes, cRes] = await Promise.all([
        api.get("/documents"),
        api.get("/campaigns"),
      ]);
      setDocs(dRes.data.documents || []);
      setCampaigns(cRes.data.campaigns || []);
    } catch (err) {
      setError(err.response?.data?.error || "Failed to load documents.");
    }
  }, []);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!file) return;
    setUploading(true);
    setError("");
    setNotice("");
    try {
      const formData = new FormData();
      formData.append("file", file);
      if (campaignId) formData.append("campaign_id", campaignId);
      if (description) formData.append("description", description);

      await api.post("/documents", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setNotice("PDF uploaded successfully.");
      setFile(null);
      setDescription("");
      setCampaignId("");
      fetchData();
    } catch (err) {
      setError(err.response?.data?.error || "Upload failed.");
    } finally {
      setUploading(false);
    }
  };

  const handleDownload = async (doc) => {
    try {
      const res = await api.get(`/documents/${doc.id}/download`, {
        responseType: "blob",
      });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", doc.original_filename);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
    } catch {
      setError("Failed to download document.");
    }
  };

  const handleDelete = async (id, name) => {
    if (!window.confirm(`Delete "${name}"?`)) return;
    try {
      await api.delete(`/documents/${id}`);
      setNotice("Document deleted.");
      fetchData();
    } catch (err) {
      setError(err.response?.data?.error || "Delete failed.");
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-slate-900">Document Management</h2>
        <p className="text-sm text-slate-600">
          Upload and manage PDF brochures, scripts, and sales materials (max 10 MB).
        </p>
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

      <form
        onSubmit={handleUpload}
        className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm grid grid-cols-1 gap-4 sm:grid-cols-4 items-end"
      >
        <div>
          <label className="block text-xs font-medium text-slate-700 mb-1">
            PDF File *
          </label>
          <input
            type="file"
            accept=".pdf,application/pdf"
            required
            onChange={(e) => setFile(e.target.files?.[0] || null)}
            className="w-full text-sm text-slate-600"
          />
        </div>
        <div>
          <label className="block text-xs font-medium text-slate-700 mb-1">
            Campaign (optional)
          </label>
          <select
            value={campaignId}
            onChange={(e) => setCampaignId(e.target.value)}
            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
          >
            <option value="">General Business Document</option>
            {campaigns.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name}
              </option>
            ))}
          </select>
        </div>
        <div>
          <label className="block text-xs font-medium text-slate-700 mb-1">
            Description
          </label>
          <input
            type="text"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="e.g. Pricing sheet"
            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
          />
        </div>
        <button
          type="submit"
          disabled={uploading || !file}
          className="inline-flex items-center justify-center gap-2 rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-60 cursor-pointer"
        >
          <Upload className="h-4 w-4" />
          {uploading ? "Uploading..." : "Upload PDF"}
        </button>
      </form>

      <div className="rounded-xl border border-slate-200 bg-white shadow-sm overflow-hidden">
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-50 text-xs font-semibold uppercase text-slate-500 border-b border-slate-200">
            <tr>
              <th className="px-4 py-3">File Name</th>
              <th className="px-4 py-3">Description</th>
              <th className="px-4 py-3">Size</th>
              <th className="px-4 py-3 text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {docs.length === 0 ? (
              <tr>
                <td colSpan={4} className="px-4 py-8 text-center text-slate-500">
                  No documents uploaded yet.
                </td>
              </tr>
            ) : (
              docs.map((doc) => (
                <tr key={doc.id} className="hover:bg-slate-50">
                  <td className="px-4 py-3 font-medium text-slate-900 flex items-center gap-2">
                    <FileText className="h-4 w-4 text-indigo-600 shrink-0" />
                    {doc.original_filename}
                  </td>
                  <td className="px-4 py-3 text-slate-600">
                    {doc.description || "—"}
                  </td>
                  <td className="px-4 py-3 text-slate-500">
                    {(doc.file_size / 1024).toFixed(1)} KB
                  </td>
                  <td className="px-4 py-3 text-right">
                    <div className="inline-flex items-center gap-1">
                      <button
                        onClick={() => handleDownload(doc)}
                        className="rounded-lg p-1.5 text-slate-600 hover:bg-slate-100 hover:text-indigo-600 cursor-pointer"
                        title="Download"
                      >
                        <Download className="h-4 w-4" />
                      </button>
                      <button
                        onClick={() => handleDelete(doc.id, doc.original_filename)}
                        className="rounded-lg p-1.5 text-slate-600 hover:bg-rose-50 hover:text-rose-600 cursor-pointer"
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
    </div>
  );
}
