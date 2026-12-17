interface WireframePageProps {
  title: string;
  role: "Public" | "Customer" | "Provider" | "Admin";
  description: string;
  plannedItems?: string[];
}

export function WireframePage({
  title,
  role,
  description,
  plannedItems = [],
}: WireframePageProps) {
  return (
    <section className="mx-auto max-w-4xl px-4 py-8">
      <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <span className="inline-block rounded-full bg-indigo-50 px-2.5 py-0.5 text-xs font-medium text-indigo-700">
          {role} Route Wireframe
        </span>
        <h1 className="mt-2 text-2xl font-bold text-slate-900">{title}</h1>
        <p className="mt-2 text-sm text-slate-600">{description}</p>
        {plannedItems.length > 0 && (
          <ul className="mt-4 list-disc space-y-1 pl-5 text-sm text-slate-600">
            {plannedItems.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        )}
      </div>
    </section>
  );
}
