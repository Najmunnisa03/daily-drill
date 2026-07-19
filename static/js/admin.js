document.addEventListener("DOMContentLoaded", function() {
    
    // Find all "Edit" buttons on the page
    const editButtons = document.querySelectorAll('.btn-edit-remark');

    editButtons.forEach(button => {
        button.addEventListener('click', function() {
            // Get the <span> element that holds the current remark
            const remarkSpan = this.closest('tr').querySelector('.student-remark');
            
            if (remarkSpan) {
                // Get the current remark text
                const currentRemark = remarkSpan.textContent;
                
                // Show a prompt box to get new remark
                const newRemark = prompt("Enter new remark for this student:", currentRemark);
                
                // If the user entered a new remark (and didn't cancel)
                if (newRemark !== null) {
                    // Update the text in the <span>
                    remarkSpan.textContent = newRemark;
                    
                    // Show a temporary success message
                    const actionCell = this.closest('td');
                    actionCell.innerHTML += ' <span class="badge bg-success">Saved!</span>';
                    
                    // Remove the "Saved!" message after 2 seconds
                    setTimeout(() => {
                        actionCell.querySelector('.badge').remove();
                    }, 2000);
                }
            }
        });
    });
});