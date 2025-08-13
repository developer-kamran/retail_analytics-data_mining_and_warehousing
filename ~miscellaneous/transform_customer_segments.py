import pandas as pd
from sklearn.cluster import KMeans
import matplotlib.pyplot as plt
from pathlib import Path

# Define directories
EXPORT_DIR = Path("data_export")
EXPORT_DIR.mkdir(parents=True, exist_ok=True)

# Paths
input_csv = EXPORT_DIR / "sales_data.csv"
output_csv = EXPORT_DIR / "customer_clusters.csv"
output_png = EXPORT_DIR / "customer_clusters.png"

# Load exported CSV
df = pd.read_csv(input_csv)

# Group by Customer
customer_totals = df.groupby('Customer')['Total'].sum().reset_index()
customer_totals.columns = ['Customer', 'TotalPurchase']

# Apply KMeans clustering
X = customer_totals[['TotalPurchase']]
kmeans = KMeans(n_clusters=3, random_state=0)
customer_totals['Cluster'] = kmeans.fit_predict(X)

# Save CSV
customer_totals.to_csv(output_csv, index=False)
print(f"✅ Saved customer cluster data to '{output_csv}'")

# Visualize and save PNG
plt.figure(figsize=(8, 5))
colors = ['red', 'green', 'blue']
for cluster in customer_totals['Cluster'].unique():
    grouped = customer_totals[customer_totals['Cluster'] == cluster]
    plt.scatter(grouped['Customer'], grouped['TotalPurchase'], 
                color=colors[cluster], label=f'Cluster {cluster}')

plt.xlabel('Customer')
plt.ylabel('Total Purchase')
plt.title('Customer Segmentation by Purchase Value')
plt.xticks(rotation=45)
plt.legend()
plt.tight_layout()
plt.savefig(output_png)
print(f"✅ Saved cluster plot to '{output_png}'")
