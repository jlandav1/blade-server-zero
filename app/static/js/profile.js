document.addEventListener('DOMContentLoaded', function() {
    // These variables will be set via an inline script in the template
    const csrfToken = window.csrfToken || document.getElementById('csrf_access_token').value;

    // Form references
    const forms = {
        'passwordForm': document.getElementById('passwordForm'),
        'homeForm': document.getElementById('homeForm'),
        'shippingForm': document.getElementById('shippingForm'),
        'basicDetailsForm': document.getElementById('basicDetailsForm'),
    };
    
    console.log('Forms found:', forms);

    // Toggle form visibility with smooth transitions
    window.toggleForm = function(formId) {
        const targetForm = forms[formId];
        if (!targetForm) return;
        const isVisible = targetForm.style.display === 'block';
        Object.values(forms).forEach(form => {
            if (form !== targetForm) form.style.display = 'none';
        });
        targetForm.style.display = isVisible ? 'none' : 'block';
        targetForm.style.opacity = isVisible ? '0' : '1';
    };

    // Initialize form styles
    Object.values(forms).forEach(form => {
        form.style.transition = 'opacity 0.3s ease-in-out';
        form.style.opacity = '0';
        form.style.display = 'none';
    });

    // Password visibility toggle
    document.querySelectorAll('.toggle-password').forEach(toggle => {
        toggle.addEventListener('click', function() {
            const targetId = this.getAttribute('data-target');
            const field = document.getElementById(targetId);
            if (field) {
                field.type = field.type === 'password' ? 'text' : 'password';
                this.querySelector('i').classList.toggle('fa-eye');
                this.querySelector('i').classList.toggle('fa-eye-slash');
            }
        });
    });

    // Same as Home Address checkbox logic
    const sameAsHomeCheckbox = document.querySelector('.same-as-home-checkbox');
    if (sameAsHomeCheckbox) {
        sameAsHomeCheckbox.addEventListener('change', function() {
            const shippingInputs = document.querySelectorAll('#shippingForm .form-control:not([name="shipping-same_as_home"])');
            const homeInputs = document.querySelectorAll('#homeForm .form-control');
            shippingInputs.forEach((shipInput, index) => {
                if (this.checked && homeInputs[index]) {
                    shipInput.value = homeInputs[index].value;
                    shipInput.disabled = true;
                } else {
                    shipInput.disabled = false;
                }
            });
        });
    }

    // Phone number formatting
    const phoneInputs = document.querySelectorAll('.phone-input');
    phoneInputs.forEach(phoneInput => {
        phoneInput.addEventListener('input', function(e) {
            let input = e.target.value.replace(/\D/g, '');  // Remove non-numeric characters
            
            // Limit to 10 digits
            if (input.length > 10) {
                input = input.slice(0, 10);
            }

            // Format based on length
            if (input.length === 0) {
                e.target.value = '';
            } else if (input.length <= 3) {
                e.target.value = `(${input}`;
            } else if (input.length <= 6) {
                e.target.value = `(${input.slice(0, 3)}) ${input.slice(3)}`;
            } else if (input.length <= 10) {
                e.target.value = `(${input.slice(0, 3)}) ${input.slice(3, 6)}-${input.slice(6)}`;
            }
        });
    });

    // AJAX form submission with cookie-based JWT
    Object.values(forms).forEach(form => {
        if (!form) {
            console.error('Form not found:', Object.keys(forms).find(key => !forms[key]));
            return;
        }
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            console.log('Form submit triggered for:', this.id);
          
            const formData = new FormData(this);
            const messagesDiv = this.querySelector('.form-messages');
            messagesDiv && (messagesDiv.innerHTML = '');
          
            // Clear all previous inline .myalert-error messages
            this.querySelectorAll('.myalert').forEach(alertDiv => alertDiv.innerHTML = '');
          
            const headers = new Headers();
            headers.append('X-Requested-With', 'XMLHttpRequest');
            if (csrfToken) headers.append('X-CSRFToken', csrfToken);
          
            fetch(this.action, {
              method: 'POST',
              body: formData,
              headers: headers,
              credentials: 'include'
            })
            .then(response => {
              console.log('Response Status:', response.status);
              if (!response.ok) {
                return response.text().then(text => {
                  throw new Error(`HTTP ${response.status}: ${text || response.statusText}`);
                });
              }
              return response.json();
            })
            .then(data => {
              console.log('Server Response:', data);
          
              // Display global success or failure message
              if (messagesDiv && data.message) {
                messagesDiv.innerHTML = `
                  <div class="myalert">
                    <p class="myalert-${data.category || (data.success ? 'success' : 'error')}">${data.message}</p>
                  </div>
                `;
              }
          
              if (data.success) {
                if (data.redirect_url) {
                  setTimeout(() => window.location.href = data.redirect_url, 2500);
                } else {
                  setTimeout(() => window.location.reload(), 2500);
                }
              }
          
              // Inline field errors
              if (data.errors) {
                Object.entries(data.errors).forEach(([field, errors]) => {
                  // Locate the input by name
                  const input = this.querySelector(`[name="${field}"]`);
                  if (input) {
                    // Find the closest .form-group to insert the message
                    const group = input.closest('.form-group');
                    if (group) {
                      const alertDiv = group.querySelector('.myalert');
                      if (alertDiv) {
                        alertDiv.innerHTML = errors
                          .map(err => `<p class="myalert-error">${input.labels[0]?.innerText || field}: ${err}</p>`)
                          .join('');
                      }
                    }
                  }
                });
              }
            })
            .catch(error => {
              console.error('Fetch Error:', error.message);
              if (messagesDiv) {
                messagesDiv.innerHTML = '<div class="myalert"><p class="myalert-error">An error occurred. Please try again.</p></div>';
              }
            });
          });
    });
});