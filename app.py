
from flask import Flask, render_template, request, jsonify
import time

app = Flask(__name__)

# =====================================
# 1. TRIE DATA STRUCTURE
# =====================================

class TrieNode:
    def __init__(self):
        self.children = {}
        self.is_end = False
        self.frequency = 0


class Trie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word, frequency=1):
        node = self.root

        for char in word.lower():
            if char not in node.children:
                node.children[char] = TrieNode()

            node = node.children[char]

        node.is_end = True
        node.frequency += frequency

    def update_frequency(self, word):
        node = self.root

        for char in word.lower():
            if char not in node.children:
                return
            node = node.children[char]

        if node.is_end:
            node.frequency += 1

    def search_prefix(self, prefix):
        node = self.root

        for char in prefix.lower():
            if char not in node.children:
                return []

            node = node.children[char]

        results = []

        def collect_words(current, current_word):
            if current.is_end:
                results.append({
                    "word": current_word,
                    "frequency": current.frequency
                })

            for char, child in current.children.items():
                collect_words(child, current_word + char)

        collect_words(node, prefix.lower())

        return results


# =====================================
# 2. MAX HEAP DATA STRUCTURE
# =====================================

class MaxHeap:
    def __init__(self):
        self.heap = []

    def push(self, item):
        self.heap.append(item)
        self._heapify_up(len(self.heap) - 1)

    def _heapify_up(self, index):
        while index > 0:
            parent = (index - 1) // 2

            if self.heap[index] <= self.heap[parent]:
                break

            self.heap[index], self.heap[parent] = (
                self.heap[parent], self.heap[index]
            )

            index = parent

    def pop(self):
        if not self.heap:
            return None

        if len(self.heap) == 1:
            return self.heap.pop()

        maximum = self.heap[0]
        self.heap[0] = self.heap.pop()
        self._heapify_down(0)

        return maximum

    def _heapify_down(self, index):
        size = len(self.heap)

        while True:
            largest = index
            left = 2 * index + 1
            right = 2 * index + 2

            if left < size and self.heap[left] > self.heap[largest]:
                largest = left

            if right < size and self.heap[right] > self.heap[largest]:
                largest = right

            if largest == index:
                break

            self.heap[index], self.heap[largest] = (
                self.heap[largest], self.heap[index]
            )

            index = largest

    def get_top_k(self, k):
        result = []

        for _ in range(min(k, len(self.heap))):
            result.append(self.pop())

        return result


# =====================================
# 3. HASH MAP FOR USER SEARCH HISTORY
# =====================================

user_history = {}


def add_to_history(user_id, word):
    if user_id not in user_history:
        user_history[user_id] = []

    history = user_history[user_id]

    if word in history:
        history.remove(word)

    history.insert(0, word)

    # Keep only last 10 searches
    user_history[user_id] = history[:10]


# =====================================
# 4. INITIALIZE TRIE
# =====================================

trie = Trie()

sample_words = {
    "apple": 100,
    "application": 80,
    "apply": 70,
    "app": 60,
    "appreciate": 40,
    "banana": 90,
    "band": 65,
    "basket": 55,
    "bat": 45,
    "computer": 95,
    "computing": 75,
    "code": 85,
    "coding": 70,
    "college": 60,
    "data": 100,
    "database": 80,
    "data science": 90,
    "developer": 75,
    "development": 65,
    "python": 120,
    "programming": 110,
    "program": 90,
    "project": 85,
    "search": 95,
    "search engine": 75,
    "software": 80,
    "student": 70,
    "technology": 100,
    "website": 65
}

for word, frequency in sample_words.items():
    trie.insert(word, frequency)


# =====================================
# 5. AUTOCOMPLETE FUNCTION
# =====================================

def get_suggestions(prefix, user_id, limit=5):

    start_time = time.perf_counter()

    if not prefix.strip():
        return [], 0

    words = trie.search_prefix(prefix)

    recent = user_history.get(user_id, [])

    heap = MaxHeap()

    for item in words:
        word = item["word"]
        frequency = item["frequency"]

        # Personalization is used as a tie-breaker
        personal_score = (
            10 - recent.index(word)
            if word in recent else 0
        )

        # Frequency is the primary ranking value
        heap.push((
            frequency,
            personal_score,
            word
        ))

    top_results = heap.get_top_k(limit)

    suggestions = []

    for frequency, personal_score, word in top_results:
        suggestions.append({
            "word": word,
            "frequency": frequency
        })

    end_time = time.perf_counter()

    response_time = (end_time - start_time) * 1000

    return suggestions, round(response_time, 4)


# =====================================
# 6. FLASK WEB ROUTES
# =====================================

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/suggest", methods=["GET"])
def suggest():

    prefix = request.args.get("q", "").strip()
    user_id = request.args.get("user_id", "guest")

    suggestions, response_time = get_suggestions(
        prefix, user_id
    )

    return jsonify({
        "suggestions": suggestions,
        "response_time": response_time,
        "total_results": len(trie.search_prefix(prefix))
    })


@app.route("/api/select", methods=["POST"])
def select_word():

    data = request.get_json()

    word = data.get("word", "").lower().strip()
    user_id = data.get("user_id", "guest")

    if not word:
        return jsonify({"error": "Word is required"}), 400

    add_to_history(user_id, word)
    trie.update_frequency(word)

    return jsonify({
        "message": "Search saved successfully",
        "history": user_history[user_id]
    })


@app.route("/api/history", methods=["GET"])
def get_history():

    user_id = request.args.get("user_id", "guest")

    return jsonify({
        "history": user_history.get(user_id, [])
    })


if __name__ == "__main__":
    app.run(debug=True)
