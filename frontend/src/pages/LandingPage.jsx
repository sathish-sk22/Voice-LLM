import { Link } from "react-router-dom";
import { Sparkles, Check, ArrowRight, Sun, Moon } from "lucide-react";
import { useTheme } from "../context/ThemeContext";
import { useAuth } from "../context/AuthContext";

const FEATURES = [
  {
    title: "Authorized Lead Discovery",
    desc: "Import CSVs with automatic duplicate detection and track explicit contact consent before any outreach.",
  },
  {
    title: "Campaign Readiness Review",
    desc: "Organize prospects into targeted campaigns, verify contact eligibility, and approve campaigns cleanly.",
  },
  {
    title: "CRM Interactions & Follow-ups",
    desc: "Record meetings, emails, and calls in one calm workspace with scheduled follow-ups and reminders.",
  },
  {
    title: "Business Document Library",
    desc: "Store product catalogues, pricing sheets, and company profiles securely in one place.",
  },
];

const FAQS = [
  {
    q: "Who is VoiceReach AI built for?",
    a: "Small and medium-sized businesses that want a calm, structured sales CRM without cluttered enterprise complexity.",
  },
  {
    q: "How does contact eligibility work?",
    a: "Every lead tracks its source, consent status, and suppression flag separately so you never assume permission without verification.",
  },
  {
    q: "Can we switch between Light and Dark mode?",
    a: "Yes. VoiceReach AI includes full Light and Dark themes that persist across sessions.",
  },
];

