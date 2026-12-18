import { apiClient } from "@/lib/api";
import type {
  AdminProviderItem,
  AvailabilityItem,
  DocumentType,
  LocationItem,
  PaginatedResponse,
  ProviderMe,
  VerificationDocumentItem,
} from "@/types";

export async function getLocations(): Promise<LocationItem[]> {
  const { data } = await apiClient.get("/locations");
  return data;
}

export async function getProviderMe(): Promise<ProviderMe> {
  const { data } = await apiClient.get("/providers/me");
  return data;
}

export async function updateProviderMe(payload: {
  business_name?: string;
  description?: string;
  experience_years?: number;
  phone?: string;
  photo?: string;
  service_area_ids?: number[];
  availabilities?: AvailabilityItem[];
}): Promise<ProviderMe> {
  const { data } = await apiClient.patch("/providers/me", payload);
  return data;
}

export async function uploadVerificationDocument(
  type: DocumentType,
  file: File
): Promise<VerificationDocumentItem> {
  const form = new FormData();
  form.append("type", type);
  form.append("file", file);
  const { data } = await apiClient.post("/providers/me/documents", form, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return data;
}

export async function submitForVerification(): Promise<ProviderMe> {
  const { data } = await apiClient.post("/providers/me/submit");
  return data;
}

export async function getAdminProviders(
  status?: string
): Promise<PaginatedResponse<AdminProviderItem>> {
  const { data } = await apiClient.get("/admin/providers/", {
    params: status ? { status } : undefined,
  });
  return data;
}

export async function approveAdminProvider(id: number): Promise<AdminProviderItem> {
  const { data } = await apiClient.post(`/admin/providers/${id}/approve`);
  return data;
}

export async function rejectAdminProvider(
  id: number,
  reason: string
): Promise<AdminProviderItem> {
  const { data } = await apiClient.post(`/admin/providers/${id}/reject`, { reason });
  return data;
}

export async function suspendAdminProvider(id: number): Promise<{
  provider: AdminProviderItem;
  hidden_services: number;
  cancelled_pending_bookings: number;
  flagged_accepted_bookings: number;
}> {
  const { data } = await apiClient.post(`/admin/providers/${id}/suspend`);
  return data;
}
