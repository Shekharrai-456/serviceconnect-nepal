export type UserRole = "customer" | "provider" | "admin";

export type VerificationStatus =
  | "draft"
  | "pending"
  | "verified"
  | "rejected"
  | "suspended";

export type DocumentType =
  | "citizenship"
  | "national_id"
  | "passport"
  | "driving_licence"
  | "business_reg"
  | "pan";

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

export interface PaginatedResponse<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface UserProfile {
  id: number;
  name: string;
  email: string;
  phone: string;
  role: UserRole;
  email_verified: boolean;
  default_address: string;
  photo: string;
  verification_status: VerificationStatus | null;
  created_at: string;
}

export interface LocationItem {
  id: number;
  province: string;
  district: string;
  municipality: string;
  area: string;
}

export interface AvailabilityItem {
  id?: number;
  weekday: number;
  start_time: string;
  end_time: string;
}

export interface VerificationDocumentItem {
  id: number;
  type: DocumentType;
  private_file_ref: string;
  uploaded_at: string;
}

export interface ProviderMe {
  id: number;
  name: string;
  email: string;
  email_verified: boolean;
  phone: string;
  business_name: string;
  description: string;
  experience_years: number;
  photo: string;
  verification_status: VerificationStatus;
  rejection_reason: string;
  service_areas: LocationItem[];
  availabilities: AvailabilityItem[];
  verification_documents: VerificationDocumentItem[];
}

export interface AdminProviderItem {
  id: number;
  user_id: number;
  name: string;
  email: string;
  phone: string;
  business_name: string;
  description: string;
  experience_years: number;
  photo: string;
  verification_status: VerificationStatus;
  rejection_reason: string;
  service_areas: LocationItem[];
  availabilities: AvailabilityItem[];
  verification_documents: VerificationDocumentItem[];
  created_at: string;
}
