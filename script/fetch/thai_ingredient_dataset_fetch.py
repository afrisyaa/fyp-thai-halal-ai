import requests
from bs4 import BeautifulSoup
import os
import time

# ======================================================
# CREATE FOLDER
# ======================================================

os.makedirs("thai_packaged_ingredients", exist_ok=True)

# ======================================================
# OPENFOODFACTS API
# ======================================================

api_url = "https://world.openfoodfacts.org/api/v2/search"

params = {
    "countries_tags": "en:thailand",
    "page_size": 200,
    "fields": "code,product_name"
}

headers = {
    "User-Agent": "Mozilla/5.0"
}

# ======================================================
# RETRY API REQUEST
# ======================================================

for attempt in range(5):

    try:

        response = requests.get(
            api_url,
            params=params,
            headers=headers,
            timeout=20
        )

        print("API Status:", response.status_code)

        if response.status_code == 200:
            break

    except Exception as e:
        print("API Error:", e)

    print("Retrying API...")
    time.sleep(5)

# ======================================================
# STOP IF API FAILS
# ======================================================

if response.status_code != 200:
    print("API Failed")
    exit()

# ======================================================
# GET PRODUCT DATA
# ======================================================

data = response.json()

products = data.get("products", [])

print("Products Found:", len(products))

# ======================================================
# LOOP PRODUCTS
# ======================================================

download_count = 0

for product in products:

    try:

        barcode = product.get("code")
        product_name = product.get("product_name", "unknown")

        if not barcode:
            continue

        print("\n=================================")
        print("Product:", product_name)
        print("Barcode:", barcode)

        # ==================================================
        # PRODUCT PAGE URL
        # ==================================================

        product_url = f"https://world.openfoodfacts.org/product/{barcode}"

        # ==================================================
        # REQUEST PRODUCT PAGE
        # ==================================================

        page = requests.get(
            product_url,
            headers=headers,
            timeout=20
        )

        print("Page Status:", page.status_code)

        if page.status_code != 200:
            continue

        # ==================================================
        # PARSE HTML
        # ==================================================

        soup = BeautifulSoup(page.text, "html.parser")

        imgs = soup.find_all("img")

        ingredient_found = False

        # ==================================================
        # FIND THAI INGREDIENT IMAGE
        # ==================================================

        for img in imgs:

            src = img.get("src")

            if src and "ingredients_th" in src:

                ingredient_found = True

                # Convert relative URL to full URL
                if src.startswith("/"):
                    img_url = "https://world.openfoodfacts.org" + src
                else:
                    img_url = src

                print("Ingredient Image Found:")
                print(img_url)

                # ==============================================
                # DOWNLOAD IMAGE
                # ==============================================

                img_data = requests.get(
                    img_url,
                    headers=headers,
                    timeout=20
                ).content

                filename = (
                    f"thai_ingredient_dataset/{barcode}.jpg"
                )

                with open(filename, "wb") as f:
                    f.write(img_data)

                print("Downloaded:", filename)

                download_count += 1

                # only need one ingredient image
                break

        if not ingredient_found:
            print("No Thai ingredient image found.")

        # avoid spamming server
        time.sleep(2)

    except Exception as e:

        print("ERROR:", e)

        continue

# ======================================================
# FINAL RESULT
# ======================================================

print("\n=================================")
print("TOTAL IMAGES DOWNLOADED:", download_count)