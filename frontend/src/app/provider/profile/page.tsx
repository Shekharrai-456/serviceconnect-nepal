"use client";

import { useEffect, useState } from "react";
import { ShieldAlert, ShieldCheck, Upload } from "lucide-react";
import { EmptyState, ErrorState, LoadingState } from "@/components/ui/StateDisplay";
import { getApiErrorMessage } from "@/lib/api";
import {
  getLocations,
  getProviderMe,
  submitForVerification,
  updateProviderMe,
  uploadVerificationDocument,
} from "@/services/provider";
import type { DocumentType, LocationItem, ProviderMe } from "@/types";

const DOC_OPTIONS: { value: DocumentType; label: string }[] = [
  { value: "citizenship", label: "Citizenship Certificate" },
  { value: "national_id", label: "National ID" },
  { value: "passport", label: "Passport" },
  { value: "driving_licence", label: "Driving Licence" },
  { value: "business_reg", label: "Business Registration (Optional)" },
  { value: "pan", label: "PAN (Optional)" },
];

export default function ProviderProfilePage() {
  const [profile, setProfile] = useState<ProviderMe | null>(null);
  const [locations, setLocations] = useState<LocationItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const [businessName, setBusinessName] = useState("");
  const [phone, setPhone] = useState("");
  const [description, setDescription] = useState("");
  const [experienceYears, setExperienceYears] = useState(0);
  const [selectedAreas, setSelectedAreas] = useState<number[]>([]);

  const [docType, setDocType] = useState<DocumentType>("citizenship");
  const [docFile, setDocFile] = useState<File | null>(null);
  const [saving, setSaving] = useState(false);

  async function loadData() {
    setLoading(true);
    setError("");
    try {
      const [me, locs] = await Promise.all([getProviderMe(), getLocations()]);
      setProfile(me);
      setLocations(locs);
      setBusinessName(me.business_name);
      setPhone(me.phone);
      setDescription(me.description);
      setExperienceYears(me.experience_years);
      setSelectedAreas(me.service_areas.map((a) => a.id));
    } catch (err) {
      setError(getApiErrorMessage(err, "Unable to load provider profile. Please log in as a provider."));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadData();
  }, []);

  function toggleArea(id: number) {
    setSelectedAreas((prev) =>
      prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id]
    );
  }

  async function handleSaveProfile(e: React.FormEvent) {
    e.preventDefault();
    setSaving(true);
    setError("");
    setNotice("");
    try {
      const updated = await updateProviderMe({
        business_name: businessName,
        phone,
        description,
        experience_years: Number(experienceYears),
        service_area_ids: selectedAreas,
      });
      setProfile(updated);
      setNotice("Profile updated.");
    } catch (err) {
      setError(getApiErrorMessage(err, "Failed to update profile."));
    } finally {
      setSaving(false);
    }
  }

  async function handleUploadDoc(e: React.FormEvent) {
    e.preventDefault();
    if (!docFile) return;
    setSaving(true);
    setError("");
    setNotice("");
    try {
      await uploadVerificationDocument(docType, docFile);
      setDocFile(null);
      setNotice("Document uploaded privately.");
      await loadData();
    } catch (err) {
      setError(getApiErrorMessage(err, "Document upload failed."));
    } finally {
      setSaving(false);
    }
  }

  async function handleSubmitVerification() {
    setSaving(true);
    setError("");
    setNotice("");
    try {
      const updated = await submitForVerification();
      setProfile(updated);
      setNotice("Submitted for admin verification.");
    } catch (err) {
      setError(getApiErrorMessage(err, "Cannot submit for verification yet."));
    } finally {
      setSaving(false);
    }
  }

  if (loading) return <LoadingState label="Loading provider profile..." />;
  if (error && !profile) {
    return (
      <section className="mx-auto max-w-3xl px-4 py-8">
        <ErrorState message={error} />
      </section>
    );
  }
  if (!profile) return <EmptyState title="Provider profile not found" />;

  return (
    <section className="mx-auto max-w-4xl px-4 py-8 space-y-6">
      <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="text-2xl font-bold text-slate-900">Provider Profile & Verification</h1>
            <p className="mt-1 text-xs text-slate-500">
              &ldquo;Verified&rdquo; means identity information was checked, not that work quality is guaranteed.
            </p>
          </div>
          <span className="inline-flex items-center gap-1.5 rounded-full bg-indigo-50 px-3 py-1 text-xs font-semibold uppercase text-indigo-700">
            <ShieldCheck className="h-4 w-4" aria-hidden="true" />
            {profile.verification_status}
          </span>
        </div>

        {!profile.email_verified && (
          <div className="mt-4 flex items-start gap-2 rounded-lg border border-amber-200 bg-amber-50 p-3 text-sm text-amber-800">
            <ShieldAlert className="h-5 w-5 shrink-0" aria-hidden="true" />
            <span>Verify your email address before submitting your profile for verification.</span>
          </div>
        )}

        {profile.verification_status === "rejected" && profile.rejection_reason && (
          <div className="mt-4 rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-800">
            <strong>Rejection reason:</strong> {profile.rejection_reason}
          </div>
        )}

        {error && <div className="mt-4"><ErrorState message={error} /></div>}
        {notice && (
          <div className="mt-4 rounded-lg border border-emerald-200 bg-emerald-50 p-3 text-sm text-emerald-800">
            {notice}
          </div>
        )}
      </div>

      <form onSubmit={handleSaveProfile} className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
        <h2 className="text-lg font-semibold text-slate-900">Business Details</h2>

        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label htmlFor="business_name" className="block text-sm font-medium text-slate-700">
              Business Name
            </label>
            <input
              id="business_name"
              type="text"
              required
              value={businessName}
              onChange={(e) => setBusinessName(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>

          <div>
            <label htmlFor="phone" className="block text-sm font-medium text-slate-700">
              Phone (Nepali Mobile)
            </label>
            <input
              id="phone"
              type="tel"
              required
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
        </div>

        <div>
          <label htmlFor="experience_years" className="block text-sm font-medium text-slate-700">
            Years of Experience
          </label>
          <input
            id="experience_years"
            type="number"
            min={0}
            max={70}
            value={experienceYears}
            onChange={(e) => setExperienceYears(Number(e.target.value))}
            className="mt-1 w-32 rounded-lg border border-slate-300 px-3 py-2 text-sm"
          />
        </div>

        <div>
          <label htmlFor="description" className="block text-sm font-medium text-slate-700">
            Description
          </label>
          <textarea
            id="description"
            rows={3}
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
          />
        </div>

        <div>
          <p className="text-sm font-medium text-slate-700">Service Areas</p>
          <div className="mt-2 grid grid-cols-1 gap-2 sm:grid-cols-2">
            {locations.map((loc) => (
              <label key={loc.id} className="flex items-center gap-2 text-sm text-slate-700">
                <input
                  type="checkbox"
                  checked={selectedAreas.includes(loc.id)}
                  onChange={() => toggleArea(loc.id)}
                  className="rounded border-slate-300 text-indigo-600"
                />
                <span>
                  {loc.district} &mdash; {loc.municipality} ({loc.area})
                </span>
              </label>
            ))}
          </div>
        </div>

        <button
          type="submit"
          disabled={saving}
          className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-50"
        >
          Save Profile
        </button>
      </form>

      <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
        <h2 className="text-lg font-semibold text-slate-900">Identity & Verification Documents</h2>
        <p className="text-xs text-slate-500">
          Documents are private and visible only to you and platform admins (JPEG, PNG, WebP, or PDF, max 5 MB).
        </p>

        {profile.verification_documents.length === 0 ? (
          <EmptyState
            title="No documents uploaded yet"
            description="Upload at least one identity document before submitting for verification."
          />
        ) : (
          <ul className="divide-y divide-slate-200 rounded-lg border border-slate-200">
            {profile.verification_documents.map((doc) => (
              <li key={doc.id} className="flex items-center justify-between px-4 py-2.5 text-sm">
                <span className="font-medium capitalize text-slate-800">{doc.type.replace("_", " ")}</span>
                <span className="text-xs text-slate-500">Uploaded</span>
              </li>
            ))}
          </ul>
        )}

        <form onSubmit={handleUploadDoc} className="flex flex-col gap-3 sm:flex-row sm:items-end">
          <div className="flex-1">
            <label htmlFor="doc_type" className="block text-sm font-medium text-slate-700">
              Document Type
            </label>
            <select
              id="doc_type"
              value={docType}
              onChange={(e) => setDocType(e.target.value as DocumentType)}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            >
              {DOC_OPTIONS.map((opt) => (
                <option key={opt.value} value={opt.value}>
                  {opt.label}
                </option>
              ))}
            </select>
          </div>

          <div className="flex-1">
            <label htmlFor="doc_file" className="block text-sm font-medium text-slate-700">
              File
            </label>
            <input
              id="doc_file"
              type="file"
              accept=".jpg,.jpeg,.png,.webp,.pdf"
              onChange={(e) => setDocFile(e.target.files?.[0] || null)}
              className="mt-1 block w-full text-sm text-slate-600"
            />
          </div>

          <button
            type="submit"
            disabled={saving || !docFile}
            className="inline-flex items-center justify-center gap-1.5 rounded-lg border border-indigo-600 px-4 py-2 text-sm font-semibold text-indigo-600 hover:bg-indigo-50 disabled:opacity-50"
          >
            <Upload className="h-4 w-4" aria-hidden="true" />
            Upload
          </button>
        </form>

        {(profile.verification_status === "draft" || profile.verification_status === "rejected") && (
          <div className="pt-2">
            <button
              type="button"
              disabled={saving}
              onClick={handleSubmitVerification}
              className="rounded-lg bg-emerald-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-emerald-700 disabled:opacity-50"
            >
              Submit for Verification
            </button>
          </div>
        )}
      </div>
    </section>
  );
}
