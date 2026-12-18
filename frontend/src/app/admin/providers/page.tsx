"use client";

import { useCallback, useEffect, useState } from "react";
import { EmptyState, ErrorState, LoadingState } from "@/components/ui/StateDisplay";
import { getApiErrorMessage } from "@/lib/api";
import {
  approveAdminProvider,
  getAdminProviders,
  rejectAdminProvider,
  suspendAdminProvider,
} from "@/services/provider";
import type { AdminProviderItem } from "@/types";

export default function AdminProvidersPage() {
  const [providers, setProviders] = useState<AdminProviderItem[]>([]);
  const [statusFilter, setStatusFilter] = useState<string>("pending");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [rejectReasons, setRejectReasons] = useState<Record<number, string>>({});

  const loadProviders = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const res = await getAdminProviders(statusFilter || undefined);
      setProviders(res.results);
    } catch (err) {
      setError(getApiErrorMessage(err, "Unable to load verification queue. Admin access required."));
    } finally {
      setLoading(false);
    }
  }, [statusFilter]);

  useEffect(() => {
    loadProviders();
  }, [loadProviders]);

  async function handleApprove(id: number) {
    setError("");
    try {
      await approveAdminProvider(id);
      await loadProviders();
    } catch (err) {
      setError(getApiErrorMessage(err, "Failed to approve provider."));
    }
  }

  async function handleReject(id: number) {
    const reason = (rejectReasons[id] || "").trim();
    if (!reason) {
      setError("Please enter a rejection reason before rejecting.");
      return;
    }
    setError("");
    try {
      await rejectAdminProvider(id, reason);
      await loadProviders();
    } catch (err) {
      setError(getApiErrorMessage(err, "Failed to reject provider."));
    }
  }

  async function handleSuspend(id: number) {
    setError("");
    try {
      await suspendAdminProvider(id);
      await loadProviders();
    } catch (err) {
      setError(getApiErrorMessage(err, "Failed to suspend provider."));
    }
  }

  return (
    <section className="mx-auto max-w-5xl px-4 py-8 space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Provider Verification Queue</h1>
          <p className="text-sm text-slate-600">Review documents and moderate provider verification.</p>
        </div>

        <select
          aria-label="Filter by status"
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
        >
          <option value="pending">Pending</option>
          <option value="verified">Verified</option>
          <option value="rejected">Rejected</option>
          <option value="suspended">Suspended</option>
          <option value="">All</option>
        </select>
      </div>

      {error && <ErrorState message={error} />}

      {loading ? (
        <LoadingState label="Loading providers..." />
      ) : providers.length === 0 ? (
        <EmptyState
          title="No providers in this queue"
          description="Try switching the status filter above."
        />
      ) : (
        <div className="space-y-4">
          {providers.map((provider) => (
            <div key={provider.id} className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs space-y-3">
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <h2 className="text-lg font-semibold text-slate-900">{provider.business_name}</h2>
                  <p className="text-sm text-slate-600">
                    {provider.name} &bull; {provider.email} &bull; {provider.phone}
                  </p>
                </div>
                <span className="rounded-full bg-indigo-50 px-3 py-1 text-xs font-semibold uppercase text-indigo-700">
                  {provider.verification_status}
                </span>
              </div>

              {provider.description && <p className="text-sm text-slate-700">{provider.description}</p>}

              <div className="text-xs text-slate-600">
                <strong>Documents ({provider.verification_documents.length}):</strong>{" "}
                {provider.verification_documents.map((d) => d.type).join(", ") || "None"}
              </div>

              {provider.verification_status === "pending" && (
                <div className="flex flex-col gap-3 pt-2 sm:flex-row sm:items-center">
                  <button
                    type="button"
                    onClick={() => handleApprove(provider.id)}
                    className="rounded-lg bg-emerald-600 px-4 py-2 text-sm font-semibold text-white hover:bg-emerald-700"
                  >
                    Approve
                  </button>
                  <input
                    type="text"
                    placeholder="Rejection reason..."
                    value={rejectReasons[provider.id] || ""}
                    onChange={(e) =>
                      setRejectReasons((prev) => ({ ...prev, [provider.id]: e.target.value }))
                    }
                    className="flex-1 rounded-lg border border-slate-300 px-3 py-2 text-sm"
                  />
                  <button
                    type="button"
                    onClick={() => handleReject(provider.id)}
                    className="rounded-lg bg-red-600 px-4 py-2 text-sm font-semibold text-white hover:bg-red-700"
                  >
                    Reject
                  </button>
                </div>
              )}

              {provider.verification_status === "verified" && (
                <div className="pt-2">
                  <button
                    type="button"
                    onClick={() => handleSuspend(provider.id)}
                    className="rounded-lg bg-amber-600 px-4 py-2 text-sm font-semibold text-white hover:bg-amber-700"
                  >
                    Suspend Provider
                  </button>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
