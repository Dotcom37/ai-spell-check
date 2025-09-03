# import string
# import re
# import numpy as np
# from collections import Counter
# import streamlit as st

# # importing data
# def read_corpus(filename):
#     with open(filename, 'r', encoding='utf-8') as file:
#         lines = file.readlines()

#         words = []
#         for word in lines:
#             words += re.findall(r'\w+', word.lower())
#     return words

# # invoke this function
# corpus = read_corpus(r'big.txt')
# vocab = set(corpus)
# len(vocab)
# words_count = Counter(corpus)
# total_words_count = float(sum(words_count.values()))
# word_probabs = {word:words_count[word] / total_words_count for word in words_count.keys()}

# def split(word): # why
#     return [ (word[:i], word[i:])  for i in range(len(word) + 1)]
# def delete(word):
#     return [left + right[1:] for left,right in split(word) if right]
# def swap(word):
#     return [left + right[1] + right[0] + right[2:] for left,right in split(word) if len(right) > 1 ]
# def replace(word): # abcdef...z
#     return [left + center + right[1:] for left, right in split(word) if right for center in string.ascii_lowercase]
# def insert(word): # abcdef...z
#     return [left + center + right[1:] for left, right in split(word) for center in string.ascii_lowercase]

# def level_one_edits(word):
#     return set((delete(word) + swap(word) + replace(word) + insert(word)))
# def level_two_edits(word):
#     return set(e2  for e1 in level_one_edits(word) for e2 in level_one_edits(e1))

# def correct_spelling(word,vocab,word_probabs):
#     if word in vocab:
#         return f"{word} is already correctly spelled"
#     #getting all suggesions
#     suggestions = level_one_edits(word) or level_two_edits(word) or [word]
#     best_guesses = [w for w in suggestions if w in vocab]
#     if not best_guesses:
#         return f"Sorry, no suggestions found for {word}"
#     suggestions_with_probabs = [(w, word_probabs[w]) for w in best_guesses]
#     suggestions_with_probabs.sort(key=lambda x: x[1], reverse=True)
#     return f"Suggestions for {word}: " + ', '.join([f"{w} ({prob:.2%})" for w, prob in suggestions_with_probabs[:10]])

# # GUI or Web App
# st.title("AutoCorrect Misspelled Word Search Engine System")
# word = st.text_area('Search Here')

# if st.button('Check'):
#     result = correct_spelling(word,vocab,word_probabs)
#     st.write(result)

# import string
# import re
# import numpy as np
# from collections import Counter
# import streamlit as st

# # Load and process corpus
# def read_corpus(filename):
#     with open(filename, 'r', encoding='utf-8') as file:
#         text = file.read().lower()
#         words = re.findall(r'\w+', text)
#     return words

# # Build language model
# def build_language_model(corpus):
#     # Word frequencies
#     word_counts = Counter(corpus)
#     total_words = sum(word_counts.values())
#     word_probs = {word: count/total_words for word, count in word_counts.items()}
    
#     # Bigram frequencies for context
#     bigrams = [(corpus[i], corpus[i+1]) for i in range(len(corpus)-1)]
#     bigram_counts = Counter(bigrams)
    
#     return word_probs, bigram_counts, set(corpus)

# # Edit distance functions (same as before but optimized)
# def get_edits(word):
#     letters = string.ascii_lowercase
#     splits = [(word[:i], word[i:]) for i in range(len(word) + 1)]
    
#     deletes = [L + R[1:] for L, R in splits if R]
#     transposes = [L + R[1] + R[0] + R[2:] for L, R in splits if len(R) > 1]
#     replaces = [L + c + R[1:] for L, R in splits if R for c in letters]
#     inserts = [L + c + R for L, R in splits for c in letters]
    
#     return set(deletes + transposes + replaces + inserts)

# def get_edits2(word):
#     return set(e2 for e1 in get_edits(word) for e2 in get_edits(e1))

# # Context-aware correction function
# def correct_word_in_context(word, prev_word, next_word, vocab, word_probs, bigram_counts):
#     if word in vocab:
#         return word
    
#     # Get candidates
#     candidates = get_edits(word) & vocab
#     if not candidates:
#         candidates = get_edits2(word) & vocab
#     if not candidates:
#         return word
    
#     # Score candidates using word probability + context
#     best_word = word
#     best_score = 0
    
