import { useState } from "react";
import api from "../services/api";
import { useAuth } from "../context/AuthContext";

export default function SettingsPage() {
  const { user, business, refreshProfile } = useAuth();
  const [notice, setNotice] = useState("");
  const [error, setError] = useState("");

  const [profile, setProfile] = useState({
    full_name: user?.full_name || "",
    email_notifications: user?.preferences?.email_notifications ?? true,
    business_name: business?.name || "",
    category: business?.category || "",
    location: business?.location || "",
    phone: business?.phone || "",
    website: business?.website || "",
    description: business?.description || "",
  });

  const [passwords, setPasswords] = useState({
    current_password: "",
    new_password: "",
  });

  const handleProfileSave = async (e) => {
    e.preventDefault();
    setNotice("");
    setError("");
    try {
      await api.put("/auth/profile", {
        full_name: profile.full_name,
        preferences: { email_notifications: profile.email_notifications },
        business: {
          name: profile.business_name,
          category: profile.category,
          location: profile.location,
          phone: profile.phone,
          website: profile.website,
          description: profile.description,
        },
      });
      await refreshProfile();
      setNotice("Profile and business settings saved.");
    } catch (err) {
      setError(err.response?.data?.error || "Failed to update settings.");
    }
  };

  const handlePasswordSave = async (e) => {
    e.preventDefault();
    setNotice("");
    setError("");
    try {
      await api.put("/auth/password", passwords);
      setPasswords({ current_password: "", new_password: "" });
      setNotice("Password updated successfully.");
    } catch (err) {
      setError(err.response?.data?.error || "Password update failed.");
    }
  };

  return (
    <div className="max-w-3xl space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-slate-900">Settings</h2>
        <p className="text-sm text-slate-600">
          Manage your profile, business information, preferences, and password.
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
        onSubmit={handleProfileSave}
        className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm space-y-4"
      >
        <h3 className="text-base font-semibold text-slate-900">
          User & Business Profile
        </h3>
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">
              Full Name
            </label>
            <input
              required
              value={profile.full_name}
              onChange={(e) =>
                setProfile({ ...profile, full_name: e.target.value })
              }
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">
              Business Name
            </label>
            <input
              required
              value={profile.business_name}
              onChange={(e) =>
                setProfile({ ...profile, business_name: e.target.value })
              }
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">
              Category
            </label>
            <input
              value={profile.category}
              onChange={(e) =>
                setProfile({ ...profile, category: e.target.value })
              }
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">
              Location
            </label>
            <input
              value={profile.location}
              onChange={(e) =>
                setProfile({ ...profile, location: e.target.value })
              }
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">
              Phone
            </label>
            <input
              value={profile.phone}
              onChange={(e) => setProfile({ ...profile, phone: e.target.value })}
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">
              Website
            </label>
            <input
              value={profile.website}
              onChange={(e) =>
                setProfile({ ...profile, website: e.target.value })
              }
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
        </div>
        <label className="flex items-center gap-2 text-sm text-slate-700">
          <input
            type="checkbox"
            checked={profile.email_notifications}
            onChange={(e) =>
              setProfile({ ...profile, email_notifications: e.target.checked })
            }
          />
          Enable email notifications
        </label>
        <button
          type="submit"
          className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white hover:bg-indigo-700 cursor-pointer"
        >
          Save Changes
        </button>
      </form>

      <form
        onSubmit={handlePasswordSave}
        className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm space-y-4"
      >
        <h3 className="text-base font-semibold text-slate-900">
          Change Password
        </h3>
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">
              Current Password
            </label>
            <input
              type="password"
              required
              value={passwords.current_password}
              onChange={(e) =>
                setPasswords({ ...passwords, current_password: e.target.value })
              }
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">
              New Password (min 6 chars)
            </label>
            <input
              type="password"
              required
              minLength={6}
              value={passwords.new_password}
              onChange={(e) =>
                setPasswords({ ...passwords, new_password: e.target.value })
              }
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
        </div>
        <button
          type="submit"
          className="rounded-lg bg-slate-800 px-4 py-2 text-sm font-semibold text-white hover:bg-slate-900 cursor-pointer"
        >
          Update Password
        </button>
      </form>
    </div>
  );
}
