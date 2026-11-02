"""Stage 4b: run market analysis alone (no DB / OCR / Ollama)."""
import pandas as pd
from market_analysis1 import analyze_market

p = pd.read_csv("dataset/product.csv", encoding="latin1")
r = pd.read_csv("dataset/review.csv")
print("\nproduct columns:", list(p.columns))
print("review columns :", list(r.columns))
print("product rows:", len(p), "| review rows:", len(r))
print("\nProduct 'Category Path' counts:\n", p["Category Path"].value_counts().head(10))
print("\nReview 'Category' counts:\n", r["Category"].value_counts().head(10))

print("\n===== RUNNING analyze_market(category='Snack') =====")
print("\nRESULT:", analyze_market("sugar, salt, wheat flour", category="Snack"))