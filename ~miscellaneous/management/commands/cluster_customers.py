import pandas as pd
from pathlib import Path
from django.core.management.base import BaseCommand
from sklearn.cluster import KMeans

class Command(BaseCommand):
    help = "Cluster customers by total purchase value."

    def add_arguments(self, parser):
        parser.add_argument(
            "--infile",
            default="data_exports/sales_data.csv",
            help="Input CSV path (default: data_exports/sales_data.csv)",
        )
        parser.add_argument(
            "--outfile",
            default="data_exports/customer_clusters.csv",
            help="Output CSV path (default: data_exports/customer_clusters.csv)",
        )
        parser.add_argument(
            "--k",
            type=int,
            default=3,
            help="Number of clusters (default: 3)",
        )

    def handle(self, *args, **options):
        infile = Path(options["infile"])
        outfile = Path(options["outfile"])

        if not infile.exists():
            self.stdout.write(self.style.ERROR(f"Input file not found: {infile}"))
            self.stdout.write("Run: python manage.py export_sales_csv")
            return

        df = pd.read_csv(infile)

        # Transform: aggregate totals per customer
        grouped = (
            df.groupby(["customer_name"], dropna=False)["total_price"]
              .sum()
              .reset_index()
              .rename(columns={"total_price": "total_purchase"})
        )

        # Handle 'Walk-in' etc. as just another customer bucket
        if grouped.empty:
            self.stdout.write(self.style.WARNING("No data after grouping."))
            return

        # KMeans expects a 2D numeric array
        X = grouped[["total_purchase"]].values

        # Fit KMeans
        km = KMeans(n_clusters=options["k"], random_state=42, n_init="auto")
        grouped["cluster"] = km.fit_predict(X)

        # Save results
        outfile.parent.mkdir(parents=True, exist_ok=True)
        grouped.to_csv(outfile, index=False)

        self.stdout.write(self.style.SUCCESS(
            f"Clustered {len(grouped)} customers → {outfile} (k={options['k']})"
        ))
