#!/usr/bin/env python3
"""
MSME Cash-Flow & UPI Reconciler — Starter Script
Date: 2026-12-14

Demonstrates practical matching of UPI payments to invoices,
simple cash-flow forecasting, and GST estimation for Indian MSMEs.
Uses only the Python standard library.
"""

from datetime import datetime, timedelta
from collections import defaultdict
import json

# ---------------------------------------------------------------------------
# Sample data (in a real tool this would come from CSV, bank API, or OCR)
# ---------------------------------------------------------------------------
INVOICES = [
    {"id": "INV-001", "customer": "Sharma Traders", "amount": 45000, "taxable": 38135, "gst_rate": 0.18, "due_date": "2026-12-20", "status": "open"},
    {"id": "INV-002", "customer": "Patel Enterprises", "amount": 28500, "taxable": 24152, "gst_rate": 0.18, "due_date": "2026-12-28", "status": "open"},
    {"id": "INV-003", "customer": "Kumar & Sons", "amount": 62000, "taxable": 52542, "gst_rate": 0.18, "due_date": "2027-01-05", "status": "open"},
    {"id": "INV-004", "customer": "Reddy Distributors", "amount": 18000, "taxable": 15254, "gst_rate": 0.18, "due_date": "2026-12-18", "status": "open"},
]

UPI_TRANSACTIONS = [
    {"txn_id": "UPI-88421", "amount": 45000, "date": "2026-12-15", "note": "Sharma Traders INV001", "counterparty": "Sharma Traders"},
    {"txn_id": "UPI-88455", "amount": 18000, "date": "2026-12-16", "note": "Payment for invoice", "counterparty": "Reddy"},
    {"txn_id": "UPI-88502", "amount": 10000, "date": "2026-12-17", "note": "Advance", "counterparty": "Unknown"},
]

def reconcile(invoices, upis):
    """Simple rule-based reconciliation: exact amount + fuzzy name/note match."""
    matched = []
    unmatched_invoices = list(invoices)
    unmatched_upis = list(upis)

    for upi in list(unmatched_upis):
        for inv in list(unmatched_invoices):
            amount_match = abs(upi["amount"] - inv["amount"]) < 1
            name_match = (
                inv["customer"].lower() in upi["note"].lower()
                or inv["customer"].lower() in upi["counterparty"].lower()
                or any(word in upi["note"].lower() for word in inv["customer"].lower().split())
            )
            if amount_match and name_match:
                matched.append({"invoice": inv["id"], "upi": upi["txn_id"], "amount": inv["amount"]})
                unmatched_invoices.remove(inv)
                unmatched_upis.remove(upi)
                break

    return matched, unmatched_invoices, unmatched_upis

def forecast_cashflow(matched, unmatched_invoices, days=30):
    """Naive forecast: assume matched invoices are already received; open ones arrive on due date."""
    today = datetime(2026, 12, 14)
    horizon = today + timedelta(days=days)
    inflow = 0
    expected_inflows = []

    for m in matched:
        inflow += m["amount"]  # already received

    for inv in unmatched_invoices:
        due = datetime.strptime(inv["due_date"], "%Y-%m-%d")
        if due <= horizon:
            expected_inflows.append({"invoice": inv["id"], "amount": inv["amount"], "due": inv["due_date"]})
            inflow += inv["amount"]

    return inflow, expected_inflows

def estimate_gst(invoices):
    """Estimate GST liability on open taxable invoices."""
    total_gst = 0
    details = []
    for inv in invoices:
        gst = inv["taxable"] * inv["gst_rate"]
        total_gst += gst
        details.append({"invoice": inv["id"], "gst": round(gst, 2)})
    return round(total_gst, 2), details

def main():
    print("=" * 60)
    print("MSME Cash-Flow & UPI Reconciler  |  2026-12-14")
    print("=" * 60)

    matched, open_inv, open_upi = reconcile(INVOICES, UPI_TRANSACTIONS)

    print("\n✅ Matched Payments:")
    if matched:
        for m in matched:
            print(f"  {m['invoice']} ↔ {m['upi']}  →  ₹{m['amount']:,}")
    else:
        print("  None")

    print("\n⚠️  Unmatched Invoices (still open):")
    for inv in open_inv:
        print(f"  {inv['id']}  ₹{inv['amount']:,}  due {inv['due_date']}  ({inv['customer']})")

    print("\n⚠️  Unmatched UPI Transactions:")
    for upi in open_upi:
        print(f"  {upi['txn_id']}  ₹{upi['amount']:,}  {upi['note']}")

    # Forecasts
    cf30, _ = forecast_cashflow(matched, open_inv, 30)
    cf60, expected = forecast_cashflow(matched, open_inv, 60)

    print("\n📊 Cash-Flow Forecast:")
    print(f"  Expected inflows (next 30 days): ₹{cf30:,}")
    print(f"  Expected inflows (next 60 days): ₹{cf60:,}")

    # GST
    gst_total, gst_details = estimate_gst(INVOICES)
    print(f"\n💰 Estimated GST on current invoices: ₹{gst_total:,.0f}")
    for d in gst_details:
        print(f"    {d['invoice']}: ₹{d['gst']:,.0f}")

    # Simple working-capital gap (illustrative)
    assumed_opex = 35000  # monthly fixed costs example
    gap = max(0, assumed_opex - cf30)
    print(f"\n📈 Illustrative Working-Capital Gap (next 30d vs ₹35k opex): ₹{gap:,}")

    print("\n" + "=" * 60)
    print("Demo complete. Extend with real CSV imports, bank APIs, or LLM matching.")
    print("=" * 60)

if __name__ == "__main__":
    main()
