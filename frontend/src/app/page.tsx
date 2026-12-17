import Link from "next/link";
import { Search, ShieldCheck, Wrench } from "lucide-react";

const SEED_CATEGORIES = [
  "Electrical",
  "Plumbing",
  "Cleaning",
  "Photography",
  "Vehicle Repair",
  "Carpentry",
];

export default function HomePage() {
  return (
    <div className="mx-auto max-w-6xl px-4 py-10 space-y-12">
      <section className="rounded-2xl bg-indigo-600 px-6 py-12 text-white shadow-sm sm:px-10">
        <h1 className="max-w-2xl text-3xl font-bold tracking-tight sm:text-4xl">
          Find verified local service providers across Nepal
        </h1>
        <p className="mt-3 max-w-xl text-sm text-indigo-100 sm:text-base">
          Compare services and NPR pricing, request bookings in minutes, and track every step.
        </p>

        <div className="mt-6 flex flex-col gap-3 sm:flex-row sm:max-w-lg">
          <Link
            href="/services"
            className="inline-flex items-center justify-center gap-2 rounded-lg bg-white px-5 py-2.5 text-sm font-semibold text-indigo-600 hover:bg-indigo-50"
          >
            <Search className="h-4 w-4" aria-hidden="true" />
            Browse Services
          </Link>
          <Link
            href="/register"
            className="inline-flex items-center justify-center rounded-lg border border-indigo-300 px-5 py-2.5 text-sm font-semibold text-white hover:bg-indigo-500"
          >
            Become a Provider
          </Link>
        </div>
      </section>

      <section aria-labelledby="categories-heading">
        <div className="flex items-center justify-between">
          <h2 id="categories-heading" className="text-xl font-bold text-slate-900">
            Service Categories
          </h2>
          <Link href="/categories" className="text-sm font-medium text-indigo-600 hover:underline">
            View all
          </Link>
        </div>
        <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
          {SEED_CATEGORIES.map((category) => (
            <Link
              key={category}
              href={`/services?category=${encodeURIComponent(category)}`}
              className="flex flex-col items-center justify-center rounded-xl border border-slate-200 bg-white p-4 text-center text-sm font-medium text-slate-800 shadow-xs transition hover:border-indigo-300 hover:text-indigo-600"
            >
              <Wrench className="mb-2 h-5 w-5 text-indigo-600" aria-hidden="true" />
              <span>{category}</span>
            </Link>
          ))}
        </div>
      </section>

      <section className="rounded-xl border border-slate-200 bg-white p-6">
        <div className="flex items-start gap-3">
          <ShieldCheck className="mt-0.5 h-5 w-5 shrink-0 text-indigo-600" aria-hidden="true" />
          <div>
            <h2 className="text-base font-semibold text-slate-900">Identity-Verified Providers</h2>
            <p className="mt-1 text-sm text-slate-600">
              Providers submit official identification before publishing services. &ldquo;Verified&rdquo;
              means identity information was checked, not that work quality is guaranteed.
            </p>
          </div>
        </div>
      </section>
    </div>
  );
}