#     for candidate in candidates:
#         # Base word probability
#         word_score = word_probs.get(candidate, 1e-10)
        
#         # Context score (bigram probabilities)
#         context_score = 1.0
#         if prev_word:
#             prev_bigram_count = bigram_counts.get((prev_word, candidate), 0)
#             prev_total = sum(count for (w1, w2), count in bigram_counts.items() if w1 == prev_word)
#             if prev_total > 0:
#                 context_score *= (prev_bigram_count + 1) / (prev_total + len(vocab))
        
#         if next_word:
#             next_bigram_count = bigram_counts.get((candidate, next_word), 0)
#             next_total = sum(count for (w1, w2), count in bigram_counts.items() if w2 == next_word)
#             if next_total > 0:
#                 context_score *= (next_bigram_count + 1) / (next_total + len(vocab))
        
#         # Combine scores
#         total_score = word_score * context_score
        
#         if total_score > best_score:
#             best_score = total_score
#             best_word = candidate
    
#     return best_word

# def correct_sentence(sentence, vocab, word_probs, bigram_counts):
#     # Tokenize sentence while preserving punctuation
#     words = re.findall(r'\w+|[^\w\s]', sentence.lower())
#     corrected_words = []
    
#     for i, word in enumerate(words):
#         if re.match(r'\w+', word):  # Only correct actual words, not punctuation
#             # Get context
#             prev_word = words[i-1] if i > 0 and re.match(r'\w+', words[i-1]) else None
#             next_word = words[i+1] if i < len(words)-1 and re.match(r'\w+', words[i+1]) else None
            
#             # Correct the word
#             corrected_word = correct_word_in_context(word, prev_word, next_word, vocab, word_probs, bigram_counts)
#             corrected_words.append(corrected_word)
#         else:
#             corrected_words.append(word)
    
#     return ' '.join(corrected_words)

# # Initialize the model (you'll need to download a corpus file)
# @st.cache_data
# def load_model():
#     try:
#         # Try to load a corpus file - you can download 'big.txt' from norvig.com
#         corpus = read_corpus('big.txt')
#         word_probs, bigram_counts, vocab = build_language_model(corpus)
#         return word_probs, bigram_counts, vocab
#     except FileNotFoundError:
#         st.error("Please download 'big.txt' corpus file from http://norvig.com/big.txt")
#         return None, None, None

# # Streamlit UI
# st.title("📝 Sentence Autocorrect System")
# st.write("Enter a sentence with spelling errors and get it corrected!")

# # Load model
# word_probs, bigram_counts, vocab = load_model()

# if word_probs is not None:
#     # Text input
#     sentence = st.text_area(
#         "Enter your sentence:",
#         height=100,
#         placeholder="Type a sentence with spelling mistakes here..."
#     )
    
#     if st.button("Correct Sentence", type="primary"):
#         if sentence.strip():
#             with st.spinner("Correcting..."):
#                 corrected = correct_sentence(sentence, vocab, word_probs, bigram_counts)
            
#             st.subheader("Results:")
#             col1, col2 = st.columns(2)
            
#             with col1:
#                 st.write("**Original:**")
#                 st.info(sentence)
            
#             with col2:
#                 st.write("**Corrected:**")
#                 st.success(corrected)
            
#             # Show word-by-word comparison
#             original_words = sentence.lower().split()
#             corrected_words = corrected.split()
            
#             if len(original_words) == len(corrected_words):
#                 changes = []
#                 for orig, corr in zip(original_words, corrected_words):
#                     if orig != corr:
#                         changes.append(f"'{orig}' → '{corr}'")
                
#                 if changes:
#                     st.write("**Changes made:**")
#                     for change in changes:
#                         st.write(f"• {change}")
#                 else:
#                     st.write("✅ No corrections needed!")
#         else:
#             st.warning("Please enter a sentence to correct.")

#     # Example sentences
#     st.subheader("Try these examples:")
#     examples = [
#         "I havve a gret idee for tomorow",
#         "The quik brown fox jumps over the lasy dog",
#         "Ths is a vrey importnt mesage",
#         "I wnt to the stor yestrday",
#         "Plese hlp me wit ths problm"
#     ]
    
#     for example in examples:
#         if st.button(f"Try: {example}", key=example):
#             st.session_state.example_sentence = example
    
