"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { LogOut, ShieldCheck } from "lucide-react";
import { useAuth } from "@/contexts/AuthContext";

export function Navbar() {
  const { user, loading, logout } = useAuth();
  const router = useRouter();

  const dashboardHref =
    user?.role === "admin"
      ? "/admin/providers"
      : user?.role === "provider"
        ? "/provider/profile"
        : "/customer/dashboard";

  async function handleLogout() {
    await logout();
    router.push("/login");
  }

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

          {loading ? null : user ? (
            <>
              <Link
                href={dashboardHref}
                className="rounded-md bg-indigo-50 px-3 py-1.5 text-indigo-700 hover:bg-indigo-100"
              >
                {user.name}
              </Link>
              <button
                type="button"
                onClick={handleLogout}
                className="inline-flex items-center gap-1 rounded-md px-2.5 py-1.5 text-slate-600 hover:bg-slate-100"
              >
                <LogOut className="h-4 w-4" aria-hidden="true" />
                <span className="hidden sm:inline">Log out</span>
              </button>
            </>
          ) : (
            <>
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
            </>
          )}
        </nav>
      </div>
    </header>
  );
}
