import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";
import type { PricingType } from "@/types";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatNprPrice(amount: number | string, pricingType: PricingType): string {
  const numeric = typeof amount === "string" ? parseFloat(amount) : amount;
  const formatted = new Intl.NumberFormat("en-NP", {
    minimumFractionDigits: 0,
    maximumFractionDigits: 2,
  }).format(Number.isNaN(numeric) ? 0 : numeric);

  const suffixMap: Record<PricingType, string> = {
    fixed: "Fixed",
    hourly: "/ hr",
    starting_from: "Starting from",
  };

  if (pricingType === "starting_from") {
    return `Starting from NPR ${formatted}`;
  }
  if (pricingType === "hourly") {
    return `NPR ${formatted} / hr`;
  }
  return `NPR ${formatted} (${suffixMap[pricingType]})`;
}

export function formatKathmanduDate(isoString: string): string {
  return new Intl.DateTimeFormat("en-NP", {
    timeZone: "Asia/Kathmandu",
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(isoString));
}
