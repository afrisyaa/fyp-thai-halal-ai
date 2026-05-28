from ocr_test import *
from ocr_halal import check_halal
from ocr_halal import staff_verification
from category_classifier import detect_category
from market_analysis1 import analyze_market
from langchain_core.runnables import RunnableLambda
# from langchain.agents import Tool
# from langchain.agents import initialize_agent 
# from langchain.agents import AgentType 
# from langchain_community.llms.fake import FakeListLLM

#SHARED STATE MEMORY
state= {
    "processed_text": "",
    "halal_status": "", 
    "human_verification": "",
    "category": "", 
    "marketability": ""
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
    halal_status = check_halal(processed_text)
    state["halal_status"] = halal_status

    return halal_status

def human_verification_agent():
    print("\n===== HUMAN VERIFICATION AGENT =====")

    print(
            "\nProduct contains doubtful ingredients."
        )
    user_choice = input(
        "\nType 'yes' to Get Verified: ").lower()

    if user_choice == "yes":

        verified_result = staff_verification()
        state["human_verification"] = verified_result

        return verified_result

    else:

        print("\nNo verification performed.")
        state["human_verification"] = "NO_VERIFICATION"
        return "NO_VERIFICATION"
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
def recommendation_agent():
    
    print("\n========== FINAL AI RECOMMENDATION ==========") 
    print(f"Halal Status: {state['halal_status']}") 
    print(f"Category: {state['category']}") 
    print(
    f"Marketability Score: "
    f"{state['marketability']['marketability_score']:.2f}%"
)
    if state["halal_status"] == "HALAL": 
        print("\nAI Recommendation:") 
        print("Product suitable for Malaysian halal market.") 
    else: 
        print("\nAI Recommendation:") 
        print("Product requires reformulation.")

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

recommendation_chain = RunnableLambda(
    lambda _: recommendation_agent()
)

#MAIN COORDINATOR AGENT
def coordinator_agent(image_path):

    print("\n========== THAI PRODUCT AGENTIC AI SYSTEM ==========")

    #1. OCR Agent
    processed_text = ocr_chain.invoke(image_path)

    #2. Halal Agent
    halal_status = halal_chain.invoke(processed_text)

    # AGENT DECISION ROUTING
    if halal_status == "HALAL":

        print("\nProduct approved.")
        category=category_chain.invoke(processed_text) 
        market_chain.invoke(category) 
        recommendation_chain.invoke(None)

    elif halal_status == "DOUBTFUL":

        print("\nHuman intervention required.")
        print("Product contains doubtful ingredients.")

        user_choice = input(
            "\nType 'yes' to Get Verified: ").lower()

        if user_choice == "yes":

            verified_result = human_verification_chain.invoke()

            if verified_result == "HALAL":

                print("\nProduct approved.")
                category = category_chain.invoke(processed_text)
                market_chain.invoke(category)
                recommendation_chain.invoke(None)

            else:

                print("\nProduct rejected.")
                print("Non-halal ingredients detected.")
            print("Please modify ingredients.")
    else:

        print("\nProduct rejected.")
        print("Non-halal ingredients detected.")
        print("Please modify ingredients.")

# #LANGCHAIN TOOLS
# tools=[
#     Tool(
#         name="OCR Agent",
#         func=ocr_agent,
#         description="Extract and preprocess ingredient text from product image."
#     ),
#     Tool(
#         name="Halal Agent",
#         func=halal_agent,
#         description="Determine halal status of the product based on ingredients."
#     ),
#     Tool(
#         name="Category Agent",
#         func=category_agent,
#         description="Classify the product into a category based on ingredients."
#     ),
#     Tool(
#         name="Market Analysis Agent",
#         func=market_analysis_agent,
#         description="Analyze marketability of the product based on category."
#     ),
#     Tool(
#         name="Recommendation Agent",
#         func=recommendation_agent,
#         description="Provide final recommendation based on halal status, category, and market analysis."
#     )
# ]

# #DUMMY LLM 
# llm = FakeListLLM( 
#     responses=["Agentic AI pipeline executed"] )

# #LANGCHAIN AGENT 
# agent = initialize_agent( 
#     tools=tools, 
#     llm=llm, 
#     agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION, 
#     verbose=True
#     )

#RUN SYSTEM
image_path = r"C:\Users\USER\OneDrive\Desktop\fyp thai halal ai\thai_ingredient_dataset\8850987101489.jpg" 
coordinator_agent(image_path)

# #LANGCHAIN EXECUTION
# print("\n========== LANGCHAIN AGENT ==========")

# response = agent.run(
#     "Run full halal and market analysis pipeline."
# )

# print("\nLangChain Response:")
# print(response)