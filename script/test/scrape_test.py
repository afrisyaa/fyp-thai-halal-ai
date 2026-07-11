import requests
from bs4 import BeautifulSoup

url = "https://world.openfoodfacts.org/product/8851717905070"

headers = {
    "User-Agent": "Mozilla/5.0"
}

response = requests.get(url, headers=headers)

print("Status:", response.status_code)

soup = BeautifulSoup(response.text, "html.parser")
ingredient_imgs = []

imgs = soup.find_all("img")

print("Number of images found:", len(imgs))

for img in imgs:
    src = img.get("src")

    if src and "ingredients_th" in src:
        ingredient_imgs.append(src)
print (ingredient_imgs )

# for img in imgs[:15]:
#     src=img.get("src")
    
#     if src and "ingredients" in src:
#         print("Ingredient image found:")
#         print(src)
    