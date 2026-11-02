#17. customer preference analysis
def analyze_customer_preferences(review_df, selected_category):
    print(f"\nCustomer Preference Analysis for {selected_category.upper()}:")

    from nltk.corpus import stopwords
    from nltk.tokenize import word_tokenize
    from nltk.tag import pos_tag
    from collections import Counter
    import nltk

    #download required nltk data
    nltk.download('punkt', quiet=True)
    nltk.download('averaged_perceptron_tagger', quiet=True)
    nltk.download('averaged_perceptron_tagger_eng', quiet=True)
    nltk.download('stopwords', quiet=True)
    stop_words = set(stopwords.words('english'))

    # Filter positive reviews 
    positive_reviews = review_df[
        (review_df['Category'] == selected_category) &
        (review_df['Sentiment'] == 'Positive')
    ]['Review Content']
    common_adjectives = []
    adjective_list = [] # Store only adjectives
    if not positive_reviews.empty:
        positive_text = ' '.join(positive_reviews.astype(str))
        words = word_tokenize(positive_text.lower())
        filtered_words = [word for word in words if word.isalpha() and word not in stop_words]

        # Perform POS tagging and filter for adjectives
        tagged_words = pos_tag(filtered_words)
        adjective_words = [word for word, tag in tagged_words if tag.startswith('JJ')]

        # Get the most common adjective words
        adjective_counter=Counter(adjective_words)
        common_adjectives = adjective_counter.most_common(5)
        adjective_list = [word for word, count in common_adjectives]

        #display
        for word, count in common_adjectives:
            print(f"- {word}")

    else:
        print("No positive reviews found")

    
    return adjective_list
