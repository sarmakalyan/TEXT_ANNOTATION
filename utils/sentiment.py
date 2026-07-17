POSITIVE_WORDS = {
    'good', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic', 'awesome',
    'brilliant', 'outstanding', 'superb', 'perfect', 'love', 'happy', 'joy',
    'beautiful', 'best', 'better', 'nice', 'pleasant', 'delightful', 'magnificent',
    'remarkable', 'impressive', 'splendid', 'terrific', 'fabulous', 'marvelous',
    'glad', 'pleased', 'thrilled', 'excited', 'grateful', 'thankful', 'proud',
    'confident', 'hopeful', 'optimistic', 'cheerful', 'bright', 'success',
    'victory', 'triumph', 'win', 'winning', 'achieve', 'accomplish', 'benefit',
    'positive', 'enjoy', 'fun', 'entertaining', 'inspiring', 'encourage',
    'friendly', 'kind', 'generous', 'gentle', 'caring', 'loving', 'tender',
    'warm', 'comfort', 'safe', 'secure', 'peaceful', 'calm', 'serene', 'relax',
    'satisfy', 'gratify', 'rewarding', 'fulfilling', 'meaningful', 'valuable',
    ' worthy', 'noble', 'honest', 'loyal', 'trust', 'faith', 'believe',
    'strong', 'powerful', 'capable', 'talented', 'gifted', 'intelligent', 'smart',
    'clever', 'wise', 'creative', 'innovative', 'original', 'unique', 'special'
}

NEGATIVE_WORDS = {
    'bad', 'terrible', 'horrible', 'awful', 'dreadful', 'poor', 'worst', 'worse',
    'ugly', 'disgusting', 'nasty', 'hate', 'angry', 'sad', 'unhappy', 'miserable',
    'depressed', 'anxious', 'worried', 'afraid', 'scared', 'fear', 'terror',
    'horror', 'pain', 'suffer', 'hurt', 'damage', 'destroy', 'ruin', 'fail',
    'failure', 'lose', 'loss', 'lost', 'disappoint', 'frustrate', 'annoy',
    'irritate', 'boring', 'bored', 'dull', 'tired', 'exhausted', 'weak',
    'pathetic', 'useless', 'worthless', 'stupid', 'fool', 'foolish', 'silly',
    'cruel', 'mean', 'harsh', 'rough', 'violent', 'danger', 'dangerous', 'threat',
    'risk', 'problem', 'trouble', 'difficult', 'hard', 'struggle', 'fight',
    'war', 'conflict', 'crisis', 'disaster', 'catastrophe', 'tragic', 'death',
    'dead', 'die', 'murder', 'kill', 'suicide', 'poverty', 'homeless',
    'sick', 'ill', 'disease', 'infection', 'virus', 'pain', 'ache', 'hurt',
    'regret', 'guilt', 'shame', 'blame', 'cheat', 'lie', 'deceit', 'betray',
    'corrupt', 'evil', 'wicked', 'sin', 'wrong', 'badly', 'poorly', 'worse'
}

INTENSIFIERS = {
    'very', 'extremely', 'incredibly', 'absolutely', 'totally', 'completely',
    'utterly', 'highly', 'deeply', 'strongly', 'truly', 'really', 'quite',
    'rather', 'pretty', 'fairly', 'remarkably', 'exceptionally', 'enormously'
}

NEGATORS = {
    'not', "n't", 'no', 'never', 'neither', 'nobody', 'nothing',
    'nowhere', 'nor', 'hardly', 'barely', 'scarcely', 'without'
}


def analyze_sentiment(text):
    """Analyze sentiment of the given text."""
    words = text.lower().split()
    clean_words = []
    for w in words:
        cleaned = ''.join(c for c in w if c.isalpha())
        if cleaned:
            clean_words.append(cleaned)

    pos_count = 0
    neg_count = 0
    pos_words_found = []
    neg_words_found = []

    for i, word in enumerate(clean_words):
        has_negator = False
        for j in range(max(0, i - 3), i):
            if clean_words[j] in NEGATORS or clean_words[j] in {"not", "no", "never", "none"}:
                has_negator = True
                break

        has_intensifier = False
        for j in range(max(0, i - 2), i):
            if clean_words[j] in INTENSIFIERS:
                has_intensifier = True
                break

        multiplier = 1.5 if has_intensifier else 1.0

        if word in POSITIVE_WORDS:
            if has_negator:
                neg_count += multiplier
                neg_words_found.append(f"not {word}")
            else:
                pos_count += multiplier
                pos_words_found.append(word)
        elif word in NEGATIVE_WORDS:
            if has_negator:
                pos_count += multiplier * 0.5
                pos_words_found.append(f"not {word}")
            else:
                neg_count += multiplier
                neg_words_found.append(word)

    total = pos_count + neg_count
    if total == 0:
        score = 0.0
        label = "Neutral"
    else:
        score = (pos_count - neg_count) / total
        if score > 0.2:
            label = "Positive"
        elif score < -0.2:
            label = "Negative"
        else:
            label = "Neutral"

    return {
        "label": label,
        "score": round(score, 3),
        "positive_count": pos_count,
        "negative_count": neg_count,
        "positive_words": list(set(pos_words_found)),
        "negative_words": list(set(neg_words_found)),
    }


def get_word_sentiments(text):
    """Return per-word sentiment annotation."""
    words = text.split()
    annotated = []
    for w in words:
        cleaned = ''.join(c for c in w if c.isalpha()).lower()
        if cleaned in POSITIVE_WORDS:
            annotated.append({"word": w, "sentiment": "positive", "class": "pos"})
        elif cleaned in NEGATIVE_WORDS:
            annotated.append({"word": w, "sentiment": "negative", "class": "neg"})
        else:
            annotated.append({"word": w, "sentiment": "neutral", "class": "neu"})
    return annotated
