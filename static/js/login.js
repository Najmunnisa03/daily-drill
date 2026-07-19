document.addEventListener("DOMContentLoaded", function() {
    
    const loginForm = document.getElementById("loginForm");
    const errorMessage = document.getElementById("error-message");

    loginForm.addEventListener("submit", function(event) {
        event.preventDefault(); 

        const role = document.getElementById("roleSelect").value;
        const username = document.getElementById("username").value;
        const password = document.getElementById("password").value;

        errorMessage.classList.add("d-none");

        if (role === "student") {
            if (username === "student" && password === "pass123") {
                // PATH UPDATED: Redirect into the student folder
                window.location.href = "student/index.html";
            } else {
                errorMessage.classList.remove("d-none");
            }
        } else if (role === "admin") {
            if (username === "admin" && password === "admin123") {
                // PATH UPDATED: Redirect into the admin folder
                window.location.href = "admin/index.html"; 
            } else {
                errorMessage.classList.remove("d-none");
            }
        }
    });
});