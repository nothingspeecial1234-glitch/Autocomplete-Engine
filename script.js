
const searchInput = document.getElementById("searchInput");
const suggestionsBox = document.getElementById("suggestions");
const userIdInput = document.getElementById("userId");

const searchTime = document.getElementById("searchTime");
const totalResults = document.getElementById("totalResults");
const historyList = document.getElementById("historyList");
const clearBtn = document.getElementById("clearBtn");

let debounceTimer;

function getUserId() {
    return userIdInput.value.trim() || "guest";
}

// Fetch suggestions while typing
searchInput.addEventListener("input", function () {

    clearTimeout(debounceTimer);

    const prefix = searchInput.value.trim();

    if (!prefix) {
        suggestionsBox.innerHTML = "";
        searchTime.textContent = "0";
        totalResults.textContent = "0";
        return;
    }

    debounceTimer = setTimeout(() => {
        fetchSuggestions(prefix);
    }, 100);

});

// Get autocomplete suggestions
async function fetchSuggestions(prefix) {

    try {

        const userId = encodeURIComponent(getUserId());

        const response = await fetch(
            `/api/suggest?q=${encodeURIComponent(prefix)}&user_id=${userId}`
        );

        const data = await response.json();

        displaySuggestions(data.suggestions);

        searchTime.textContent = data.response_time;
        totalResults.textContent = data.total_results;

    } catch (error) {
        console.error("Suggestion error:", error);
    }
}

// Display top 5 suggestions
function displaySuggestions(suggestions) {

    suggestionsBox.innerHTML = "";

    if (suggestions.length === 0) {
        suggestionsBox.innerHTML = "<p>No suggestions found.</p>";
        return;
    }

    suggestions.forEach(item => {

        const div = document.createElement("div");
        div.className = "suggestion";

        const word = document.createElement("span");
        word.textContent = item.word;

        const frequency = document.createElement("span");
        frequency.className = "frequency";
        frequency.textContent = "Frequency: " + item.frequency;

        div.appendChild(word);
        div.appendChild(frequency);

        div.addEventListener("click", () => {
            selectSuggestion(item.word);
        });

        suggestionsBox.appendChild(div);

    });
}

// Save selected word in user history
async function selectSuggestion(word) {

    try {

        const response = await fetch("/api/select", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                word: word,
                user_id: getUserId()
            })
        });

        if (!response.ok) {
            throw new Error("Could not save search");
        }

        searchInput.value = word;
        suggestionsBox.innerHTML = "";

        loadHistory();

    } catch (error) {
        console.error("Selection error:", error);
    }
}

// Load recent search history
async function loadHistory() {

    const userId = encodeURIComponent(getUserId());

    const response = await fetch(
        `/api/history?user_id=${userId}`
    );

    const data = await response.json();

    historyList.innerHTML = "";

    if (data.history.length === 0) {
        historyList.innerHTML = "<li>No searches yet</li>";
        return;
    }

    data.history.forEach(word => {

        const li = document.createElement("li");
        li.textContent = word;

        historyList.appendChild(li);

    });
}

// Change user ID and load their history
userIdInput.addEventListener("change", () => {
    loadHistory();

    if (searchInput.value.trim()) {
        fetchSuggestions(searchInput.value.trim());
    }
});

// Clear search box
clearBtn.addEventListener("click", () => {

    searchInput.value = "";
    suggestionsBox.innerHTML = "";

    searchTime.textContent = "0";
    totalResults.textContent = "0";

});

// Initial history
loadHistory();
