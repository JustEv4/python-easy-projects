def count_words(text):
    """Count words in a sentence."""
    words = text.split(" ")            # BUG 1: multiple spaces / tabs / newlines break this
    return len(words)


def capitalize_words(text):
    """Capitalize first letter of each word."""
    result = []
    for word in text.split():
        result.append(word[0].upper() + word[1:])
    return " ".join(result)            # BUG 2: empty string "" in split → word[0] IndexError
