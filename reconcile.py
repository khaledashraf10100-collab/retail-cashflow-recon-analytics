from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def main() -> None:
    rng = np.random.default_rng(42)

    base_dir = Path(__file__).resolve().parent.parent
    data_dir = base_dir / "data"
    shots_dir = base_dir / "screenshots"
    data_dir.mkdir(parents=True, exist_ok=True)
    shots_dir.mkdir(parents=True, exist_ok=True)

    # 1. Generate synthetic AP/AR invoices (dummy data)
    n_inv = 120
    base_date = pd.Timestamp("2026-10-01")
    as_of_date = pd.Timestamp("2026-10-15")

    invoices = pd.DataFrame({
        "invoice_id": [f"INV-{1000 + i}" for i in range(n_inv)],
        "type": rng.choice(["AP", "AR"], size=n_inv, p=[0.65, 0.35]),
        "entity": rng.choice(
            ["Alfa Ltda", "Beta Distribuidora", "Gama Ind", "Cliente Kappa"],
            size=n_inv,
        ),
        "due_date": base_date + pd.to_timedelta(rng.integers(-30, 60, size=n_inv), unit="D"),
        "amount_brl": np.round(rng.uniform(400, 9500, size=n_inv), 2),
    })
    invoices["paid_flag"] = rng.choice([0, 1], size=n_inv, p=[0.35, 0.65])
    invoices["signed_amount"] = np.where(
        invoices["type"] == "AP", -invoices["amount_brl"], invoices["amount_brl"]
    )

    # Aging buckets for open items
    days_diff = (invoices["due_date"] - as_of_date).dt.days
    invoices["aging_bucket"] = np.select(
        [
            days_diff < 0,
            days_diff == 0,
            days_diff <= 30,
            days_diff <= 60,
            days_diff <= 90,
        ],
        ["Overdue", "Due Today", "1-30d", "31-60d", "61-90d"],
        default="90d+",
    )

    # 2. Generate synthetic bank statement & match within +/- 3 days
    bank = invoices.sample(frac=0.75, random_state=42)[
        ["invoice_id", "due_date", "signed_amount"]
    ].copy()
    bank["txn_date"] = bank["due_date"] + pd.to_timedelta(
        rng.integers(-3, 4, size=len(bank)), unit="D"
    )
    noise = np.where(rng.random(len(bank)) < 0.12, rng.normal(0, 45, size=len(bank)), 0.0)
    bank["bank_amount"] = np.round(bank["signed_amount"] + noise, 2)

    recon = invoices.merge(
        bank[["invoice_id", "txn_date", "bank_amount"]], on="invoice_id", how="left"
    )
    recon["diff"] = (recon["bank_amount"] - recon["signed_amount"]).round(2)
    recon["status"] = np.where(
        recon["bank_amount"].isna(),
        "Unmatched",
        np.where(recon["diff"].abs() <= 1.0, "Matched", "Amount Mismatch"),
    )

    # Save outputs
    invoices.to_csv(data_dir / "invoices_ap_ar.csv", index=False)
    bank.to_csv(data_dir / "bank_statement.csv", index=False)
    recon.to_csv(data_dir / "reconciliation_output.csv", index=False)

    # 3. Print quick KPI summary
    summary = {
        "total_ap_open_brl": round(
            invoices[(invoices["type"] == "AP") & (invoices["paid_flag"] == 0)]["amount_brl"].sum(),
            2,
        ),
        "total_ar_open_brl": round(
            invoices[(invoices["type"] == "AR") & (invoices["paid_flag"] == 0)]["amount_brl"].sum(),
            2,
        ),
        "recon_status_counts": recon["status"].value_counts().to_dict(),
    }
    print(summary)

    # 4. Chart 1: Open AP/AR Aging Buckets
    buckets = ["Overdue", "Due Today", "1-30d", "31-60d", "61-90d"]
    open_df = invoices[invoices["paid_flag"] == 0]
    ap_vals = [
        open_df[(open_df["type"] == "AP") & (open_df["aging_bucket"] == b)]["amount_brl"].sum()
        for b in buckets
    ]
    ar_vals = [
        open_df[(open_df["type"] == "AR") & (open_df["aging_bucket"] == b)]["amount_brl"].sum()
        for b in buckets
    ]

    fig, ax = plt.subplots(figsize=(8, 4.5))
    x = np.arange(len(buckets))
    w = 0.36
    ax.bar(x - w / 2, ap_vals, width=w, label="AP (Payables)")
    ax.bar(x + w / 2, ar_vals, width=w, label="AR (Receivables)")
    ax.set_xticks(x)
    ax.set_xticklabels(buckets)
    ax.set_ylabel("Amount (BRL - Demo)")
    ax.set_title("Open AP/AR Aging Buckets (Synthetic Demo Data)")
    ax.legend()
    plt.tight_layout()
    plt.savefig(shots_dir / "ap_ar_aging.png", dpi=200)
    plt.close()

    # 5. Chart 2: Bank Reconciliation Status
    status_order = ["Matched", "Amount Mismatch", "Unmatched"]
    status_counts = [int((recon["status"] == s).sum()) for s in status_order]

    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    ax.bar(status_order, status_counts)
    ax.set_ylabel("Invoices Count (Demo)")
    ax.set_title("Bank Reconciliation Status Summary")
    plt.tight_layout()
    plt.savefig(shots_dir / "recon_status.png", dpi=200)
    plt.close()


if __name__ == "__main__":
    main()