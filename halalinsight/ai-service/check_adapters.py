"""Stage 4a: run the REAL halal + category models through the workflow adapters.
No database, no OCR, no Ollama."""
from config import get_settings
from workflow import adapters
from workflow.status import aggregate_status

settings = get_settings()
classify = adapters.make_classifier(settings)
categorize = adapters.make_categorizer()

samples = ["sugar", "salt", "water", "palm oil", "wheat flour", "milk powder",
           "soy lecithin", "natural flavouring", "emulsifier", "gelatin",
           "pork fat", "INS 330", "E120", "INS 471"]

results = classify(samples)
print(f"\n{'INGREDIENT':24}{'STATUS':11}{'CONF%':>7}  SOURCE")
for r in results:
    print(f"{r['ingredient']:24}{r['status']:11}{r['confidence']:>7}  {r['source']}")

print("\nProduct status:", aggregate_status(results))
print("Category:", categorize("Thai chili chips", ", ".join(samples[:5])))