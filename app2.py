import string
import re
import numpy as np
from collections import Counter
import streamlit as st
import math # Import math for log functions

# --- Configuration for Scoring (New) ---
# You can tune these weights
UNIGRAM_WEIGHT = 0.4 # How much the individual word's frequency contributes
BIGRAM_WEIGHT = 0.6  # How much the context (bigrams) contributes
# Note: UNIGRAM_WEIGHT + BIGRAM_WEIGHT doesn't strictly have to be 1,
# but it helps in conceptualizing their relative importance.

# Smoothing constant for bigrams.
# A smaller value (e.g., 1 or a small integer) makes smoothing less aggressive
# compared to len(vocab), allowing more influence from actual bigram counts.
BIGRAM_SMOOTHING_ALPHA = 1 
# --- End Configuration ---

# Load and process corpus
def read_corpus(filename):
    with open(filename, 'r', encoding='utf-8') as file:
        text = file.read().lower()
        words = re.findall(r'\w+', text)
    return words

# Build language model
def build_language_model(corpus):
    # Word frequencies
    word_counts = Counter(corpus)
    total_words = sum(word_counts.values())
    word_probs = {word: count/total_words for word, count in word_counts.items()}
    
    # Bigram frequencies for context
    bigrams = [(corpus[i], corpus[i+1]) for i in range(len(corpus)-1)]
    bigram_counts = Counter(bigrams)
    
    # Pre-calculate counts for denominators in bigram probabilities
    # This helps in efficient calculation of P(word2 | word1)
    first_word_counts = Counter(w1 for w1, w2 in bigrams)
    
    return word_probs, bigram_counts, first_word_counts, set(corpus) # Return first_word_counts too

# Edit distance functions (same as before but optimized)
def get_edits(word):
    letters = string.ascii_lowercase
    splits = [(word[:i], word[i:]) for i in range(len(word) + 1)]
    
    deletes = [L + R[1:] for L, R in splits if R]
    transposes = [L + R[1] + R[0] + R[2:] for L, R in splits if len(R) > 1]
    replaces = [L + c + R[1:] for L, R in splits if R for c in letters]
    inserts = [L + c + R for L, R in splits for c in letters]
    
    return set(deletes + transposes + replaces + inserts)

def get_edits2(word):
    return set(e2 for e1 in get_edits(word) for e2 in get_edits(e1))

# Context-aware correction function - SIGNIFICANTLY MODIFIED
def correct_word_in_context(word, prev_word, next_word, vocab, word_probs, bigram_counts, first_word_counts):
    if word in vocab:
        return word
    
    # Get candidates
    candidates = get_edits(word) & vocab
    if not candidates:
        candidates = get_edits2(word) & vocab
    if not candidates:
        return word # Return original word if no candidates found
    
    best_word = word
    best_log_score = -float('inf') # Initialize with negative infinity for log scores
    
    # Get vocab size for smoothing
    vocab_size = len(vocab)
    
    for candidate in candidates:
        # 1. Base word probability (Unigram)
        # Use a small value for unseen words to prevent log(0) errors
        log_word_prob = math.log(word_probs.get(candidate, 1e-10))
        
        # 2. Context score (Bigram probabilities)
        log_context_prob = 0.0
        
        # P(candidate | prev_word)
        if prev_word:
            # Total count of bigrams starting with prev_word
            prev_total_count = first_word_counts.get(prev_word, 0)
            
            # Count of the specific bigram (prev_word, candidate)
            prev_bigram_specific_count = bigram_counts.get((prev_word, candidate), 0)
            
            # Apply smoothing to bigram probability
            prev_bigram_prob = (prev_bigram_specific_count + BIGRAM_SMOOTHING_ALPHA) / \
                               (prev_total_count + BIGRAM_SMOOTHING_ALPHA * vocab_size)
            log_context_prob += math.log(prev_bigram_prob)
        
        # P(next_word | candidate) - This is a slightly different bigram.
        # We need to calculate P(next_word | candidate) which means candidate as the first word
        # This is trickier if 'next_word' is the actual next word in the sentence.
        # For simplicity and given time, we'll keep the original approach: P(candidate, next_word)
        # A more robust approach would be P(candidate | prev_word) * P(next_word | candidate)
        # For now, let's stick to the previous 'next_word' influence, but improve its calculation.
        
        if next_word:
            # We need to calculate P(next_word | candidate) for proper language model.
            # This means: count(candidate, next_word) / count(candidate)
            
            # Total count of bigrams starting with candidate
            candidate_total_count = first_word_counts.get(candidate, 0)
            
            # Count of the specific bigram (candidate, next_word)
            next_bigram_specific_count = bigram_counts.get((candidate, next_word), 0)
            
            # Apply smoothing
            next_bigram_prob = (next_bigram_specific_count + BIGRAM_SMOOTHING_ALPHA) / \
                               (candidate_total_count + BIGRAM_SMOOTHING_ALPHA * vocab_size)
            log_context_prob += math.log(next_bigram_prob)

        # Combine scores using weighted sum of log probabilities
        # This gives a better balance than simple multiplication for probabilities
        total_log_score = (UNIGRAM_WEIGHT * log_word_prob) + (BIGRAM_WEIGHT * log_context_prob)
        
        if total_log_score > best_log_score:
            best_log_score = total_log_score
            best_word = candidate
    
    return best_word

