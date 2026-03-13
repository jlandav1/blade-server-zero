// --- New Global function to toggle the MFA workflow container ---
function toggleMFAWorkflow() {
    const container = document.getElementById('mfaWorkflowContainer');
    if (container) {
        if (container.style.display === 'none') {
            container.style.display = 'block'; // Or 'flex', 'grid' depending on your layout
        } else {
            container.style.display = 'none';
        }
    }
}

document.addEventListener('DOMContentLoaded', function() {
    const sendMfaForm = document.getElementById('sendMfaForm');
    const mfaCodeForm = document.getElementById('mfaCodeForm');
    const mfaCodeInput = document.getElementById('mfa_code_input');
    const verifyCodeButton = mfaCodeForm ? mfaCodeForm.querySelector('button[type="submit"]') : null;
    const dynamicMessagesDiv = document.getElementById('dynamic-messages'); // This will now correctly find the div


    // Helper function to update the dynamic message div
    function displayMessage(message, category) {
        if (dynamicMessagesDiv) {
            // Clear previous messages
            dynamicMessagesDiv.innerHTML = ''; 
            const p = document.createElement('p');
            p.className = `myalert-${category}`; // 'success', 'danger', etc.
            p.textContent = message;
            dynamicMessagesDiv.appendChild(p);
        }
    }

    // Helper function to enable/disable the MFA code verification form (mfaCodeForm)
    function setMfaCodeFormEnabled(enabled) {
        if (mfaCodeForm) {
            // Ensure mfaCodeInput exists before trying to disable/enable it
            if (mfaCodeInput) { 
                mfaCodeInput.disabled = !enabled;
            }
            if (verifyCodeButton) {
                verifyCodeButton.disabled = !enabled;
            }
            if (enabled) {
                mfaCodeForm.removeAttribute('disabled'); // Remove the attribute completely
                mfaCodeForm.classList.remove('disabled'); // Remove any CSS class you might use for disabled state
            } else {
                mfaCodeForm.setAttribute('disabled', 'true'); // Set the attribute
                mfaCodeForm.classList.add('disabled'); // Add any CSS class for styling
            }
        }
    }

    //Helper function to disable the SEND MFA code verification form (sendMfaForm)
    function disableSendMfaElements() {
        const sendMfaForm = document.getElementById('sendMfaForm');
        const sendButton = sendMfaForm ? sendMfaForm.querySelector('button[type="submit"]') : null;
        const phoneSection = document.querySelector('.phone-section'); // The div containing phone number display

        if (sendButton) {
            sendButton.disabled = true;
            sendButton.classList.add('disabled-permanently'); // Add a class for distinct styling
            // You can also hide it if you prefer
            // sendButton.style.display = 'none';
        }

        if (phoneSection) {
            phoneSection.classList.add('deemphasized'); // Add a class to gray out or deemphasize
        }
        // If you had other inputs in sendMfaForm, you could disable them too:
        // if (sendMfaForm) {
        //     sendMfaForm.querySelectorAll('input').forEach(input => input.disabled = true);
        // }
    }

    // --- Initialize the MFA code form state on DOM load ---
    setMfaCodeFormEnabled(false); 

    // --- Event Listener for the "Send Verification Code" Form (AJAX) ---
    if (sendMfaForm) {
        sendMfaForm.addEventListener('submit', async function(event) {
            event.preventDefault(); // Prevent default form submission

            const userId = sendMfaForm.querySelector('[name="user_id"]').value;
            const phoneNumber = sendMfaForm.querySelector('[name="phone_number"]').value;

            // Disable the send button to prevent multiple clicks
            const sendButton = sendMfaForm.querySelector('button[type="submit"]');
            
            if (sendButton) sendButton.disabled = true;

            try {
                const response = await fetch('{{ url_for('admin.send_mfa_code_ajax') }}', { 
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        user_id: userId,
                        phone_number: phoneNumber,
                    })
                });

                const data = await response.json();

                if (response.ok) { // Code sent successfully
                    displayMessage(data.message, 'success');
                    console.log('MFA Code Sent Success:', data);
                    setMfaCodeFormEnabled(true); // Enable the verification form
                    // *** Call function to disable SEND MFA CODE form elements on success ***
                    disableSendMfaElements(); 

                } else {
                    // Handle errors from sending the code
                    displayMessage(data.message || 'Unknown error', 'danger');
                    console.error('MFA Code Send Error:', data);
                    
                    // Re-enable button on error so user can retry
                    if (sendButton && sendMfaForm.querySelector('[name="phone_number"]').value !== 'Not available') {
                        sendButton.disabled = false;
                    }
                }
            } catch (error) {
                console.error('Network or parsing error:', error);
                // More specific error messages for better debugging
                if (error instanceof TypeError) {
                    displayMessage('Network error: Could not connect to the server. Please check your internet connection or try again later.', 'danger');
                } else if (error instanceof SyntaxError) {
                    displayMessage('Parsing error: Unexpected response from server. It might not be valid JSON.', 'danger');
                } else {
                    displayMessage('An unexpected error occurred while sending the code. Please try again. Error: ' + error.message, 'danger');
                }
                // Re-enable button on network/parsing error so user can retry
                if (sendButton && sendMfaForm.querySelector('[name="phone_number"]').value !== 'Not available') {
                    sendButton.disabled = false;
                }
            }
        });
    }

    // --- Event Listener for the "Verify Code" Form (Chained AJAX) ---
    if (mfaCodeForm) {
        mfaCodeForm.addEventListener('submit', async function(event) {
            event.preventDefault(); // Prevent default form submission

            const userId = mfaCodeForm.querySelector('[name="user_id"]').value;
            const phoneNumber = mfaCodeForm.querySelector('[name="phone_number"]').value;
            const mfaCode = mfaCodeInput.value; // This is correctly defined here
            console.log("Retrieved mfaCode value:", mfaCode);

            // Disable the verify button during processing
            if (verifyCodeButton) verifyCodeButton.disabled = true;

            // --- FIRST AJAX CALL: Verify MFA Code ---
            try {
                const verifyResponse = await fetch('{{ url_for('admin.verify_mfa_code_ajax') }}', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        user_id: userId,
                        phone_number: phoneNumber,
                        mfa_code: mfaCode // This is correct for this request
                    })
                });

                const verifyData = await verifyResponse.json();

                if (verifyResponse.ok) { // Code verification successful (HTTP 200)
                    displayMessage(verifyData.message, 'success');
                    console.log('MFA Code Verification Success:', verifyData);

                    // --- SECOND AJAX CALL: Enable MFA and Cleanup (CHAINED) ---
                    const twoFactorId = verifyData.two_factor_id;

                    if (!twoFactorId) {
                        console.error("Missing two_factor_id from verification response. Cannot complete MFA setup.");
                        displayMessage("Verification successful, but an internal error prevents MFA setup completion. Please contact support.", 'danger');
                        return;
                    }

                    const completeSetupResponse = await fetch('{{ url_for('admin.complete_mfa_setup_ajax') }}', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({
                            user_id: userId,
                            two_factor_id: twoFactorId
                        })
                    });

                    const completeSetupData = await completeSetupResponse.json();

                    if (completeSetupResponse.ok) { // MFA setup completion successful (HTTP 200)
                        displayMessage(completeSetupData.message, 'success');
                        console.log('MFA Setup Completion Success:', completeSetupData);
                        // Add a 1.8-second pause before redirect
                        if (completeSetupData.redirect_url) {
                            setTimeout(function() {
                                window.location.href = completeSetupData.redirect_url;
                            }, 1800); // 1800 milliseconds = 1.8 seconds
                        }
                    } else {
                        displayMessage(completeSetupData.message || 'Unknown error', 'danger');
                        console.error('MFA Setup Completion Error:', completeSetupData);
                    }

                } else {
                    displayMessage(verifyData.message || 'Unknown error', 'danger');
                    console.error('MFA Code Verification Error:', verifyData);
                }
            } catch (error) {
                console.error('Network or parsing error:', error);
                // More specific error messages for better debugging
                if (error instanceof TypeError) {
                    displayMessage('Network error: Could not connect to the server. Please check your internet connection or try again later.', 'danger');
                } else if (error instanceof SyntaxError) {
                    displayMessage('Parsing error: Unexpected response from server. It might not be valid JSON.', 'danger');
                } else {
                    displayMessage('An unexpected error occurred. Please try again. Error: ' + error.message, 'danger');
                }
            } finally {
                // Re-enable the verify button
                if (verifyCodeButton) verifyCodeButton.disabled = false;
            }
        });
    }
});