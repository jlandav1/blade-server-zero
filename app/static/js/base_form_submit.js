document.addEventListener('DOMContentLoaded', () => {
    const form = document.querySelector('form');

    if (form) {
        form.addEventListener('submit', (event) => {
            // Prevent the form from submitting initially
            event.preventDefault();

            // Example validation: check if all required fields are filled
            const inputs = form.querySelectorAll('input');
            let valid = true;

            // Loop through the inputs and check for validation
            inputs.forEach(input => {
                if (input.required && input.value.trim() === '') {
                    input.classList.add('is-invalid');  // Add invalid class
                    valid = false;  // Mark the form as invalid
                } else {
                    input.classList.remove('is-invalid');  // Remove invalid class
                }
            });

            // If the form is valid, submit it
            if (valid) {
                form.submit();  // This will submit the form after validation
            }
        });
    }
});
