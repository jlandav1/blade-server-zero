// Function to add an image
function addImage(itemId) {
    var formData = new FormData(document.getElementById('add-image-form'));
    fetch(editItemBlpRouteUrl.replace('0', itemId), {
        method: 'POST',
        body: formData,
        headers: {
            'X-CSRFToken': csrfToken // If using Flask-WTF for CSRF protection
        }
    })
    .then(response => response.json())
    .then(data => {
        console.log('Success:', data);
        // Refresh the images after adding a new one
        loadExistingImages(itemId);
    })
    .catch((error) => {
        console.error('Error:', error);
    });
}
