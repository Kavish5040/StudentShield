"use client";

import { useState } from "react";
import { verifyOffer, ApiError } from "@/lib/api";
import { VerifyResponse, CheckResult } from "@/types/verification";

// Sample test cases for easy review demonstration
const TEST_SAMPLES = [
  {
    name: "Fee Request (Scam Signal)",
    text: "Congratulations! You have been selected for our Data Entry internship at TechWorks India. Pay a registration fee of ₹999 through UPI (pay@techworks) before your joining date to confirm your seat. Urgent — limited slots!",
    gstin: "27AAPFU0939F1ZV",
  },
  {
    name: "Benign Offer (Legitimate Phrasing)",
    text: "We are pleased to offer you the position of Software Engineering Intern at Infosys Ltd. Your start date is 1st October 2024. Please bring your original academic documents on the first day. No advance payment is required.",
    gstin: "27AAACI4798L3ZW",
  },
  {
    name: "Valid GSTIN Checksum",
    text: "Offer letter from Acme Solutions Pvt Ltd. Please report to our Chennai office on Monday for onboarding. Contact hr@acme.com for inquiries.",
    gstin: "27AAPFU0939F1ZV",
  },
  {
    name: "Corrupted GSTIN Checksum",
    text: "Shortlisted for interview. Please confirm your availability by reply email.",
    gstin: "27AAPFU0939F1ZX",
  },
];

