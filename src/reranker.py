import re

class Reranker:
    def __init__(self):
        # 🔹 basic stopwords (reduce noise)
        self.stopwords = {
            "the", "is", "are", "for", "and", "or", "of", "to", "in",
            "with", "by", "on", "a", "an", "from", "as", "at",
            "works", "purpose", "purposes", "requirements",
            "physical", "chemical"
        }

    def tokenize(self, text):
        words = re.findall(r"\b\w+\b", text.lower())
        return [w for w in words if w not in self.stopwords]

    def keyword_overlap(self, query_tokens, text_tokens):
        return len(set(query_tokens) & set(text_tokens))

    def phrase_match(self, query, text):
        return 1 if query.lower() in text.lower() else 0

    def rerank(self, query, candidates):
        query_tokens = self.tokenize(query)

        # 🔥 Important terms (longer words = strong signal)
        important_terms = [w for w in query_tokens if len(w) > 5]

        scored = []

        for doc in candidates:
            title = doc["title"]
            content = doc["content"][:400]  # 🔥 limit noise

            title_tokens = self.tokenize(title)
            content_tokens = self.tokenize(content)

            doc_tokens = set(title_tokens + content_tokens)

            # 🔹 Overlap scores
            title_overlap = self.keyword_overlap(query_tokens, title_tokens)
            content_overlap = self.keyword_overlap(query_tokens, content_tokens)

            # 🔹 Important term bonus
            important_overlap = len(set(important_terms) & doc_tokens)

            # 🔹 Phrase bonus
            phrase_bonus = self.phrase_match(query, title + " " + content)

            # 🔥 Domain consistency score
            domain_score = 0
            for word in query_tokens:
                if word in doc_tokens:
                    domain_score += 1

            # 🔴 Penalize weak domain matches
            if domain_score <= 1:
                domain_penalty = -3
            else:
                domain_penalty = 0

            # 🔹 Final score
            score = (
                (3 * title_overlap) +
                (1.5 * content_overlap) +
                (2 * important_overlap) +
                (3 * phrase_bonus) +
                (1.5 * domain_score) +
                domain_penalty
            )

            # 🔴 Strong penalty if nothing matches
            if title_overlap == 0 and content_overlap == 0:
                score -= 5

            scored.append((score, doc))

        scored.sort(key=lambda x: x[0], reverse=True)

        return [{"score": score, **doc} for score, doc in scored]
