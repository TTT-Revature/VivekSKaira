feedback = [ 
    (1, "Billing", "The app is great but the billing page is slow and confusing."), 
    (2, "Login",   "Login fails every morning. Very frustrating!!"), 
    (3, "Billing", "Excellent support, quick refund. Great experience."), 
    (4, "Search",  "Search results are slow, irrelevant and confusing."), 
    (5, "Login",   "OTP never arrives. Login is broken. Terrible."), 
    (6, "Search",  "Good search, fast results."), 
    (7, "Billing", "Charged twice. Refund is slow. Poor service."), 
] 
STOPWORDS = {"the", "is", "and", "but", "a", "an", "are", "of", "every", "very"} 
POSITIVE = {"great", "excellent", "quick", "good", "fast"} 
NEGATIVE = {"slow", "confusing", "fails", "frustrating", "broken", "terrible", "poor", "irrelevant", "twice"}


# Question 1
def tokenize(text):
    text = text.lower
    tokens = text.split
    tokenized_words = []
    for token in tokens:
        token = token.strip(".,?!;:")
        if token not in STOPWORDS:
            tokenized_words.append(token)

    return tokenized_words

# Question 2
from collections import Counter

content = []
for id, task, statement in feedback:
    tokens = tokenize(statement)
    for token in tokens:
        content.append(token)

WordCounts = Counter(content)
SortedWords = sorted(WordCounts.items(),key=lambda x: x[1],reverse=True)
for word, count in SortedWords[0:5]:
    print(word, "-", count)

# Question 3
scored_feedback = []
for id, task, comment in feedback:
    tokens = set(tokenize(comment))

    positive_words = len(tokens & POSITIVE)
    negative_words = len(tokens & NEGATIVE)
    score = positive_words - negative_words
    if score == 0:
        label = "Neutral"
    elif score > 0:
        label = "Positive"
    else:
        label = "Negative"

    scored_feedback.append((id, task, label, score))

print(scored_feedback)

#Question 5
sorted_scored_feedback = sorted(scored_feedback,key=lambda x: x[3])
for id, task, label, score in sorted_scored_feedback[0:3]:
    print(id, label, score)