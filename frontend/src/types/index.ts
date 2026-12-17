export type UserRole = "customer" | "provider" | "admin";

export type VerificationStatus =
  | "draft"
  | "pending"
  | "verified"
  | "rejected"
  | "suspended";

export type ServiceStatus =
  | "draft"
  | "active"
  | "paused"
  | "hidden"
  | "archived";

export type PricingType = "fixed" | "hourly" | "starting_from";

export type BookingStatus =
  | "pending"
  | "accepted"
  | "rejected"
  | "expired"
  | "cancelled"
  | "in_progress"
  | "completed";

export interface ApiErrorEnvelope {
  error: {
    code: number;
    message: string;
    details: Record<string, unknown>;
  };
}
