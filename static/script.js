
// Select a destination from the destination cards

function chooseDestination(place) {
    document.getElementById("destination").value = place;

    document.getElementById("planner").scrollIntoView({
        behavior: "smooth"
    });
}

// Budget calculator

const startDate = document.getElementById("startDate");
const endDate = document.getElementById("endDate");
const budget = document.getElementById("budget");
const preview = document.getElementById("budgetPreview");

function calculateBudget() {

    if (!startDate.value || !endDate.value || !budget.value) {
        preview.innerText =
        "Enter your dates and budget to see your estimate.";
        return;
    }

    const start = new Date(startDate.value + "T00:00:00");
    const end = new Date(endDate.value + "T00:00:00");

    const days = Math.round(
        (end - start) / (1000 * 60 * 60 * 24)
    ) + 1;

    const amount = Number(budget.value);

    if (days <= 0 || amount <= 0) {
        preview.innerText = "Please enter valid dates and budget.";
        return;
    }

    const dailyBudget = amount / days;

    preview.innerText =
    `✨ ${days} days | ₹${dailyBudget.toFixed(2)} estimated per day`;
}

startDate.addEventListener("change", calculateBudget);
endDate.addEventListener("change", calculateBudget);
budget.addEventListener("input", calculateBudget);

// Search saved trips

const searchInput = document.getElementById("searchTrip");

searchInput.addEventListener("input", function() {

    const searchValue = searchInput.value.toLowerCase();

    const cards = document.querySelectorAll(".trip-card");

    cards.forEach(function(card) {

        const destination = card.querySelector("h3")
        .innerText.toLowerCase();

        if (destination.includes(searchValue)) {
            card.style.display = "block";
        } else {
            card.style.display = "none";
        }

    });

});

// Validate trip dates before submission

document.getElementById("tripForm").addEventListener("submit", function(event) {

    if (new Date(endDate.value) < new Date(startDate.value)) {
        event.preventDefault();
        alert("End date cannot be before start date!");
    }

});


document.getElementById("ai-form").addEventListener("submit", async function(event) {
    event.preventDefault();

    const destination = document.getElementById("ai-destination").value;
    const days = document.getElementById("ai-days").value;
    const budget = document.getElementById("ai-budget").value;

    const button = document.getElementById("ai-button");
    const loading = document.getElementById("ai-loading");
    const result = document.getElementById("ai-result");

    button.disabled = true;
    loading.style.display = "block";
    result.innerHTML = "";

    try {
        const response = await fetch("/generate-itinerary", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                destination: destination,
                days: days,
                budget: budget
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Something went wrong.");
        }

        // Display Gemini's response safely as plain text
        result.textContent = data.itinerary;

    } catch (error) {
        result.textContent = "Error: " + error.message;
    }

    loading.style.display = "none";
    button.disabled = false;
});
