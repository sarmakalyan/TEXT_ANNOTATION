import re
from utils.preprocess import tokenize_sentences, tokenize_words, get_pos_tags
from utils.keyword import extract_keywords, extract_named_entities
from utils.sentiment import analyze_sentiment, get_word_sentiments


def annotate_text(text):
    """Full annotation pipeline for the given text."""
    sentences = tokenize_sentences(text)
    words = tokenize_words(text)
    pos_tags = get_pos_tags(words)
    keywords = extract_keywords(text)
    entities = extract_named_entities(text)
    sentiment = analyze_sentiment(text)
    word_sentiments = get_word_sentiments(text)

    sentence_data = []
    for sent in sentences:
        sent_words = tokenize_words(sent)
        sent_sentiment = analyze_sentiment(sent)
        sentence_data.append({
            "text": sent,
            "word_count": len(sent_words),
            "sentiment": sent_sentiment["label"],
            "sentiment_score": sent_sentiment["score"],
        })

    pos_tag_distribution = {}
    for _, tag in pos_tags:
        pos_tag_distribution[tag] = pos_tag_distribution.get(tag, 0) + 1

    pos_tag_labels = {
        'NN': 'Noun (singular)', 'NNS': 'Noun (plural)', 'NNP': 'Proper Noun',
        'VB': 'Verb (base)', 'VBD': 'Verb (past)', 'VBG': 'Verb (gerund)',
        'VBN': 'Verb (past participle)', 'VBP': 'Verb (present)', 'VBZ': 'Verb (3rd person)',
        'JJ': 'Adjective', 'RB': 'Adverb', 'DT': 'Determiner',
        'IN': 'Preposition', 'CC': 'Conjunction', 'PRP': 'Pronoun',
        'MD': 'Modal', 'CD': 'Number'
    }

    pos_details = []
    for tag, count in sorted(pos_tag_distribution.items(), key=lambda x: x[1], reverse=True):
        pos_details.append({
            "tag": tag,
            "label": pos_tag_labels.get(tag, tag),
            "count": count,
            "percentage": round(count / len(pos_tags) * 100, 1) if pos_tags else 0
        })

    return {
        "original_text": text,
        "preprocessing": {
            "word_count": len(words),
            "sentence_count": len(sentences),
            "char_count": len(text),
            "char_count_no_spaces": len(text.replace(" ", "")),
        },
        "pos_tags": [{"word": w, "tag": t} for w, t in pos_tags],
        "pos_distribution": pos_details,
        "keywords": keywords,
        "entities": entities,
        "sentiment": sentiment,
        "word_sentiments": word_sentiments,
        "sentences": sentence_data,
        "highlighted_text": generate_highlighted_html(text, word_sentiments, keywords),
    }


def generate_highlighted_html(text, word_sentiments, keywords):
    """Generate HTML with sentiment and keyword highlighting."""
    keyword_set = {kw["keyword"].lower() for kw in keywords}

    result_parts = []
    for ws in word_sentiments:
        word = ws["word"]
        cleaned = re.sub(r'[^a-zA-Z]', '', word).lower()
        classes = []

        if ws["class"] == "pos":
            classes.append("sent-pos")
        elif ws["class"] == "neg":
            classes.append("sent-neg")
        else:
            classes.append("sent-neu")

        if cleaned in keyword_set:
            classes.append("kw-highlight")

        class_str = " ".join(classes)
        punct_before = ""
        punct_after = ""
        for ch in word:
            if ch.isalpha():
                break
            punct_before += ch
        for ch in reversed(word):
            if ch.isalpha():
                break
            punct_after = ch + punct_after

        core = re.sub(r'^[^a-zA-Z]+|[^a-zA-Z]+$', '', word)
        if core:
            if class_str:
                result_parts.append(f'{punct_before}<span class="{class_str}">{core}</span>{punct_after}')
            else:
                result_parts.append(word)
        else:
            result_parts.append(word)

    return " ".join(result_parts)