# Modified correct_sentence to handle punctuation better
def correct_sentence(sentence, vocab, word_probs, bigram_counts, first_word_counts):
    # Tokenize sentence while preserving punctuation
    # Use a more sophisticated regex to keep punctuation attached to words if possible,
    # but for simplicity, we'll keep the current word/punctuation split and fix rejoining.
    words_and_punctuation = re.findall(r'\b\w+\b|[^\w\s]', sentence.lower())
    
    corrected_tokens = []
    
    for i, token in enumerate(words_and_punctuation):
        if re.match(r'\w+', token):  # It's a word
            # Get context. Ensure prev_word/next_word are actual words, not punctuation.
            prev_word = None
            for j in range(i - 1, -1, -1):
                if re.match(r'\w+', words_and_punctuation[j]):
                    prev_word = words_and_punctuation[j]
                    break
            
            next_word = None
            for j in range(i + 1, len(words_and_punctuation)):
                if re.match(r'\w+', words_and_punctuation[j]):
                    next_word = words_and_punctuation[j]
                    break
            
            corrected_token = correct_word_in_context(token, prev_word, next_word, 
                                                      vocab, word_probs, bigram_counts, first_word_counts)
            corrected_tokens.append(corrected_token)
        else: # It's punctuation or whitespace that was explicitly tokenized
            corrected_tokens.append(token)
    
    # --- NEW: Intelligent sentence reassembly ---
    reconstructed_sentence = []
    for i, token in enumerate(corrected_tokens):
        if i > 0 and \
           token not in string.punctuation and \
           token not in string.whitespace and \
           reconstructed_sentence[-1] not in string.punctuation and \
           reconstructed_sentence[-1] not in string.whitespace:
            # Add space only if previous token was a word and current token is a word
            reconstructed_sentence.append(' ')
        reconstructed_sentence.append(token)
    
    return ''.join(reconstructed_sentence).strip() # .strip() to remove leading/trailing spaces
# --- End of NEW sentence reassembly ---


# Initialize the model (you'll need to download a corpus file)
@st.cache_data
def load_model():
    try:
        # Try to load a corpus file - you can download 'big.txt' from norvig.com
        corpus = read_corpus('big.txt')
        # Pass first_word_counts
        word_probs, bigram_counts, first_word_counts, vocab = build_language_model(corpus) 
        return word_probs, bigram_counts, first_word_counts, vocab
    except FileNotFoundError:
        st.error("Please download 'big.txt' corpus file from http://norvig.com/big.txt")
        return None, None, None, None

# Streamlit UI
st.title("📝 Sentence Autocorrect System")
st.write("Enter a sentence with spelling errors and get it corrected!")

# Load model
# Unpack first_word_counts
word_probs, bigram_counts, first_word_counts, vocab = load_model()

if word_probs is not None:
    # Text input
    sentence = st.text_area(
        "Enter your sentence:",
        height=100,
        placeholder="Type a sentence with spelling mistakes here..."
    )
    
    if st.button("Correct Sentence", type="primary"):
        if sentence.strip():
            with st.spinner("Correcting..."):
                # Pass first_word_counts
                corrected = correct_sentence(sentence, vocab, word_probs, bigram_counts, first_word_counts) 
            
            st.subheader("Results:")
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**Original:**")
                st.info(sentence)
            
            with col2:
                st.write("**Corrected:**")
                st.success(corrected)
            
            # Show word-by-word comparison
            # Need to re-tokenize the original sentence in the same way as `correct_sentence`
            original_words_for_comparison = [t for t in re.findall(r'\b\w+\b|[^\w\s]', sentence.lower()) if re.match(r'\w+', t)]
            corrected_words_for_comparison = [t for t in re.findall(r'\b\w+\b|[^\w\s]', corrected.lower()) if re.match(r'\w+', t)]
            
            # This comparison still has a slight risk if correction changes the number of words (e.g., merging or splitting).
            # For quick fix, let's assume word count doesn't change drastically for typos.
            
            changes = []
            min_len = min(len(original_words_for_comparison), len(corrected_words_for_comparison))
            for i in range(min_len):
                orig_w = original_words_for_comparison[i]
                corr_w = corrected_words_for_comparison[i]
                if orig_w != corr_w:
                    changes.append(f"'{orig_w}' → '{corr_w}'")
            
            if changes:
                st.write("**Changes made:**")
                for change in changes:
                    st.write(f"• {change}")
            else:
                st.write("✅ No corrections needed!")
        else:
            st.warning("Please enter a sentence to correct.")

    # Example sentences
    st.subheader("Try these examples:")
    examples = [
        "I havve a gret idee for tomorow",
        "The quik brown fox jumps over the lasy dog",
        "Ths is a vrey importnt mesage",
        "I wnt to the stor yestrday",
        "Plese hlp me wit ths problm",
        "i was wkling on the rood" # Added your problematic example
    ]
    
    for example in examples:
        if st.button(f"Try: {example}", key=example):
            st.session_state.example_sentence = example
    
    # Auto-fill example if clicked
    if 'example_sentence' in st.session_state:
        st.text_area("Auto-filled:", value=st.session_state.example_sentence, disabled=True)
        if st.button("Correct This Example"):
            # Pass first_word_counts
            corrected = correct_sentence(st.session_state.example_sentence, vocab, word_probs, bigram_counts, first_word_counts) 
            st.write(f"**Original:** {st.session_state.example_sentence}")
            st.write(f"**Corrected:** {corrected}")
else:
    st.info("""
    To use this autocorrect system, please:
    1. Download the corpus file from: http://norvig.com/big.txt
    2. Save it as 'big.txt' in the same directory as this script
    3. Refresh the page
    """)