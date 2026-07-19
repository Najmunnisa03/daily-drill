document.addEventListener("DOMContentLoaded", function() {
    
    const quizForm = document.getElementById("quizForm");
    
    if (quizForm) {
        quizForm.addEventListener("submit", function(e) {
            e.preventDefault();
            
            alert("Quiz Submitted! \nYour score is 4/5.\nYour streak continues!\nYou will now be redirected to the dashboard.");

            window.location.href = "index.html";
        });
    }
});