#     # Auto-fill example if clicked
#     if 'example_sentence' in st.session_state:
#         st.text_area("Auto-filled:", value=st.session_state.example_sentence, disabled=True)
#         if st.button("Correct This Example"):
#             corrected = correct_sentence(st.session_state.example_sentence, vocab, word_probs, bigram_counts)
#             st.write(f"**Original:** {st.session_state.example_sentence}")
#             st.write(f"**Corrected:** {corrected}")
# else:
#     st.info("""
#     To use this autocorrect system, please:
#     1. Download the corpus file from: http://norvig.com/big.txt
#     2. Save it as 'big.txt' in the same directory as this script
#     3. Refresh the page
#     """)

import string
import re
import numpy as np
from collections import Counter, defaultdict
import streamlit as st
import pickle
import os

# ML imports
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
import pandas as pd

class MLAutocorrect:
    def __init__(self):
        self.word_probs = {}
        self.bigram_counts = {}
        self.vocab = set()
        self.context_classifier = None
        self.tfidf_vectorizer = None
        self.semantic_vectors = {}
        self.context_patterns = defaultdict(list)
        
    def load_corpus(self, filename):
        """Load and process corpus"""
        try:
            with open(filename, 'r', encoding='utf-8') as file:
                text = file.read().lower()
                sentences = re.split(r'[.!?]+', text)
                words = re.findall(r'\w+', text)
                return words, sentences
        except FileNotFoundError:
            # Demo corpus with contextual examples
            demo_sentences = [
                "i was walking with my cat in the garden",
                "i love my cat very much she is cute",
                "the cat sat on the mat quietly",
                "my car is parked outside the house",
                "i drive my car to work every day",
                "the car engine makes loud noise",
                "i was going on a walk with my dog",
                "walking with pets is very enjoyable",
                "going on walks helps me relax",
                "i take long walks in the evening"
            ]
            text = '. '.join(demo_sentences)
            words = text.split()
            return words, demo_sentences
    
    def build_language_model(self, words, sentences):
        """Build statistical language model"""
        # Word probabilities
        word_counts = Counter(words)
        total_words = sum(word_counts.values())
        self.word_probs = {word: count/total_words for word, count in word_counts.items()}
        self.vocab = set(words)
        
        # Bigrams for context
        bigrams = [(words[i], words[i+1]) for i in range(len(words)-1)]
        self.bigram_counts = Counter(bigrams)
        
        # Build context patterns (word associations)
        for sentence in sentences:
            sentence_words = sentence.strip().split()
            for i, word in enumerate(sentence_words):
                context = sentence_words[max(0,i-3):i] + sentence_words[i+1:min(len(sentence_words),i+4)]
                self.context_patterns[word].extend(context)
    
    def build_semantic_model(self, sentences):
        """Build TF-IDF based semantic similarity model"""
        # Clean sentences
        clean_sentences = [s.strip() for s in sentences if s.strip()]
        
        if len(clean_sentences) < 2:
            return
        
        # Build TF-IDF vectors
        self.tfidf_vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
        try:
            tfidf_matrix = self.tfidf_vectorizer.fit_transform(clean_sentences)
            
            # Store sentence embeddings
            for i, sentence in enumerate(clean_sentences):
                words_in_sentence = sentence.split()
                for word in words_in_sentence:
                    if word not in self.semantic_vectors:
                        self.semantic_vectors[word] = []
                    self.semantic_vectors[word].append(tfidf_matrix[i].toarray().flatten())
        except:
            pass
    
    def build_context_classifier(self, words, sentences):
        """Build ML classifier for context prediction"""
        training_data = []
        labels = []
        
        # Create training data from sentences
        for sentence in sentences:
            sentence_words = sentence.strip().split()
            if len(sentence_words) < 3:
                continue
                
            for i in range(1, len(sentence_words)-1):
                target_word = sentence_words[i]
                if target_word in self.vocab:
                    # Context features: previous word, next word, sentence position
                    context_features = [
                        sentence_words[i-1] if i > 0 else '<START>',
                        sentence_words[i+1] if i < len(sentence_words)-1 else '<END>',
                        str(i / len(sentence_words))  # Relative position
                    ]
                    
                    # Convert to feature vector
                    feature_vector = self._encode_context_features(context_features)
                    training_data.append(feature_vector)
                    labels.append(target_word)
        
        if len(training_data) > 10:  # Minimum data for training
            X = np.array(training_data)
            y = np.array(labels)
            
            try:
                # Train context classifier
                self.context_classifier = LogisticRegression(max_iter=1000)
                self.context_classifier.fit(X, y)
            except:
                pass
    
    def _encode_context_features(self, context_features):
        """Simple feature encoding for ML model"""
        # Hash-based encoding for words
        feature_vector = []
        for feature in context_features[:2]:  # prev and next word
            if isinstance(feature, str):
                # Simple hash-based encoding
                feature_vector.append(hash(feature) % 10000)
            else:
                feature_vector.append(0)
        
        # Add position feature
        try:
            feature_vector.append(float(context_features[2]))
        except:
            feature_vector.append(0.5)
        
        return feature_vector
    
    def get_edit_distance_candidates(self, word):
        """Generate spelling correction candidates"""
        letters = string.ascii_lowercase
        splits = [(word[:i], word[i:]) for i in range(len(word) + 1)]
        
        deletes = [L + R[1:] for L, R in splits if R]
        transposes = [L + R[1] + R[0] + R[2:] for L, R in splits if len(R) > 1]
        replaces = [L + c + R[1:] for L, R in splits if R for c in letters]
        inserts = [L + c + R for L, R in splits for c in letters]
        
        candidates = set(deletes + transposes + replaces + inserts)
        return candidates & self.vocab
    
    def get_semantic_similarity(self, word1, word2):
        """Calculate semantic similarity using TF-IDF"""
        if not self.semantic_vectors or word1 not in self.semantic_vectors or word2 not in self.semantic_vectors:
            return 0.0
        
        try:
            # Get average vectors for both words
            vec1 = np.mean(self.semantic_vectors[word1], axis=0)
            vec2 = np.mean(self.semantic_vectors[word2], axis=0)
            
            # Calculate cosine similarity
            similarity = cosine_similarity([vec1], [vec2])[0][0]
            return similarity
        except:
            return 0.0
    
    def get_context_score(self, candidate, prev_word, next_word, sentence_context):
        """ML-based context scoring"""
        score = 0.0
        
        # 1. Traditional bigram probability
        if prev_word:
            bigram_count = self.bigram_counts.get((prev_word, candidate), 0)
            prev_total = sum(count for (w1, w2), count in self.bigram_counts.items() if w1 == prev_word)
            if prev_total > 0:
                score += (bigram_count + 1) / (prev_total + len(self.vocab))
        
        # 2. Context pattern matching
        if candidate in self.context_patterns:
            context_words = [prev_word, next_word] + sentence_context
            context_matches = sum(1 for word in context_words 
                                if word and word in self.context_patterns[candidate])
            score += context_matches * 0.1
        
        # 3. Semantic similarity with sentence context
        for context_word in sentence_context:
            if context_word and context_word != candidate:
                semantic_sim = self.get_semantic_similarity(candidate, context_word)
                score += semantic_sim * 0.2
        
        # 4. ML classifier prediction (if available)
        if self.context_classifier and prev_word and next_word:
            try:
                context_features = [prev_word, next_word, "0.5"]
                feature_vector = self._encode_context_features(context_features)
                
                # Get probability for this candidate
                probabilities = self.context_classifier.predict_proba([feature_vector])[0]
                classes = self.context_classifier.classes_
                
                if candidate in classes:
                    candidate_idx = list(classes).index(candidate)
                    score += probabilities[candidate_idx] * 2.0  # Higher weight for ML prediction
            except:
                pass
        
        return score
    
    def correct_word_with_ml(self, word, prev_word, next_word, sentence_words):
        """ML-enhanced word correction"""
        if word in self.vocab:
            return word, 1.0
        
        # Get spelling candidates
        candidates = self.get_edit_distance_candidates(word)
        
        if not candidates:
            # Try 2-edit distance
            candidates_2 = set()
            for candidate in self.get_edit_distance_candidates(word):
                candidates_2.update(self.get_edit_distance_candidates(candidate))
            candidates = candidates_2 & self.vocab
        
        if not candidates:
            return word, 0.0
        
        # Score each candidate
        best_word = word
        best_score = 0.0
        candidate_scores = []
        
        sentence_context = [w for w in sentence_words if w != word]
        
        for candidate in candidates:
            # Base word probability
            word_prob = self.word_probs.get(candidate, 1e-10)
            
            # Context score using ML
            context_score = self.get_context_score(candidate, prev_word, next_word, sentence_context)
            
            # Combined score
            total_score = word_prob * (1 + context_score)
            
            candidate_scores.append((candidate, total_score))
            
            if total_score > best_score:
                best_score = total_score
                best_word = candidate
        
        # Calculate confidence
        candidate_scores.sort(key=lambda x: x[1], reverse=True)
        confidence = candidate_scores[0][1] / sum(score for _, score in candidate_scores) if candidate_scores else 0.0
        
        return best_word, confidence
    
    def correct_sentence(self, sentence):
        """Correct entire sentence with ML enhancement"""
        words = re.findall(r'\w+', sentence.lower())
        original_tokens = re.findall(r'\w+|[^\w\s]', sentence)
        
        corrected_words = []
        corrections_made = []
        
        for i, token in enumerate(original_tokens):
            if re.match(r'\w+', token):  # Process only words
                word = token.lower()
                
                # Get context
                word_idx = sum(1 for t in original_tokens[:i] if re.match(r'\w+', t))
                prev_word = words[word_idx-1] if word_idx > 0 else None
                next_word = words[word_idx+1] if word_idx < len(words)-1 else None
                
                # Correct with ML
                corrected_word, confidence = self.correct_word_with_ml(
                    word, prev_word, next_word, words
                )
                
                if corrected_word != word:
                    corrections_made.append({
                        'original': word,
                        'corrected': corrected_word,
                        'confidence': confidence
                    })
                
                corrected_words.append(corrected_word)
            else:
                corrected_words.append(token)
        
        return ' '.join(corrected_words), corrections_made