export default function LandingPage() {
  const { theme, toggleTheme } = useTheme();
  const { user } = useAuth();

  return (
    <div
      className="min-h-screen"
      style={{ backgroundColor: "var(--bg-main)", color: "var(--text-primary)" }}
    >
      {/* Navigation */}
      <header
        className="sticky top-0 z-20 border-b backdrop-blur-sm"
        style={{
          backgroundColor: "var(--bg-surface)",
          borderColor: "var(--border-subtle)",
        }}
      >
        <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
          <div className="flex items-center gap-2.5">
            <div
              className="flex h-9 w-9 items-center justify-center rounded-xl text-white"
              style={{ backgroundColor: "var(--btn-primary)" }}
            >
              <Sparkles className="h-4 w-4" />
            </div>
            <span className="text-base font-semibold tracking-tight">VoiceReach AI</span>
          </div>

          <nav className="hidden md:flex items-center gap-6 text-sm" style={{ color: "var(--text-secondary)" }}>
            <a href="#features" className="hover:opacity-80">Features</a>
            <a href="#how-it-works" className="hover:opacity-80">How it works</a>
            <a href="#pricing" className="hover:opacity-80">Pricing</a>
            <a href="#faq" className="hover:opacity-80">FAQ</a>
          </nav>

          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={toggleTheme}
              aria-label="Toggle theme"
              className="rounded-lg border p-2 cursor-pointer"
              style={{ borderColor: "var(--border-subtle)" }}
            >
              {theme === "dark" ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </button>
            {user ? (
              <Link
                to="/dashboard"
                className="rounded-xl px-4 py-2 text-sm font-semibold text-white"
                style={{ backgroundColor: "var(--btn-primary)" }}
              >
                Open Workspace
              </Link>
            ) : (
              <>
                <Link to="/login" className="px-3 py-2 text-sm font-medium hover:opacity-80">
                  Sign In
                </Link>
                <Link
                  to="/register"
                  className="rounded-xl px-4 py-2 text-sm font-semibold text-white"
                  style={{ backgroundColor: "var(--btn-primary)" }}
                >
                  Get Started
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      {/* Hero */}
      <section className="mx-auto max-w-4xl px-6 py-20 text-center space-y-6">
        <p className="text-xs font-semibold uppercase tracking-widest" style={{ color: "var(--accent)" }}>
          Sales Prospecting &amp; CRM Platform
        </p>
        <h1 className="text-4xl sm:text-5xl font-semibold tracking-tight leading-tight">
          Calm, structured sales workflows for growing businesses.
        </h1>
        <p className="mx-auto max-w-2xl text-base sm:text-lg" style={{ color: "var(--text-secondary)" }}>
          Manage leads, verify contact eligibility, organize campaigns, store product catalogues, and track every customer follow-up in one refined workspace.
        </p>
        <div className="flex flex-wrap justify-center gap-4 pt-2">
          <Link
            to="/register"
            className="inline-flex items-center gap-2 rounded-xl px-6 py-3 text-sm font-semibold text-white"
            style={{ backgroundColor: "var(--btn-primary)" }}
          >
            Get Started <ArrowRight className="h-4 w-4" />
          </Link>
          <a
            href="#features"
            className="inline-flex items-center gap-2 rounded-xl border px-6 py-3 text-sm font-semibold"
            style={{ borderColor: "var(--border-subtle)", backgroundColor: "var(--bg-surface)" }}
          >
            Explore Features
          </a>
        </div>
      </section>

      {/* Features */}
      <section id="features" className="mx-auto max-w-6xl px-6 py-16">
        <h2 className="text-2xl font-semibold tracking-tight mb-8">Everything your sales team needs</h2>
        <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
          {FEATURES.map((f) => (
            <div
              key={f.title}
              className="rounded-2xl border p-6 space-y-2"
              style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}
            >
              <h3 className="text-lg font-semibold">{f.title}</h3>
              <p className="text-sm leading-relaxed" style={{ color: "var(--text-secondary)" }}>
                {f.desc}
              </p>
            </div>
          ))}
        </div>
      </section>

      {/* How it works */}
      <section id="how-it-works" className="mx-auto max-w-6xl px-6 py-16">
        <h2 className="text-2xl font-semibold tracking-tight mb-8">How it works</h2>
        <div className="grid grid-cols-1 gap-6 md:grid-cols-3">
          {[
            ["1. Onboard your business", "Set up your company profile, target industries, and upload product PDFs."],
            ["2. Import & review leads", "Add prospects manually or via CSV, deduplicate, and verify contact consent."],
            ["3. Run campaigns & follow-ups", "Group leads into campaigns, log interactions, and track conversion analytics."],
          ].map(([title, desc]) => (
            <div
              key={title}
              className="rounded-2xl border p-6 space-y-2"
              style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}
            >
              <h3 className="text-base font-semibold">{title}</h3>
              <p className="text-sm" style={{ color: "var(--text-secondary)" }}>{desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Pricing */}
      <section id="pricing" className="mx-auto max-w-4xl px-6 py-16">
        <h2 className="text-2xl font-semibold tracking-tight mb-8 text-center">Simple, transparent pricing</h2>
        <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
          {[
            {
              name: "Starter",
              price: "$0",
              items: ["Up to 500 leads", "Campaign management", "PDF document library"],
            },
            {
              name: "Growth",
              price: "$49/mo",
              items: ["Unlimited leads & CSV imports", "Contact eligibility tracking", "Full analytics & team access"],
            },
          ].map((plan) => (
            <div
              key={plan.name}
              className="rounded-2xl border p-6 space-y-4"
              style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}
            >
              <div>
                <h3 className="text-lg font-semibold">{plan.name}</h3>
                <p className="text-3xl font-semibold mt-1">{plan.price}</p>
              </div>
              <ul className="space-y-2 text-sm" style={{ color: "var(--text-secondary)" }}>
                {plan.items.map((it) => (
                  <li key={it} className="flex items-center gap-2">
                    <Check className="h-4 w-4" style={{ color: "var(--accent)" }} /> {it}
                  </li>
                ))}
              </ul>
              <Link
                to="/register"
                className="block w-full rounded-xl py-2.5 text-center text-sm font-semibold text-white"
                style={{ backgroundColor: "var(--btn-primary)" }}
              >
                Get Started
              </Link>
            </div>
          ))}
        </div>
      </section>

      {/* FAQ */}
      <section id="faq" className="mx-auto max-w-4xl px-6 py-16 space-y-4">
        <h2 className="text-2xl font-semibold tracking-tight mb-6">Frequently Asked Questions</h2>
        {FAQS.map((f) => (
          <div
            key={f.q}
            className="rounded-2xl border p-5 space-y-1"
            style={{ backgroundColor: "var(--bg-surface)", borderColor: "var(--border-subtle)" }}
          >
            <h3 className="text-sm font-semibold">{f.q}</h3>
            <p className="text-sm" style={{ color: "var(--text-secondary)" }}>{f.a}</p>
          </div>
        ))}
      </section>

      <footer
        className="border-t py-8 text-center text-xs"
        style={{ borderColor: "var(--border-subtle)", color: "var(--text-secondary)" }}
      >
        © {new Date().getFullYear()} VoiceReach AI. Built for modern sales teams.
      </footer>
    </div>
  );
}
