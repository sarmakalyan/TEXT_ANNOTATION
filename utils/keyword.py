import math
import re
from collections import Counter


STOP_WORDS = {
    'i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves', 'you', 'your',
    'yours', 'yourself', 'yourselves', 'he', 'him', 'his', 'himself', 'she', 'her',
    'hers', 'herself', 'it', 'its', 'itself', 'they', 'them', 'their', 'theirs',
    'themselves', 'what', 'which', 'who', 'whom', 'this', 'that', 'these', 'those',
    'am', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had',
    'having', 'do', 'does', 'did', 'doing', 'a', 'an', 'the', 'and', 'but', 'if',
    'or', 'because', 'as', 'until', 'while', 'of', 'at', 'by', 'for', 'with',
    'about', 'against', 'between', 'into', 'through', 'during', 'before', 'after',
    'above', 'below', 'to', 'from', 'up', 'down', 'in', 'out', 'on', 'off', 'over',
    'under', 'again', 'further', 'then', 'once', 'here', 'there', 'when', 'where',
    'why', 'how', 'all', 'both', 'each', 'few', 'more', 'most', 'other', 'some',
    'such', 'no', 'nor', 'not', 'only', 'own', 'same', 'so', 'than', 'too', 'very',
    's', 't', 'can', 'will', 'just', 'don', 'should', 'now', 'd', 'll', 'm', 'o',
    're', 've', 'y', 'ain', 'aren', 'couldn', 'didn', 'doesn', 'hadn', 'hasn',
    'haven', 'isn', 'ma', 'mightn', 'mustn', 'needn', 'shan', 'shouldn', 'wasn',
    'weren', 'won', 'wouldn'
}


def extract_keywords(text, top_n=10):
    """Extract keywords using TF-IDF-like scoring."""
    words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
    words = [w for w in words if w not in STOP_WORDS and len(w) > 2]
    if not words:
        return []

    word_freq = Counter(words)
    total_words = len(words)

    scores = {}
    for word, freq in word_freq.items():
        tf = freq / total_words
        idf = math.log(total_words / freq) + 1
        scores[word] = tf * idf

    sorted_keywords = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return [{"keyword": kw, "score": round(score, 4), "frequency": word_freq[kw]} for kw, score in sorted_keywords[:top_n]]


def extract_named_entities(text):
    """Simple named entity extraction based on capitalization patterns."""
    sentences = re.split(r'[.!?]+', text)
    entities = {"PERSON": [], "LOCATION": [], "ORGANIZATION": []}
    location_words = {'city', 'country', 'state', 'street', 'avenue', 'road', 'mountain', 'river', 'ocean', 'sea', 'lake'}
    org_words = {'inc', 'llc', 'corp', 'company', 'university', 'college', 'institute', 'organization', 'association', 'bank'}

    for sentence in sentences:
        words = sentence.strip().split()
        for i, word in enumerate(words):
            clean = re.sub(r'[^a-zA-Z]', '', word)
            if clean and clean[0].isupper() and len(clean) > 1:
                next_word = words[i + 1].lower() if i + 1 < len(words) else ''
                if next_word in location_words:
                    entities["LOCATION"].append(clean)
                elif next_word in org_words:
                    entities["ORGANIZATION"].append(clean)
                elif clean[0].isupper() and not clean.isupper():
                    entities["PERSON"].append(clean)

    for key in entities:
        entities[key] = list(set(entities[key]))
    return entities


def highlight_keywords(text, keywords):
    """Highlight keywords in text with HTML tags."""
    highlighted = text
    for kw_info in keywords:
        kw = kw_info["keyword"]
        pattern = re.compile(r'\b(' + re.escape(kw) + r')\b', re.IGNORECASE)
        highlighted = pattern.sub(r'<mark class="keyword-highlight">\1</mark>', highlighted)
    return highlighted