# Streamlit App
st.title("🤖 ML-Enhanced Autocorrect System")
st.write("Uses Machine Learning for context-aware spelling correction!")

# Initialize and train the ML model
@st.cache_resource
def load_ml_model():
    model = MLAutocorrect()
    
    with st.spinner("Training ML models..."):
        words, sentences = model.load_corpus('big.txt')
        model.build_language_model(words, sentences)
        model.build_semantic_model(sentences)
        model.build_context_classifier(words, sentences)
    
    st.success("✅ ML models trained successfully!")
    return model

# Load the model
ml_corrector = load_ml_model()

# User interface
st.subheader("Enter your sentence:")
sentence = st.text_area(
    "Type here:",
    height=100,
    placeholder="e.g., 'I was going on a walk with my kar'"
)

if st.button("🔧 Correct with ML", type="primary"):
    if sentence.strip():
        with st.spinner("Applying ML correction..."):
            corrected, corrections = ml_corrector.correct_sentence(sentence)
        
        # Display results
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Original:**")
            st.info(sentence)
        
        with col2:
            st.write("**ML Corrected:**")
            st.success(corrected)
        
        # Show detailed corrections
        if corrections:
            st.subheader("🎯 ML Corrections Made:")
            for correction in corrections:
                confidence_color = "🟢" if correction['confidence'] > 0.7 else "🟡" if correction['confidence'] > 0.3 else "🔴"
                st.write(f"{confidence_color} **{correction['original']}** → **{correction['corrected']}** "
                        f"(confidence: {correction['confidence']:.2f})")
        else:
            st.write("✅ No corrections needed!")

# Example demonstration
st.subheader("🧪 Test Examples:")
test_examples = [
    "I was going on a walk with my kar",
    "The quik brown fox jumps over the lasy dok",
    "I love my kat very much she is cute",
    "My kar is parked outside the hous",
    "I was walkng with my pet in the garde"
]

for example in test_examples:
    if st.button(f"Test: {example}", key=f"test_{example}"):
        corrected, corrections = ml_corrector.correct_sentence(example)
        st.write(f"**Input:** {example}")
        st.write(f"**ML Output:** {corrected}")
        if corrections:
            changes = [f"'{c['original']}' → '{c['corrected']}'" for c in corrections]
            st.write(f"**Changes:** {', '.join(changes)}")

st.info("""
**ML Features Used:**
- 🧠 **Logistic Regression** for context classification
- 📊 **TF-IDF Vectorization** for semantic similarity
- 🎯 **Context Pattern Matching** for word associations
- 🔄 **Combined Scoring** using multiple ML signals
""")