export default function Home() {
  const [inputText, setInputText] = useState("");
  const [gstin, setGstin] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [validationError, setValidationError] = useState<string | null>(null);
  const [result, setResult] = useState<VerifyResponse | null>(null);

  const handleVerify = async (e: React.FormEvent) => {
    e.preventDefault();
    setValidationError(null);
    setError(null);

    // Empty input validation per specifications
    if (!inputText.trim() && !gstin.trim()) {
      setValidationError("Please enter an offer or job message first.");
      return;
    }

    setLoading(true);
    setResult(null);

    try {
      const response = await verifyOffer({
        input_text: inputText.trim() || null,
        gstin: gstin.trim() || null,
      });
      setResult(response);
    } catch (err: unknown) {
      if (err instanceof ApiError) {
        setError(err.message);
      } else {
        setError("Unable to connect to StudentShield verification service.");
      }
    } finally {
      setLoading(false);
    }
  };

  const handleClear = () => {
    setInputText("");
    setGstin("");
    setResult(null);
    setError(null);
    setValidationError(null);
  };

  const loadSample = (sample: (typeof TEST_SAMPLES)[number]) => {
    setInputText(sample.text);
    setGstin(sample.gstin);
    setResult(null);
    setError(null);
    setValidationError(null);
  };

  // Group checks
  const executedChecks = result?.checks.filter(
    (c) => c.status !== "not_implemented"
  ) || [];

  const notImplementedChecks = result?.checks.filter(
    (c) => c.status === "not_implemented"
  ) || [];

  return (
    <main className="min-h-screen py-10 px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto">
      {/* Header */}
      <header className="mb-8 text-center sm:text-left border-b border-slate-200 pb-6">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <div className="flex items-center gap-3 justify-center sm:justify-start">
              <span className="inline-flex items-center justify-center w-10 h-10 rounded-lg bg-indigo-600 text-white font-bold shadow-sm">
                🛡️
              </span>
              <h1 className="text-3xl font-bold tracking-tight text-slate-900">
                StudentShield
              </h1>
            </div>
            <p className="text-base text-slate-600 mt-2 font-medium">
              Decision-support verification for internship & job offers
            </p>
            <p className="text-sm text-slate-500 mt-1 max-w-2xl">
              Check submitted offers for deterministic risk signals (fee demands,
              fake GSTINs) before you respond. The student makes the final
              decision.
            </p>
          </div>

          <div className="flex sm:flex-col items-center sm:items-end justify-center gap-2">
            <span className="inline-flex items-center rounded-full bg-indigo-50 px-3 py-1 text-xs font-semibold text-indigo-700 ring-1 ring-inset ring-indigo-700/20">
              ~30% Review Slice
            </span>
            <span className="text-xs text-slate-500">
              FastAPI:{" "}
              <code className="bg-slate-100 px-1.5 py-0.5 rounded text-slate-700">
                POST /api/verify
              </code>
            </span>
          </div>
        </div>
      </header>

      {/* Preset Samples */}
      <section className="mb-6 bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-3">
          <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
            Quick Test Samples (Review Demo)
          </span>
          <span className="text-xs text-slate-400">
            Click to auto-fill sample text & GSTIN
          </span>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-2">
          {TEST_SAMPLES.map((sample, idx) => (
            <button
              key={idx}
              type="button"
              onClick={() => loadSample(sample)}
              className="text-left px-3 py-2 text-xs font-medium rounded-lg border border-slate-200 bg-slate-50 hover:bg-indigo-50 hover:border-indigo-300 hover:text-indigo-800 transition-colors"
            >
              {sample.name}
            </button>
          ))}
        </div>
      </section>

      {/* Verification Form */}
      <section className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden mb-8">
        <form onSubmit={handleVerify} className="p-6">
          {/* Validation Error */}
          {validationError && (
            <div className="mb-5 p-4 rounded-lg bg-amber-50 border border-amber-200 flex items-start gap-3">
              <span className="text-amber-600 font-bold text-lg leading-none mt-0.5">
                ⚠️
              </span>
              <div>
                <h3 className="text-sm font-semibold text-amber-900">
                  Input required
                </h3>
                <p className="text-sm text-amber-800 mt-0.5">{validationError}</p>
              </div>
            </div>
          )}

          {/* Backend / Network Error */}
          {error && (
            <div className="mb-5 p-4 rounded-lg bg-rose-50 border border-rose-200 flex items-start gap-3">
              <span className="text-rose-600 font-bold text-lg leading-none mt-0.5">
                ✕
              </span>
              <div>
                <h3 className="text-sm font-semibold text-rose-900">
                  Service Error
                </h3>
                <p className="text-sm text-rose-800 mt-0.5">{error}</p>
                <p className="text-xs text-rose-600 mt-1">
                  Ensure the FastAPI backend is running via:{" "}
                  <code className="bg-rose-100 px-1 py-0.5 rounded">
                    uvicorn backend.main:app --reload --port 8000
                  </code>
                </p>
              </div>
            </div>
          )}

          {/* Offer Text Area */}
          <div className="mb-5">
            <label
              htmlFor="offer-text"
              className="block text-sm font-semibold text-slate-800 mb-1.5"
            >
              Offer or Job Message Text <span className="text-rose-500">*</span>
            </label>
            <textarea
              id="offer-text"
              rows={6}
              value={inputText}
              onChange={(e) => {
                setInputText(e.target.value);
                if (validationError) setValidationError(null);
              }}
              placeholder="Paste the full internship or job offer message, email body, or manual description here..."
              className="w-full rounded-lg border border-slate-300 px-3.5 py-2.5 text-sm text-slate-900 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-600 focus:border-indigo-600 transition"
              disabled={loading}
            />
            <div className="flex justify-between items-center mt-1.5">
              <span className="text-xs text-slate-400">
                Scanned for fee demands, payment language, and urgency pressure
              </span>
              <span className="text-xs text-slate-500">
                {inputText.length} characters
              </span>
            </div>
          </div>

          {/* GSTIN Input */}
          <div className="mb-6">
            <label
              htmlFor="gstin-input"
              className="block text-sm font-semibold text-slate-800 mb-1.5"
            >
              Claimed GSTIN{" "}
              <span className="text-xs font-normal text-slate-500">
                (Optional — 15-character Goods and Services Tax ID)
              </span>
            </label>
            <input
              type="text"
              id="gstin-input"
              value={gstin}
              onChange={(e) => setGstin(e.target.value.toUpperCase())}
              placeholder="e.g. 27AAPFU0939F1ZV"
              maxLength={18}
              className="w-full sm:w-80 rounded-lg border border-slate-300 px-3.5 py-2 text-sm text-slate-900 font-mono uppercase placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-600 focus:border-indigo-600 transition"
              disabled={loading}
            />
            <p className="text-xs text-slate-500 mt-1">
              Offline validation: checks 15-char structure and GSTN Luhn mod-36
              checksum.
            </p>
          </div>

          {/* Actions */}
          <div className="flex items-center gap-3 pt-3 border-t border-slate-100">
            <button
              type="submit"
              disabled={loading}
              className="inline-flex items-center justify-center rounded-lg bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-indigo-500 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-600 disabled:opacity-60 disabled:cursor-not-allowed transition"
            >
              {loading ? (
                <>
                  <svg
                    className="animate-spin -ml-1 mr-2 h-4 w-4 text-white"
                    fill="none"
                    viewBox="0 0 24 24"
                  >
                    <circle
                      className="opacity-25"
                      cx="12"
                      cy="12"
                      r="10"
                      stroke="currentColor"
                      strokeWidth="4"
                    />
                    <path
                      className="opacity-75"
                      fill="currentColor"
                      d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                    />
                  </svg>
                  Analyzing offer...
                </>
              ) : (
                "Verify Offer"
              )}
            </button>

            <button
              type="button"
              onClick={handleClear}
              disabled={loading}
              className="rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm font-medium text-slate-700 hover:bg-slate-50 transition"
            >
              Clear
            </button>
          </div>
        </form>
      </section>

      {/* Results Section */}
      {result && (
        <div className="space-y-6 animate-fadeIn">
          {/* Summary / Principle Banner */}
          <section className="bg-white rounded-xl border border-slate-200 shadow-sm p-6">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-4 border-b border-slate-100 gap-3">
              <div>
                <h2 className="text-xl font-bold text-slate-900">
                  Verification Findings
                </h2>
                <p className="text-xs text-slate-500 mt-0.5">
                  Evaluated by StudentShield ~30% review pipeline
                </p>
              </div>

              {/* Counters */}
              <div className="flex items-center gap-3">
                <div className="text-center px-3 py-1.5 rounded-lg bg-slate-50 border border-slate-200">
                  <span className="block text-xs font-semibold text-slate-400 uppercase">
                    Checks Run
                  </span>
                  <span className="text-base font-bold text-slate-800">
                    {result.summary.checks_run}
                  </span>
                </div>
                <div
                  className={`text-center px-3 py-1.5 rounded-lg border ${
                    result.summary.signals_detected > 0
                      ? "bg-amber-50 border-amber-300 text-amber-900"
                      : "bg-emerald-50 border-emerald-300 text-emerald-900"
                  }`}
                >
                  <span className="block text-xs font-semibold uppercase opacity-75">
                    Risk Signals
                  </span>
                  <span className="text-base font-bold">
                    {result.summary.signals_detected}
                  </span>
                </div>
                <div className="text-center px-3 py-1.5 rounded-lg bg-slate-50 border border-slate-200">
                  <span className="block text-xs font-semibold text-slate-400 uppercase">
                    Pending
                  </span>
                  <span className="text-base font-bold text-slate-800">
                    {result.summary.checks_not_implemented}
                  </span>
                </div>
              </div>
            </div>

            {/* StudentShield Principle Disclaimer */}
            <div className="mt-4 p-3.5 rounded-lg bg-indigo-50/70 border border-indigo-100 text-xs text-indigo-950 flex items-start gap-2.5">
              <span className="text-indigo-600 font-bold text-base leading-none">
                ℹ️
              </span>
              <div>
                <p className="font-semibold">
                  Decision-Support Notice (PROJECT_RULES.md §5)
                </p>
                <p className="mt-0.5 leading-relaxed text-indigo-900">
                  {result.summary.note}
                </p>
              </div>
            </div>
          </section>

          {/* Section 1: Checks that Actually Ran */}
          <section className="space-y-4">
            <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
              <span>Executed Verification Checks</span>
              <span className="text-xs font-normal text-slate-500">
                (Deterministic rule-based & offline math)
              </span>
            </h3>

            <div className="grid grid-cols-1 gap-4">
              {executedChecks.map((check) => (
                <ExecutedCheckCard key={check.check_type} check={check} />
              ))}
            </div>
          </section>

          {/* Section 2: Checks NOT Yet Implemented */}
          <section className="bg-white rounded-xl border border-slate-200 shadow-sm p-6">
            <div className="mb-4">
              <div className="flex items-center justify-between">
                <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
                  <span>Pending Phase 1 Checks</span>
                  <span className="text-xs font-semibold px-2 py-0.5 rounded bg-slate-100 text-slate-600">
                    Not Implemented
                  </span>
                </h3>
                <span className="text-xs text-slate-400">
                  7 checks scheduled for subsequent Phase 1 milestones
                </span>
              </div>
              <p className="text-xs text-slate-500 mt-1">
                The API explicitly reports these stubs rather than hiding them,
                ensuring transparency about verification limits.
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {notImplementedChecks.map((check) => (
                <div
                  key={check.check_type}
                  className="p-3 rounded-lg border border-dashed border-slate-200 bg-slate-50/50"
                >
                  <div className="flex items-center justify-between mb-1">
                    <span className="font-mono text-xs font-bold text-slate-700 uppercase">
                      {check.check_type}
                    </span>
                    <span className="text-[11px] font-medium px-2 py-0.5 rounded bg-slate-200 text-slate-700">
                      Phase 1 Pending
                    </span>
                  </div>
                  <p className="text-xs text-slate-600 leading-relaxed">
                    {check.evidence}
                  </p>
                </div>
              ))}
            </div>
          </section>
        </div>
      )}
    </main>
  );
}

