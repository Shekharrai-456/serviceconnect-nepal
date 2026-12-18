import axios from "axios";

export const apiClient = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000/api/v1",
  withCredentials: true,
  xsrfCookieName: "csrftoken",
  xsrfHeaderName: "X-CSRFToken",
  headers: {
    "Content-Type": "application/json",
  },
});

export function getApiErrorMessage(err: unknown, fallback = "Something went wrong."): string {
  if (axios.isAxiosError(err)) {
    const data = err.response?.data as
      | { error?: { message?: string; details?: Record<string, unknown> } }
      | undefined;
    if (data?.error?.details && typeof data.error.details === "object") {
      const firstKey = Object.keys(data.error.details)[0];
      const firstVal = firstKey ? data.error.details[firstKey] : null;
      if (Array.isArray(firstVal) && typeof firstVal[0] === "string") {
        return firstVal[0];
      }
      if (typeof firstVal === "string") {
        return firstVal;
      }
    }
    if (data?.error?.message) {
      return data.error.message;
    }
  }
  return fallback;
}
