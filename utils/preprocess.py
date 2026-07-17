import re
import string


def preprocess_text(text):
    """Clean and preprocess input text."""
    original_text = text
    cleaned = text.strip()
    cleaned = re.sub(r'\s+', ' ', cleaned)
    cleaned = re.sub(r'[^\w\s.,!?;:\'\"-]', '', cleaned)
    return {
        "original": original_text,
        "cleaned": cleaned,
        "length": len(cleaned),
        "word_count": len(cleaned.split()),
        "sentence_count": len(re.split(r'[.!?]+', cleaned)),
        "char_count_no_spaces": len(cleaned.replace(" ", "")),
    }


def tokenize_sentences(text):
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    return [s for s in sentences if s]


def tokenize_words(text):
    text_no_punct = text.translate(str.maketrans('', '', string.punctuation))
    return text_no_punct.split()


def get_pos_tags(words):
    """Simple POS tagger using basic rules."""
    determiners = {'the', 'a', 'an', 'this', 'that', 'these', 'those', 'my', 'your', 'his', 'her', 'its', 'our', 'their'}
    prepositions = {'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'from', 'about', 'into', 'through', 'during', 'before', 'after', 'above', 'below', 'between', 'under', 'over'}
    conjunctions = {'and', 'but', 'or', 'nor', 'for', 'yet', 'so', 'because', 'although', 'while', 'if', 'when', 'unless'}
    pronouns = {'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them', 'myself', 'yourself', 'himself', 'herself', 'itself', 'ourselves', 'themselves'}
    auxiliary = {'is', 'am', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'shall', 'can', 'must'}
    tagged = []
    for word in words:
        lower = word.lower()
        if lower in determiners:
            tagged.append((word, 'DT'))
        elif lower in prepositions:
            tagged.append((word, 'IN'))
        elif lower in conjunctions:
            tagged.append((word, 'CC'))
        elif lower in pronouns:
            tagged.append((word, 'PRP'))
        elif lower in auxiliary:
            tagged.append((word, 'MD'))
        elif word.istitle() and len(word) > 1:
            tagged.append((word, 'NNP'))
        elif word.endswith('ing'):
            tagged.append((word, 'VBG'))
        elif word.endswith('ed'):
            tagged.append((word, 'VBD'))
        elif word.endswith('ly'):
            tagged.append((word, 'RB'))
        elif word.endswith(('tion', 'sion', 'ment', 'ness', 'ity', 'ence', 'ance')):
            tagged.append((word, 'NN'))
        elif word.endswith(('ous', 'ive', 'ful', 'less', 'able', 'ible')):
            tagged.append((word, 'JJ'))
        elif word.endswith('s') and not word.endswith('ss') and len(word) > 2:
            tagged.append((word, 'NNS'))
        elif word.isdigit():
            tagged.append((word, 'CD'))
        else:
            tagged.append((word, 'NN'))
    return tagged
