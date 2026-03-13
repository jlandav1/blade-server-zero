window.AppHelpers = window.AppHelpers || {};

// <script>AppHelpers.displayMessage(data.message, 'success');</script>
window.AppHelpers.displayMessage = function(message, category) {
    const dynamicMessagesDiv = document.getElementById('dynamic-messages');
    if (!dynamicMessagesDiv) {
        console.error("Element with ID 'dynamic-messages' not found.");
        return;
    }
    // Clear previous messages
    dynamicMessagesDiv.innerHTML = '';
    const p = document.createElement('p');
    p.className = `myalert-${category}`; // e.g., 'myalert-success', 'myalert-danger'
    p.textContent = message;
    dynamicMessagesDiv.appendChild(p);

};

