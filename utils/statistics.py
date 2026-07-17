def compute_statistics(annotation_result):
    """Compute summary statistics from annotation results."""
    pre = annotation_result["preprocessing"]
    sentiment = annotation_result["sentiment"]
    pos_tags = annotation_result["pos_distribution"]
    keywords = annotation_result["keywords"]
    sentences = annotation_result["sentences"]
    entities = annotation_result["entities"]

    avg_sentence_length = round(pre["word_count"] / pre["sentence_count"], 1) if pre["sentence_count"] > 0 else 0
    avg_word_length = round(pre["char_count_no_spaces"] / pre["word_count"], 1) if pre["word_count"] > 0 else 0

    sentiment_by_sentence = {"Positive": 0, "Negative": 0, "Neutral": 0}
    for s in sentences:
        sentiment_by_sentence[s["sentiment"]] = sentiment_by_sentence.get(s["sentiment"], 0) + 1

    total_entities = sum(len(v) for v in entities.values())

    return {
        "total_words": pre["word_count"],
        "total_sentences": pre["sentence_count"],
        "total_characters": pre["char_count"],
        "avg_sentence_length": avg_sentence_length,
        "avg_word_length": avg_word_length,
        "overall_sentiment": sentiment["label"],
        "sentiment_score": sentiment["score"],
        "positive_words_count": len(sentiment["positive_words"]),
        "negative_words_count": len(sentiment["negative_words"]),
        "sentiment_by_sentence": sentiment_by_sentence,
        "top_pos_tags": pos_tags[:5],
        "keywords_count": len(keywords),
        "entities_count": total_entities,
        "entities": entities,
    }
