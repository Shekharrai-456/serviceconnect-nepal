import { describe, expect, it } from "vitest";
import { formatNprPrice } from "./utils";

describe("formatNprPrice", () => {
  it("formats fixed, hourly, and starting_from NPR prices", () => {
    expect(formatNprPrice(1500, "fixed")).toBe("NPR 1,500 (Fixed)");
    expect(formatNprPrice("500", "hourly")).toBe("NPR 500 / hr");
    expect(formatNprPrice(2000, "starting_from")).toBe("Starting from NPR 2,000");
  });
});
