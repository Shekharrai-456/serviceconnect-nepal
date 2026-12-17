import { WireframePage } from "@/components/wireframe/WireframePage";

export default function AdminBookingsPage() {
  return (
    <WireframePage
      title="Bookings & Flagged Cancellations"
      role="Admin"
      description="Inspect bookings, late cancellations (<2h), and cancel accepted bookings with a reason."
    />
  );
}
