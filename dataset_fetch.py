import requests
import time
import os


url= "https://world.openfoodfacts.org/api/v2/search"

params={
    "countries_tags": "en:thailand",
    "page_size": 20, #number of products per page (max 1000)
    "fields": "code,product_name,images"
}

headers = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "application/json"
}
#retry kalau error 503
for attempt in range(5):

#API request (only once)
    response= requests.get(url, params=params, headers=headers, timeout=20) #get info about params in url?
#check response status
    print("Status code:", response.status_code)

    if response.status_code == 200:
        break

    print("Retrying...")
    time.sleep(5)

# kalau masih fail
if response.status_code != 200:
    print("API error:", response.text[:300])
    exit()  

data = response.json()
os.makedirs("thai_ingredient_dataset", exist_ok=True) #create folder for images
count=0

#loop to download images
for p in data["products"]:
    images = p.get("images", {})

    if "ingredients_th" in images:
        print(
            p["code"],
            p["product_name"],
            "HAS THAI INGREDIENT IMAGE"
        )
        img_info = images["ingredients_th"]
        barcode = p["code"]
        imgid = img_info["imgid"]

        img_url = f"https://images.openfoodfacts.org/images/products/{barcode}/{imgid}.jpg"
        # if not img_url:
        #     continue

        print("Downloading:", img_url)
        img_data= requests.get(img_url).content
        filename= f"thai_ingredient_dataset/{barcode}.jpg"

        with open(filename, "wb") as f:
            f.write(img_data)

        count += 1

print("Products with Thai labels:", count)
# products= data.get("products",[]) #build products list
# print(products[0])

# for p in products:
#     try:
#         images = p.get("images", {})

#         # get ingredient image metadata
#         ing = images.get("ingredients_en")

#         if not ing:
#             continue

#        
#         
                
#         # build actual OpenFoodFacts image URL
#         
#         

#         
#         
#         
#             f.write(img_data)
                    
#         count+=1
        

#     except Exception as e:
#         print("Failed:", p.get("code"), e)

# print("Total images downloaded:", count)

