import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Sparkles, CheckCircle2, AlertCircle } from "lucide-react";
import api from "../services/api";

export default function OnboardingPage() {
  const navigate = useNavigate();
  const [step, setStep] = useState(1);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [form, setForm] = useState({
    name: "",
    industry: "",
    description: "",
    website: "",
    email: "",
    phone: "",
    address: "",
    city: "",
    state: "",
    country: "",
    products_services: "",
    target_industries: "",
    target_customer_types: "",
    target_locations: "",
    preferred_languages: "",
    primary_contact: "",
    sales_contact: "",
    support_contact: "",
  });

  useEffect(() => {
    api
      .get("/business/onboarding")
      .then((res) => {
        const b = res.data.business || {};
        const p = res.data.profile || {};
        setStep(res.data.onboarding_step || 1);
        setForm({
          name: b.name || "",
          industry: p.industry || b.category || "",
          description: b.description || "",
          website: b.website || "",
          email: b.email || "",
          phone: b.phone || "",
          address: p.address || "",
          city: p.city || "",
          state: p.state || "",
          country: p.country || "",
          products_services: p.products_services || "",
          target_industries: p.target_industries || "",
          target_customer_types: p.target_customer_types || "",
          target_locations: p.target_locations || "",
          preferred_languages: p.preferred_languages || "",
          primary_contact: p.primary_contact || "",
          sales_contact: p.sales_contact || "",
          support_contact: p.support_contact || "",
        });
      })
      .catch((err) => setError(err.response?.data?.error || "Failed to load onboarding."))
      .finally(() => setLoading(false));
  }, []);

  const saveStep = async (nextStep, completed = false) => {
    setSaving(true);
    setError("");
    try {
      await api.put("/business/onboarding", {
        ...form,
        onboarding_step: nextStep,
        onboarding_completed: completed,
      });
      if (completed || nextStep === "exit") {
        navigate("/dashboard", { replace: true });
      } else {
        setStep(nextStep);
      }
    } catch (err) {
      setError(err.response?.data?.error || "Could not save onboarding.");
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <p className="text-sm">Loading onboarding...</p>
      </div>
    );
  }

  return (
    <div
      className="min-h-screen px-4 py-12"
      style={{ backgroundColor: "var(--bg-main)", color: "var(--text-primary)" }}
    >
      <div
        className="mx-auto max-w-2xl rounded-2xl border p-8 shadow-sm space-y-6"
        style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}
      >
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div
              className="flex h-10 w-10 items-center justify-center rounded-xl text-white"
              style={{ backgroundColor: "var(--btn-primary)" }}
            >
              <Sparkles className="h-5 w-5" />
            </div>
            <div>
              <h1 className="text-xl font-semibold">Company Onboarding</h1>
              <p className="text-xs" style={{ color: "var(--text-secondary)" }}>
                Step {step} of 3
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={() => saveStep(step, false).then(() => navigate("/dashboard"))}
            className="text-xs font-medium underline cursor-pointer"
            style={{ color: "var(--text-secondary)" }}
          >
            Save &amp; Finish Later
          </button>
        </div>

        {error && (
          <div className="flex items-center gap-2 rounded-lg border border-rose-300 bg-rose-50 px-3 py-2 text-sm text-rose-800">
            <AlertCircle className="h-4 w-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        {step === 1 && (
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div className="sm:col-span-2">
              <label className="block text-xs font-medium mb-1">Company Name</label>
              <input
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
                className="w-full rounded-xl border px-3.5 py-2 text-sm"
                style={{ borderColor: "var(--border-subtle)" }}
              />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Industry</label>
              <input
                value={form.industry}
                onChange={(e) => setForm({ ...form, industry: e.target.value })}
                className="w-full rounded-xl border px-3.5 py-2 text-sm"
                style={{ borderColor: "var(--border-subtle)" }}
              />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Website</label>
              <input
                value={form.website}
                onChange={(e) => setForm({ ...form, website: e.target.value })}
                className="w-full rounded-xl border px-3.5 py-2 text-sm"
                style={{ borderColor: "var(--border-subtle)" }}
              />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Business Email</label>
              <input
                value={form.email}
                onChange={(e) => setForm({ ...form, email: e.target.value })}
                className="w-full rounded-xl border px-3.5 py-2 text-sm"
                style={{ borderColor: "var(--border-subtle)" }}
              />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Business Phone</label>
              <input
                value={form.phone}
                onChange={(e) => setForm({ ...form, phone: e.target.value })}
                className="w-full rounded-xl border px-3.5 py-2 text-sm"
                style={{ borderColor: "var(--border-subtle)" }}
              />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">City</label>
              <input
                value={form.city}
                onChange={(e) => setForm({ ...form, city: e.target.value })}
                className="w-full rounded-xl border px-3.5 py-2 text-sm"
                style={{ borderColor: "var(--border-subtle)" }}
              />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Country</label>
              <input
                value={form.country}
                onChange={(e) => setForm({ ...form, country: e.target.value })}
                className="w-full rounded-xl border px-3.5 py-2 text-sm"
                style={{ borderColor: "var(--border-subtle)" }}
              />
            </div>
          </div>
        )}

        {step === 2 && (
          <div className="space-y-4">
            <div>
              <label className="block text-xs font-medium mb-1">Products &amp; Services</label>
              <textarea
                rows={3}
                value={form.products_services}
                onChange={(e) => setForm({ ...form, products_services: e.target.value })}
                className="w-full rounded-xl border px-3.5 py-2 text-sm"
                style={{ borderColor: "var(--border-subtle)" }}
              />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Target Industries</label>
              <input
                value={form.target_industries}
                onChange={(e) => setForm({ ...form, target_industries: e.target.value })}
                placeholder="e.g. Manufacturing, Healthcare"
                className="w-full rounded-xl border px-3.5 py-2 text-sm"
                style={{ borderColor: "var(--border-subtle)" }}
              />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Target Locations</label>
              <input
                value={form.target_locations}
                onChange={(e) => setForm({ ...form, target_locations: e.target.value })}
                placeholder="e.g. Chennai, Bengaluru"
                className="w-full rounded-xl border px-3.5 py-2 text-sm"
                style={{ borderColor: "var(--border-subtle)" }}
              />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Preferred Languages</label>
              <input
                value={form.preferred_languages}
                onChange={(e) => setForm({ ...form, preferred_languages: e.target.value })}
                placeholder="e.g. English, Tamil, Hindi"
                className="w-full rounded-xl border px-3.5 py-2 text-sm"
                style={{ borderColor: "var(--border-subtle)" }}
              />
            </div>
          </div>
        )}

        {step === 3 && (
          <div className="space-y-4">
            <div>
              <label className="block text-xs font-medium mb-1">Primary Contact</label>
              <input
                value={form.primary_contact}
                onChange={(e) => setForm({ ...form, primary_contact: e.target.value })}
                className="w-full rounded-xl border px-3.5 py-2 text-sm"
                style={{ borderColor: "var(--border-subtle)" }}
              />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Sales Contact</label>
              <input
                value={form.sales_contact}
                onChange={(e) => setForm({ ...form, sales_contact: e.target.value })}
                className="w-full rounded-xl border px-3.5 py-2 text-sm"
                style={{ borderColor: "var(--border-subtle)" }}
              />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Support Contact</label>
              <input
                value={form.support_contact}
                onChange={(e) => setForm({ ...form, support_contact: e.target.value })}
                className="w-full rounded-xl border px-3.5 py-2 text-sm"
                style={{ borderColor: "var(--border-subtle)" }}
              />
            </div>
          </div>
        )}

        <div className="flex items-center justify-between pt-4">
          <button
            type="button"
            disabled={step <= 1 || saving}
            onClick={() => setStep(step - 1)}
            className="rounded-xl border px-4 py-2 text-sm font-medium disabled:opacity-40 cursor-pointer"
            style={{ borderColor: "var(--border-subtle)" }}
          >
            Back
          </button>
          {step < 3 ? (
            <button
              type="button"
              disabled={saving}
              onClick={() => saveStep(step + 1, false)}
              className="rounded-xl px-5 py-2 text-sm font-semibold text-white cursor-pointer"
              style={{ backgroundColor: "var(--btn-primary)" }}
            >
              {saving ? "Saving..." : "Save & Continue"}
            </button>
          ) : (
            <button
              type="button"
              disabled={saving}
              onClick={() => saveStep(3, true)}
              className="inline-flex items-center gap-2 rounded-xl px-5 py-2 text-sm font-semibold text-white cursor-pointer"
              style={{ backgroundColor: "var(--btn-primary)" }}
            >
              <CheckCircle2 className="h-4 w-4" />
              {saving ? "Completing..." : "Complete Onboarding"}
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
