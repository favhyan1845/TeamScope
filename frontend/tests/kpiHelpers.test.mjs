import assert from "node:assert/strict";
import { describe, it } from "node:test";
import {
  computeBarWidth,
  formatPercent,
  formatTimestamp,
  getMaxValue,
} from "../src/features/dashboard/kpiHelpers.ts";

describe("kpiHelpers", () => {
  it("formats merge rates as clamped percentages", () => {
    assert.equal(formatPercent(0), "0%");
    assert.equal(formatPercent(0.754), "75%");
    assert.equal(formatPercent(1.4), "100%");
    assert.equal(formatPercent(-0.2), "0%");
    assert.equal(formatPercent(Number.NaN), "0%");
  });

  it("computes horizontal bar widths safely", () => {
    assert.equal(computeBarWidth(5, 10), 50);
    assert.equal(computeBarWidth(15, 10), 100);
    assert.equal(computeBarWidth(0, 10), 0);
    assert.equal(computeBarWidth(5, 0), 0);
  });

  it("gets max metric value across arrays", () => {
    assert.equal(getMaxValue([]), 0);
    assert.equal(getMaxValue([2, 18, 7]), 18);
    assert.equal(getMaxValue([-3, -1]), 0);
  });

  it("formats timestamps and handles null or invalid strings", () => {
    assert.equal(formatTimestamp(null), "Sin sincronizar");
    assert.equal(formatTimestamp("no-es-fecha"), "Fecha inválida");
    assert.ok(formatTimestamp("2026-05-01T12:00:00Z").length > 5);
  });
});
