// Function to create the "Remove" button and handle image removal in one place
function createRemoveButtonAndHandleRemoval(itemId, imgElement, imageWrapper, order) {
    const imgSrc = imgElement.attr('src');

    if (imgSrc) {
        const removeButton = $('<button>')
            .text('Remove Image')
            .addClass('btn btn-danger btn-custom-xsmall')
            .addClass('remove-image-button')
            .attr('data-image-url', imgSrc)
            .attr('data-image-order', order);

        imageWrapper.append(removeButton);

        removeButton.click(function() {
            if (confirm("Are you sure you want to delete this image?")) {
                const payload = {
                    object_link: imgSrc,
                    item_id: itemId,
                    image_order: order
                };
    
                console.log("Sending delete request:", payload);
    
                $.ajax({
                    url: deleteImageBlpRouteUrl,
                    type: 'POST',
                    data: JSON.stringify(payload),
                    contentType: 'application/json',
                    success: function(response) {
                        console.log("Delete request successful:", response);
    
                        if (response && response.status === 'success') { // Check the status
                            alert("Image successfully removed.");
    
                            // Ensure reload happens *after* any potential delays
                            setTimeout(function() {
                                console.log("Reloading page...");
                                window.location.reload(true);
                            }, 100); // 100ms delay. Adjust if needed.
    
                        } else {
                            let errorMessage = response && response.message ? response.message : "Failed to remove image.";
                            alert(errorMessage);
                        }
                    },
                    error: function(xhr, status, error) {
                        console.error('Error removing image:', error);
                        alert("An error occurred while removing the image.");
                    }
                });
            }
        });
    } else {
        console.error('No image source found');
    }
}

// Subcategory Update Logic: Dynamically update subcategories when category is selected
function fetchItemImages(itemId) {
    return $.ajax({
        url: getItemsImageUrlsBlpRouteUrl.replace('0', itemId), // `/get-item-image-urls/${itemId}`
        type: 'GET',
        dataType: 'json',
        success: function(data) {
            // Process the response (list of images or null for missing images)
            return data;  // This will return an array with image details or null
        },
        error: function(xhr) {
            console.error('Error fetching item images:', xhr.responseText);
        }
    });
} 

// Function to handle image removal
function removeImage(index) {
    console.log("Attempting to remove Image " + index);
    
    // Set the hidden input to "true" to mark the image for removal
    const removeInput = document.querySelector(`input[name="remove_image_${index}"]`);
    if (removeInput) {
        removeInput.value = "true";  // Mark image for removal
    }
    
    // Send CSRF token and the index to the server for image removal
    fetch(editItemBlpRouteUrl.replace('0', itemId), {
        method: 'POST',
        credentials: 'include', // Ensures cookies are sent with the request
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrfToken
        },
        body: JSON.stringify({
            remove_image: index  // Image index to be removed
        }),
    })
    .then(response => response.json())
    .then(data => {
        console.log(data);
        alert("Image will be removed on submission.");
    })
    .catch(error => {
        console.error('Error:', error);
        alert("An error occurred while attempting to remove the image.");
    });
}

// Function to trigger the file input click when the "Replace Image" button is clicked
function replaceImage(index, itemId) {
    // Find the file input associated with the image index
    var fileInput = document.getElementById('image' + index);
    if (fileInput) {
        fileInput.click();  // Trigger the file input click event
    }
    alert(`You chose to replace Image ${index}. Please upload a new file.`);
    
    // Send CSRF token to the server when attempting to replace the image
    fetch(editItemBlpRouteUrl.replace('0', itemId), {
        method: 'POST',
        credentials: 'include', // Ensures cookies are sent with the request
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrfToken
            },
        body: JSON.stringify({
            replace_image: index,  // Indicates which image is to be replaced
            id: id  // Send the item ID to identify which item the image belongs to
        }),
        credentials: 'same-origin'  // Ensure cookies are sent
    })

    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            alert("Image successfully replaced.");
            location.reload(); // Reload the page to reflect the changes
        } else {
            alert("Failed to replace image.");
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert("An error occurred while attempting to replace the image.");
    });
}   

// Function to handle the image upload after file selection
function handleFileSelect(event, index) {
    var file = event.target.files[0];  // Get the selected file
    
    if (file) {
        // Create a FormData object to send the file via POST
        var formData = new FormData();
        
        formData.append('file', file);
        formData.append('index', index);  // Pass the image index (1, 2, or 3)

        // Send the form data (including the image) to the server
        fetch(editItemBlpRouteUrl.replace('0', itemId), {
            method: 'POST',
            credentials: 'include', // Ensures cookies are sent with the request
            body: formData,  // Sending form data with the file
            headers: {
                'X-CSRFToken': csrfToken
            },
        })
        .then(response => {
            if (!response.ok) {
                throw new Error('Failed to replace image.');
            }
            return response.json();
        })
        .then(data => {
            alert("Image successfully replaced.");
            location.reload(); // Reload the page to reflect the changes
        })
        .catch(error => {
            console.error('Error:', error);
            alert("An error occurred while attempting to replace the image.");
        });
    }
}