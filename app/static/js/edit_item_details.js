

const getSubcategoriesByCategoryBlpRouteUrl = document.getElementById('get-subcategories').value;
const editItemBlpRouteUrl = document.getElementById('edit-item-url').value; // Dynamic defaults =0

const deleteImageBlpRouteUrl = document.getElementById('delete-image-from-storage').value; // Dynamic defaults object_link='placeholder'

const getItemsImageUrlToDeleteBlpRouteUrl = document.getElementById('get-item-to-delete-image-url').value; // Dynamic defaults =0, order=0
const deleteItemBlpRouteUrl = document.getElementById('delete-item-from-database').value; // Dynamic defaults id='0'
const getItemsImageUrlsBlpRouteUrl = document.getElementById('get-item-image-urls').value; // Dynamic defaults =0

// const uploadImagesBlpRouteURL =   document.getElementById('upload-image-to-database').value;

// Function to update subcategories based on selected category
function updateSubcategories(categoryId) {
    $.ajax({
        type: "GET",
        url: getSubcategoriesByCategoryBlpRouteUrl.replace('0', categoryId),  // Adjust this route if necessary
        dataType: 'json',
        success: function(data) {
            // Clear current subcategory options
            $("#subcategory_id").empty();
            
            // Add default option
            $("#subcategory_id").append('<option value="">Select Subcategory</option>');

            // Check if the data received is an array
            if (Array.isArray(data)) {
                // Add new subcategory options from the response
                $.each(data, function(index, subcategory) {
                    // Pre-select the correct subcategory using Jinja templating
                    var selected = subcategory.id == "{{ form.subcategory_id.data }}" ? 'selected' : '';  // Pre-select the correct subcategory
                    $("#subcategory_id").append(
                        `<option value="${subcategory.id}" ${selected}>${subcategory.name}</option>`
                    );
                });
            } else {
                console.warn('Received data is not an array');
            }
        },
        error: function(xhr, status, error) {
            console.error('Error fetching subcategories:', xhr.responseText);
            alert('Error fetching subcategories.');
        }
    });
}       



