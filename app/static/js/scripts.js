
///////////////////// Category //////////////////

// Function to delete a category
function deleteCategory(categoryId) {
    if (confirm('Are you sure you want to delete this category?')) {
        $.ajax({
            url: '/category/delete/' + categoryId,
            type: 'DELETE',
            success: function(response) {
                alert(response.message);
                loadCategories(); // Refresh the category list
            },
            error: function(xhr) {
                const errorResponse = JSON.parse(xhr.responseText);
                alert('Error: ' + errorResponse.error); // Show the error message returned by the server
            }
        });
    }
}

///////////////////// Subcategory //////////////////

// Function to view subcategories in a modal
function viewSubcategories(categoryId) {
    $.ajax({
        url: '/subcategory/list/' + categoryId,
        type: 'GET',
        success: function(subcategories) {
            const subcategoryList = $('#subcategoryList');
            subcategoryList.empty(); // Clear existing list
            subcategories.forEach(function(subcategory) {
                subcategoryList.append(`
                    <li class="list-group-item">
                        ${subcategory.name}: ${subcategory.description}
                    </li>
                `);
            });
            $('#subcategoryModal').modal('show'); // Show the modal
        },
        error: function(xhr) {
            alert('Error fetching subcategories: ' + xhr.responseText);
        }
    });
}

// Function to load existing subcategories
function loadSubcategories() {
    $.ajax({
        url: '/subcategory/list/{{ category_id }}',
        type: 'GET',
        success: function(subcategories) {
            const subcategoryList = $('#subcategoryList');
            subcategoryList.empty(); // Clear existing list
            subcategories.forEach(function(subcategory) {
                subcategoryList.append(`
                    <li class="list-group-item">
                        ${subcategory.name}
                        <button class="btn btn-secondary btn-sm" onclick="populateUpdateForm(${subcategory.id}, '${subcategory.name}', '${subcategory.description}')">Update</button>
                        <button class="btn btn-danger btn-sm" onclick="deleteSubcategory(${subcategory.id})">Delete</button>
                    </li>
                `);
            });
        },
        error: function(xhr) {
            console.error('Error fetching subcategories:', xhr.responseText);
        }
    });
}

// Subcategory Update Logic: Dynamically update subcategories when a category is selected
function updateSubcategories(categoryId) {
    // AJAX request to get subcategories based on the selected category
    $.ajax({
        url: `/subcategory/get-subcategories/${categoryId}`,  // Define this route in your Flask app
        type: 'GET',
        success: function(data) {
            // Clear current subcategory options
            $("#subcategory_id").empty();
            // Add default option
            $("#subcategory_id").append('<option value="">Select Subcategory</option>');

            // Populate the subcategory dropdown with new options
            $.each(data.subcategories, function(index, subcategory) {
                $("#subcategory_id").append(
                    `<option value="${subcategory.id}">${subcategory.name}</option>`
                );
            });
        },
        error: function(error) {
            console.error('Error fetching subcategories:', error);
        }
    });
}

// Function to initialize the dynamic subcategory update when document is ready
$(document).ready(function() {
    // Handle category change event
    $("#category_id").change(function() {
        const categoryId = $(this).val();
        if (categoryId) {
            updateSubcategories(categoryId);
        }
    });

    // Initial population of subcategories if a category is pre-selected
    const initialCategoryId = $("#category_id").val();
    if (initialCategoryId) {
        updateSubcategories(initialCategoryId);
    }
});

///////////////////// Image //////////////////

// Function to handle image removal
function removeImage(index) {
    document.querySelector(`input[name="remove_image_${index}"]`).value = "true";

    // Send CSRF token and image index to the server for removal
    fetch('{{ url_for("item.edit_item", id=item.id) }}', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrf_access_token // CSRF token for security
        },
        body: JSON.stringify({
            remove_image: index
        })
    })
    .then(response => response.json())
    .then(data => {
        console.log(data);
        alert("Image will be removed on submission.");
    })
    .catch(error => console.error('Error:', error));
}

// Function to handle image replacement
function replaceImage(index) {
    const fileInput = document.getElementById('image' + index);
    if (fileInput) {
        fileInput.click();  // Trigger the file input click event
    }
    alert(`You chose to replace Image ${index}. Please upload a new file.`);

    // Send CSRF token and the index to the server for image replacement
    fetch('{{ url_for("item.edit_item", id=item.id) }}', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrf_access_token // CSRF token for security
        },
        body: JSON.stringify({
            replace_image: index
        })
    })
    .then(response => response.json())
    .then(data => console.log(data))
    .catch(error => console.error('Error:', error));
}