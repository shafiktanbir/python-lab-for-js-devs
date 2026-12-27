"""Project 1 (Upgraded): Batch CSV/Spreadsheet Automation Pipeline using pathlib & dataclasses."""

from __future__ import annotations

import csv
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class Transaction:
    tx_id: str
    product: str
    price: float
    corrected_price: float


def process_transactions_csv(
    input_csv: Path,
    output_csv: Path,
    discount_rate: float = 0.10,
) -> dict[str, float]:
    """Read raw transactions CSV, apply price correction, write report, return totals by product."""
    rows: list[Transaction] = []
    totals_by_product: defaultdict[str, float] = defaultdict(float)

    with input_csv.open(mode="r", encoding="utf-8", newline="") as f:
        for raw in csv.DictReader(f):
            price = float(raw["price"])
            corrected = round(price * (1.0 - discount_rate), 2)
            tx = Transaction(
                tx_id=raw["tx_id"],
                product=raw["product"].strip(),
                price=price,
                corrected_price=corrected,
            )
            rows.append(tx)
            totals_by_product[tx.product] = round(totals_by_product[tx.product] + corrected, 2)

    output_csv.parent.mkdir(parents=True, exist_ok=True)
    with output_csv.open(mode="w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["tx_id", "product", "price", "corrected_price"])
        writer.writeheader()
        for tx in rows:
            writer.writerow(
                {
                    "tx_id": tx.tx_id,
                    "product": tx.product,
                    "price": f"{tx.price:.2f}",
                    "corrected_price": f"{tx.corrected_price:.2f}",
                }
            )
    return dict(totals_by_product)


def demo() -> None:
    out_dir = Path(__file__).resolve().parent / "output"
    out_dir.mkdir(exist_ok=True)
    raw_file = out_dir / "transactions.csv"
    report_file = out_dir / "transactions_corrected.csv"

    raw_file.write_text(
        "tx_id,product,price\n"
        "T001,Mechanical Keyboard,120.00\n"
        "T002,USB-C Hub,45.00\n"
        "T003,Mechanical Keyboard,130.00\n",
        encoding="utf-8",
    )

    summary = process_transactions_csv(raw_file, report_file, discount_rate=0.10)
    print(f"Wrote corrected report to: {report_file.name}")
    print(f"Revenue summary (10% discount applied): {summary}")


if __name__ == "__main__":
    demo()
