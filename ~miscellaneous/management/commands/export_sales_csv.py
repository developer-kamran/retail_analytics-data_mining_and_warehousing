import csv
from pathlib import Path
from django.core.management.base import BaseCommand
from django.utils import timezone

from store.models import Sale

class Command(BaseCommand):
    help = "Export sales to CSV (denormalized for analytics)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--out",
            default="data_exports/sales_data.csv",
            help="Output CSV path (default: data_exports/sales_data.csv)",
        )

    def handle(self, *args, **options):
        out_path = Path(options["out"])
        out_path.parent.mkdir(parents=True, exist_ok=True)

        qs = (
            Sale.objects
            .select_related("product", "customer", "product__category")
            .order_by("date")
        )

        if not qs.exists():
            self.stdout.write(self.style.WARNING("No sales found."))
            return

        with out_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                "sale_id",
                "date_iso",
                "customer_name",
                "customer_email",
                "product_name",
                "category_name",
                "unit_price",
                "quantity",
                "total_price"
            ])

            for s in qs:
                writer.writerow([
                    s.id,
                    timezone.localtime(s.date).isoformat(),
                    (s.customer.name if s.customer else "Walk-in"),
                    (s.customer.email if s.customer else ""),
                    s.product.name,
                    s.product.category.name,
                    float(s.product.price),
                    s.quantity,
                    float(s.total_price),
                ])

        self.stdout.write(self.style.SUCCESS(f"Exported {qs.count()} rows → {out_path}"))
