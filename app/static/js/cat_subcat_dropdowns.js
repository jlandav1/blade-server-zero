document.addEventListener('DOMContentLoaded', function () {
    const categoryDropdown = document.getElementById('category');
    const subcategoryDropdown = document.getElementById('subcategory');

    // Add a placeholder to the category dropdown (optional)
    categoryDropdown.innerHTML = '<option value="">-- Select a Category --</option>';

    // Fetch categories from the backend and create the dropdown
    fetch('/category/get-categories')
        .then(response => {
            if (!response.ok) {
                throw new Error('Failed to fetch categories');
            }
            return response.json();
        })
        .then(data => {
            // Populate category dropdown with available categories
            data.categories.forEach(category => {
                const option = document.createElement('option');
                option.value = category.id;
                option.textContent = category.name;
                categoryDropdown.appendChild(option);
            });
        })
        .catch(error => {
            console.error('Error fetching categories:', error);
            alert('Could not load categories. Please try again later.');
        });

    // Update subcategories when a category is selected
    categoryDropdown.addEventListener('change', function () {
        const categoryId = this.value;

        // Clear existing subcategory options
        subcategoryDropdown.innerHTML = '<option value="">-- Select a Subcategory --</option>';

        if (categoryId) {
            fetch(`/subcategory/get-curated-subcategories/${categoryId}`)
                .then(response => response.json())
                .then(data => {
                    // Populate subcategory dropdown with subcategories for the selected category
                    if (data.subcategories && data.subcategories.length > 0) {
                        data.subcategories.forEach(subcategory => {
                            const option = document.createElement('option');
                            option.value = subcategory.id;
                            option.textContent = subcategory.name;
                            subcategoryDropdown.appendChild(option);
                        });
                    } else {
                        const option = document.createElement('option');
                        option.value = '';
                        option.textContent = 'None in list';
                        subcategoryDropdown.appendChild(option);
                    }
                })
                .catch(error => {
                    console.error('Error fetching subcategories:', error);
                    alert('Could not load subcategories. Please try again later.');
                });
        }
    });

});