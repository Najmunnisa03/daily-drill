document.addEventListener("DOMContentLoaded", function() {

    const weekSelector = document.getElementById("weekSelector");
    const week1Data = document.getElementById("week-1-data");
    const week2Data = document.getElementById("week-2-data");
    const dateDisplay = document.getElementById("week-date-display");

    if (weekSelector) {
        weekSelector.addEventListener("change", function() {
            
            // Get the selected week value
            const selectedWeek = this.value;

            if (selectedWeek === "week1") {
                // Show Week 1 data, hide Week 2
                week1Data.style.display = "block";
                week2Data.style.display = "none";
                dateDisplay.textContent = "Week 1 (Oct 14 - Oct 18)";
            } else {
                // Show Week 2 data, hide Week 1
                week1Data.style.display = "none";
                week2Data.style.display = "block";
                dateDisplay.textContent = "Week 2 (Oct 21 - Oct 25)";
            }
        });
    }

});