// ---------------------------------------------------------------------------
// Executed Check Card Component
// ---------------------------------------------------------------------------

function ExecutedCheckCard({ check }: { check: CheckResult }) {
  const isFeeCheck = check.check_type === "fee_payment_signal";
  const title = isFeeCheck
    ? "Fee / Payment Signal Detection"
    : "GSTIN Offline Validation";

  // Status mapping
  let statusBadgeClasses = "bg-slate-100 text-slate-700 border-slate-300";
  let statusLabel = check.status.toUpperCase();

  if (check.status === "pass") {
    statusBadgeClasses = "bg-emerald-50 text-emerald-800 border-emerald-200";
    statusLabel = "VALIDATION PASSED";
  } else if (check.status === "warning") {
    statusBadgeClasses = "bg-amber-50 text-amber-800 border-amber-200";
    statusLabel = "RISK SIGNAL DETECTED";
  } else if (check.status === "fail") {
    statusBadgeClasses = "bg-rose-50 text-rose-800 border-rose-200";
    statusLabel = "VALIDATION FAILED";
  }

  return (
    <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6 transition">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-3 border-b border-slate-100">
        <div>
          <span className="text-xs font-mono font-semibold text-slate-400 uppercase">
            {check.check_type}
          </span>
          <h4 className="text-lg font-bold text-slate-900">{title}</h4>
        </div>

        <div className="flex items-center gap-2">
          <span
            className={`inline-flex items-center px-3 py-1 rounded-full text-xs font-bold border ${statusBadgeClasses}`}
          >
            {statusLabel}
          </span>
        </div>
      </div>

      {/* Signal code & source */}
      <div className="flex flex-wrap items-center gap-2 mt-3 mb-3 text-xs">
        <span className="text-slate-500">Signal Code:</span>
        <code className="bg-slate-100 text-slate-800 px-2 py-0.5 rounded font-mono font-semibold">
          {check.score_or_signal}
        </code>
        <span className="text-slate-300">•</span>
        <span className="text-slate-500">Source:</span>
        <span className="font-medium text-slate-700">{check.source}</span>
      </div>

      {/* Evidence description */}
      <div className="p-3.5 rounded-lg bg-slate-50 border border-slate-200 text-sm text-slate-800 leading-relaxed">
        <span className="font-semibold text-slate-900 block mb-1">
          Evidence Finding:
        </span>
        {check.evidence}
      </div>

      {/* Detailed rule matches (Fee detection) */}
      {isFeeCheck && check.details.rules_matched && check.details.rules_matched.length > 0 && (
        <div className="mt-4 pt-3 border-t border-slate-100">
          <h5 className="text-xs font-bold text-slate-700 uppercase tracking-wider mb-2">
            Triggered Language Rules ({check.details.rules_matched.length})
          </h5>
          <div className="space-y-2">
            {check.details.rules_matched.map((rule, rIdx) => (
              <div
                key={rIdx}
                className="p-2.5 rounded bg-amber-50/50 border border-amber-200 text-xs text-slate-800"
              >
                <div className="flex items-center justify-between mb-1">
                  <span className="font-mono font-bold text-amber-900">
                    {rule.rule_id}
                  </span>
                  <span className="text-amber-800 font-medium">
                    Weight: {rule.weight}
                  </span>
                </div>
                <p className="text-slate-700">{rule.description}</p>
                {rule.matched_snippets && rule.matched_snippets.length > 0 && (
                  <div className="mt-1 font-mono text-[11px] text-slate-600 bg-white/70 p-1.5 rounded border border-amber-100">
                    {rule.matched_snippets.join(" ")}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* GSTIN specific details */}
      {!isFeeCheck && check.details.format_valid !== undefined && (
        <div className="mt-4 pt-3 border-t border-slate-100 grid grid-cols-2 sm:grid-cols-4 gap-2 text-xs">
          <div className="p-2 rounded bg-slate-50 border border-slate-200">
            <span className="text-slate-400 block">Format Valid</span>
            <span className="font-semibold text-slate-800">
              {check.details.format_valid === true
                ? "Yes"
                : check.details.format_valid === false
                ? "No"
                : "N/A"}
            </span>
          </div>
          <div className="p-2 rounded bg-slate-50 border border-slate-200">
            <span className="text-slate-400 block">Checksum Valid</span>
            <span className="font-semibold text-slate-800">
              {check.details.checksum_valid === true
                ? "Yes (Mod-36)"
                : check.details.checksum_valid === false
                ? "Failed"
                : "N/A"}
            </span>
          </div>
          <div className="p-2 rounded bg-slate-50 border border-slate-200">
            <span className="text-slate-400 block">State Code</span>
            <span className="font-semibold text-slate-800">
              {check.details.state_code || "N/A"}
            </span>
          </div>
          <div className="p-2 rounded bg-slate-50 border border-slate-200">
            <span className="text-slate-400 block">Registry Lookup</span>
            <span className="font-semibold text-slate-600">
              {check.details.registry_lookup || "NOT_IMPLEMENTED"}
            </span>
          </div>
        </div>
      )}
    </div>
  );
}
