import { WireframePage } from "@/components/wireframe/WireframePage";

export default function ServicesPage() {
  return (
    <WireframePage
      title="Browse & Search Services"
      role="Public"
      description="Search active services from verified providers."
      plannedItems={[
        "Keyword search on service title and provider name",
        "Filters: category, province, district, price range, minimum rating",
        "Sort by newest, price, or rating with pagination",
      ]}
    />
  );
}
