from ocr_test import *
from ocr_halal import check_halal
from ocr_halal import staff_verification
from category_classifier import detect_category
from market_analysis1 import analyze_market
from langchain_core.runnables import RunnableLambda

#OCR AGENT
def ocr_agent(image_path):

    print("\n===== OCR AGENT =====")

    # STEP 1: OCR
    raw_text = extract_text(image_path)
    print("\nRAW OCR TEXT:\n")
    print(raw_text)

    # STEP 2: CLEAN OCR TEXT
    cleaned_text = clean_text(raw_text)

    # STEP 3: TRANSLATE
    translated_text = translate_text(cleaned_text)
    print("\nTRANSLATED OCR TEXT:\n")
    print(translated_text)

    # STEP 4: PREPROCESS INGREDIENTS
    processed_text = preprocess_ingredients(translated_text)

    print("\nCLEAN INGREDIENT TEXT:\n")
    print(processed_text)

    return processed_text

#HALAL AGENT
def halal_agent(processed_text):

    print("\n===== HALAL AGENT =====")

    #5. check halal status
    halal_status = check_halal(processed_text)

    return halal_status

#CATEGORY AGENT
def category_agent(processed_text):

    print("\n===== CATEGORY AGENT =====")

    #6. detect category
    detected_category = detect_category(processed_text)

    print("\nDETECTED CATEGORY:")
    print(detected_category)

    return detected_category

#MARKET ANALYSIS AGENT
def market_analysis_agent(detected_category):

    print("\n===== MARKET ANALYSIS AGENT =====")

    #7. analyze market
    analyze_market(detected_category)

#LANGCHAIN RUNNABLE AGENT
ocr_chain=RunnableLambda(ocr_agent)
halal_chain=RunnableLambda(halal_agent)
category_chain=RunnableLambda(category_agent)
market_chain=RunnableLambda(market_analysis_agent)

#MAIN AGENTIC PIPELINE
def agentic_pipeline(image_path):

    print("\n========== AGENTIC AI SYSTEM ==========")

    #OCR AGENT
    processed_text = ocr_chain.invoke(image_path)

    #HALAL AGENT
    halal_status = halal_chain.invoke(processed_text)

    if halal_status == "HALAL":

        print("\nProduct approved.")
        category = category_chain.invoke(processed_text)

        print("Proceeding to Market Analysis...")
        market_chain.invoke(category)

    elif halal_status == "DOUBTFUL":

        print("\nHuman intervention required.")
        print("Product contains doubtful ingredients.")

        user_choice = input(
            "\nType 'yes' to Get Verified: ").lower()

        if user_choice == "yes":

            verified_result = staff_verification()

            if verified_result == "HALAL":

                print("\nProduct approved.")
                category = category_chain.invoke(processed_text)

                print("Proceeding to Market Analysis...")
                market_chain.invoke(category)


            else:

                print("\nProduct rejected.")
                print("Non-halal ingredients detected.")
                print("Please modify ingredients.")
    else:

        print("\nProduct rejected.")
        print("Non-halal ingredients detected.")
        print("Please modify ingredients.")

#RUN PIPELINE
image_path = r"C:\Users\USER\OneDrive\Desktop\fyp thai halal ai\thai_ingredient_dataset\8850987101489.jpg"
agentic_pipeline(image_path)