from database.db_connection import (
    add_product,
    add_ingredient,
)
from ocr_test import *
from halal_svm import check_halal
from halal_svm import staff_verification
from category_svm import detect_category
from market_analysis1 import analyze_market
from langchain_core.runnables import RunnableLambda
# OLLAMA
from langchain_ollama import OllamaLLM
#LOAD LLM
llm = OllamaLLM(
    model="phi3"
)

#SHARED STATE MEMORY
state= {
    "processed_text": "",
    "halal_status": "", 
    "ingredient_results": [],
    "human_verification": "",
    "category": "", 
    "marketability": {}
}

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

    state["processed_text"] = processed_text

    return processed_text

#HALAL AGENT
def halal_agent(processed_text):

    print("\n===== HALAL AGENT =====")

    #5. check halal status
    halal_status, ingredient_results = check_halal(processed_text)
    state["halal_status"] = halal_status
    state["ingredient_results"] = ingredient_results

    return halal_status

def human_verification_agent():

    print("\n===== HUMAN VERIFICATION AGENT =====")
    print("\nEscalating case to Halal Compliance Officer...")
    print("Staff will verify the doubtful ingredient.")

    verified_result = staff_verification()

    state["human_verification"] = verified_result

    return verified_result
#CATEGORY AGENT
def category_agent(processed_text):

    print("\n===== CATEGORY AGENT =====")

    #6. detect category
    detected_category = detect_category(processed_text)
    state["category"] = detected_category
    print("\nDETECTED CATEGORY:")
    print(detected_category)

    return detected_category

#MARKET ANALYSIS AGENT
def market_analysis_agent(detected_category):

    print("\n===== MARKET ANALYSIS AGENT =====")

    #7. analyze market
    result=analyze_market(detected_category)
    state["marketability"] = result
    return result

#FINAL RECOMMENDATION AGENT
def llm_recommendation_agent():

    prompt = f"""
    You are a halal food market analyst AI.

    Analyze this product:

    Halal Status:
    {state['halal_status']}

    Product Category:
    {state['category']}

    Marketability Score:
    {state['marketability']['marketability_score']}

    Provide:
    1. Product risk assessment
    2. Market opportunity analysis
    3. Business recommendation
    4. Suggested market strategy
    5. Final suitability for Malaysian halal market

    Keep the response concise and professional, and make it in 20 words only.
    """

    try:
        response = llm.invoke(prompt)

    except Exception as e:
        print("\nLLM error:", e)
        print("Using fallback AI recommendation.")

        score = state["marketability"]["marketability_score"]
        category = state["category"]
        halal_status = state["halal_status"]

        response = f"""
        1. Product Risk Assessment:
        Low risk after halal verification. Product is approved for further market analysis.

        2. Market Opportunity Analysis:
        The product shows strong potential in the Malaysian market with a marketability score of {score:.2f}%.

        3. Business Recommendation:
        Proceed with market entry planning for the {category} category.

        4. Suggested Market Strategy:
        Promote halal compliance, product freshness, and consumer trust through suitable retail and online channels.

        5. Final Suitability:
        Suitable for the Malaysian halal market, subject to continuous halal compliance.
        """

    print("\n========== LLM AI RECOMMENDATION ==========")
    print(response)

    return response

# ==========================================
# LANGCHAIN RUNNABLE PIPELINE
# ==========================================

ocr_chain = RunnableLambda(
    lambda image_path: ocr_agent(image_path)
)

halal_chain = RunnableLambda(
    lambda processed_text: halal_agent(processed_text)
)

human_verification_chain = RunnableLambda(
    lambda _: human_verification_agent()
)
category_chain = RunnableLambda(
    lambda processed_text: category_agent(processed_text)
)

market_chain = RunnableLambda(
    lambda detected_category: market_analysis_agent(detected_category=detected_category)
)

llm_chain = RunnableLambda(
    lambda _: llm_recommendation_agent()
)

#MAIN COORDINATOR AGENT
def coordinator_agent(image_path):

    print("\n========== THAI PRODUCT AGENTIC AI SYSTEM ==========")

    #1. OCR Agent
    processed_text = ocr_chain.invoke(image_path)

    #2. Halal Agent
    halal_status = halal_chain.invoke(processed_text)
    final_status = halal_status

    #AGENT DECISION ROUTING
    if halal_status == "HALAL":
        final_status = "HALAL"
        print("\nProduct approved.")
        category=category_chain.invoke(processed_text) 
        market_chain.invoke(category) 
        llm_chain.invoke(None)

    elif halal_status == "DOUBTFUL":

        print("\nHuman intervention required.")
        print("Product contains doubtful ingredients.")

        user_choice = input(
            "\nType 'yes' to Get Verified: ").lower()

        if user_choice == "yes":

            verified_result = human_verification_chain.invoke(None)

            if verified_result == "HALAL":
                final_status = "HALAL"
                print("\nProduct approved.")
                category = category_chain.invoke(processed_text)
                market_chain.invoke(category)
                llm_chain.invoke(None)

            else:
                final_status = "NON-HALAL"
                print("\nProduct rejected.")
                print("Non-halal ingredients detected.")
                print("Please modify ingredients.")
    else:
        final_status = "NON-HALAL"
        print("\nProduct rejected.")
        print("Non-halal ingredients detected.")
        print("Please modify ingredients.")

    # save product into database
    product_id = add_product(
        1,                          # distributor id
        "Test Product1",             # product name
        "Unknown",                  # category belum detect lagi
        image_path,                 # image path
        processed_text,             # ingredients
        final_status                # halal result
    )

    #save ingredient results into database
    for item in state["ingredient_results"]:

        add_ingredient(
            product_id,
            item["ingredient"],
            item["status"],
            float(item["confidence"])
        )


image_path = r"C:\Users\USER\OneDrive\Desktop\fyp thai halal ai\dataset\thai_ingredient_dataset\DOUBTFUL\8850718822423.jpg" 
coordinator_agent(image_path)

