import { apiClient } from "@/lib/api";
import type { UserProfile, UserRole } from "@/types";

export async function registerUser(payload: {
  name: string;
  email: string;
  phone: string;
  password: string;
  role: Extract<UserRole, "customer" | "provider">;
  business_name?: string;
}): Promise<{ message: string; user: UserProfile }> {
  const { data } = await apiClient.post("/auth/register", payload);
  return data;
}

export async function loginUser(payload: {
  email: string;
  password: string;
}): Promise<{ user: UserProfile }> {
  const { data } = await apiClient.post("/auth/login", payload);
  return data;
}

export async function logoutUser(): Promise<void> {
  await apiClient.post("/auth/logout");
}

export async function getProfile(): Promise<UserProfile> {
  const { data } = await apiClient.get("/auth/profile");
  return data;
}

export async function updateProfile(
  payload: Partial<Pick<UserProfile, "name" | "phone" | "default_address" | "photo">>
): Promise<UserProfile> {
  const { data } = await apiClient.patch("/auth/profile", payload);
  return data;
}

export async function verifyEmail(token: string): Promise<{ message: string }> {
  const { data } = await apiClient.post("/auth/email/verify", { token });
  return data;
}

export async function resendVerification(): Promise<{ message: string }> {
  const { data } = await apiClient.post("/auth/email/resend");
  return data;
}

export async function requestPasswordReset(email: string): Promise<{ message: string }> {
  const { data } = await apiClient.post("/auth/password/reset", { email });
  return data;
}

export async function confirmPasswordReset(
  token: string,
  new_password: string
): Promise<{ message: string }> {
  const { data } = await apiClient.post("/auth/password/reset/confirm", {
    token,
    new_password,
  });
  return data;
}
