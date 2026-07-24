import math
from collections import Counter, defaultdict
import time
from tqdm import tqdm
with open('alph.txt', 'r') as f:
    lines = [line.strip() for line in f.readlines() if len(line.strip()) == 5]

def get_pattern(guess, answer):
    """
    Returns the pattern for a guess given the answer.
    0 = gray (not in word), 1 = yellow (in word, wrong position), 2 = green (correct position)
    """
    pattern = [0] * 5
    answer_chars = list(answer)
    
    # First pass: mark greens
    for i in range(5):
        if guess[i] == answer[i]:
            pattern[i] = 2
            answer_chars[i] = None
    
    # Second pass: mark yellows
    for i in range(5):
        if pattern[i] == 0 and guess[i] in answer_chars:
            pattern[i] = 1
            answer_chars[answer_chars.index(guess[i])] = None
    
    return tuple(pattern)

def calculate_entropy(word, possible_words):
    """
    Calculate the expected information (entropy) of guessing a word.
    Higher entropy = better guess (more information gained on average).
    """
    if not possible_words:
        return 0
    
    # Count how many words produce each pattern
    pattern_counts = defaultdict(int)
    for possible in possible_words:
        pattern = get_pattern(word, possible)
        pattern_counts[pattern] += 1
    
    # Calculate entropy: -Σ(p * log2(p))
    total = len(possible_words)
    entropy = 0
    for count in pattern_counts.values():
        if count > 0:
            p = count / total
            entropy -= p * math.log2(p)
    
    return entropy

def get_guess(history):
    """
    Finds the best next guess to minimize the remaining search space using entropy maximization.
    
    Strategy:
    1. Get all possible remaining words
    2. For first guess, use a precomputed optimal starter
    3. If very few words remain (≤2), just guess one of them
    4. Otherwise, evaluate all possible words by their expected information gain (entropy)
    5. Choose the word that maximizes entropy (expected information)
    """
    possible = get_possible_words(history)
    
    # If no valid words remain, something went wrong
    if not possible:
        return None
    
    # If only one or two words left, just guess one
    if len(possible) <= 2:
        return possible[0]
    
    # First guess: use a strong opener (precomputed to have high entropy)
    # "salet" and "reast" are among the best openers by entropy
    if not history:
        # These are statistically strong openers
        strong_openers = ['salet', 'reast', 'slate', 'crate', 'trace']
        for opener in strong_openers:
            if opener in possible:
                return opener
        return possible[0]
    
    # For subsequent guesses, calculate entropy for all candidates
    # We'll check both possible words AND common words outside the possible set
    # (sometimes guessing a word that can't be the answer gives more information)
    
    candidates = set(possible)
    
    # If the possible set is small enough, also consider all words
    # This allows us to find "throwaway" guesses that eliminate more possibilities
    if len(possible) <= 20:
        # Add all possible 5-letter words you might know
        # For simplicity, we'll just use the possible words
        candidates = possible
    
    best_word = None
    best_entropy = -1
    
    # Evaluate each candidate
    for word in candidates:
        entropy = calculate_entropy(word, possible)
        
        # Tie-breaker: prefer words that are actually possible answers
        if entropy > best_entropy or (entropy == best_entropy and word in possible and best_word not in possible):
            best_entropy = entropy
            best_word = word
    
    return best_word if best_word else possible[0]
def get_possible_words(history):
    """
    Filters the word list based on the history of guesses and their patterns.
    """
    possible = lines
    for guess, pattern in history:
        possible = [w for w in possible if get_pattern(guess, w) == pattern]
    return possible
# --- Main Execution Loop ---

dist = [0, 0, 0, 0, 0, 0, 0] # Distribution of wins (1-6) and losses (7)

print(f"Starting solver on {len(lines)} words...")
start_time = time.time()

for target_word in tqdm(lines):
    history = [] 
    solved = False
    
    for turn in range(6):
        guess = get_guess(history)
        pattern = get_pattern(guess, target_word)
        history.append((guess, pattern))
        
        if pattern == (2, 2, 2, 2, 2):
            dist[turn] += 1
            solved = True
            break
            
    if not solved:
        dist[6] += 1

end_time = time.time()

print(f"\nDistribution of guesses:")
for i in range(6):
    print(f"{i+1}: {dist[i]}")
print(f"Fail: {dist[6]}")

# --- Statistics Calculation ---

total_words = len(lines)
total_solved = sum(dist[:6])
total_failed = dist[6]

# Sum of all turns taken (1 guess + 2 guesses + ...)
sum_turns = sum((i + 1) * dist[i] for i in range(6))

# 1. Average Score (Only Wins)
avg_score_wins = sum_turns / total_solved if total_solved > 0 else 0

# 2. Average Score (Counting Fails as 7)
# This is a common metric to penalize failures harshly
avg_score_overall = (sum_turns + (7 * total_failed)) / total_words if total_words > 0 else 0

# 3. Success Rate
success_rate = (total_solved / total_words) * 100

print(f"\n--- Statistics ---")
print(f"Total Time: {end_time - start_time:.2f} seconds")
print(f"Total Solved: {total_solved}/{total_words} ({success_rate:.2f}%)")
print(f"Average Score (Wins Only): {avg_score_wins:.3f}")
print(f"Average Score (Fails = 7): {avg_score_overall:.3f}")

print(f"\nPercentage Distribution:")
for i in range(6):
    label = str(i+1)
    pct = (dist[i] / total_words) * 100
    print(f"{label}: {pct:.2f}%")
    
pct_fail = (dist[6] / total_words) * 100
print(f"Fail: {pct_fail:.2f}%")
