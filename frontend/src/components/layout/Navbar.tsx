import Link from "next/link";
import { ShieldCheck } from "lucide-react";

export function Navbar() {
  return (
    <header className="border-b border-slate-200 bg-white">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3">
        <Link
          href="/"
          className="flex items-center gap-2 text-lg font-bold tracking-tight text-indigo-600 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-600"
        >
          <ShieldCheck className="h-6 w-6" aria-hidden="true" />
          <span>ServiceConnect</span>
        </Link>

        <nav aria-label="Main navigation" className="flex items-center gap-3 text-sm font-medium text-slate-700">
          <Link href="/services" className="hover:text-indigo-600">
            Services
          </Link>
          <Link href="/categories" className="hidden sm:inline hover:text-indigo-600">
            Categories
          </Link>
          <Link
            href="/login"
            className="rounded-md px-3 py-1.5 text-slate-700 hover:bg-slate-100"
          >
            Log in
          </Link>
          <Link
            href="/register"
            className="rounded-md bg-indigo-600 px-3 py-1.5 text-white hover:bg-indigo-700"
          >
            Sign up
          </Link>
        </nav>
      </div>
    </header>
  );
}
