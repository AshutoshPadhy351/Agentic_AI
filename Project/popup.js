document.addEventListener('DOMContentLoaded', () => {
  const apiKeyInput = document.getElementById('apiKey');
  const saveKeyBtn = document.getElementById('saveKeyBtn');
  const fillFormBtn = document.getElementById('fillFormBtn');
  const summarizeBtn = document.getElementById('summarizeBtn');
  const statusText = document.getElementById('status');

  // 1. Load existing key when popup opens
  chrome.storage.local.get(['openaiApiKey'], (result) => {
    if (result.openaiApiKey) {
      apiKeyInput.value = result.openaiApiKey;
    }
  });

  // 2. Save key to Chrome storage
  saveKeyBtn.addEventListener('click', () => {
    const key = apiKeyInput.value.trim();
    if (key) {
      chrome.storage.local.set({ openaiApiKey: key }, () => {
        showStatus('Key saved successfully!');
      });
    } else {
      showStatus('Please enter a valid key.', true);
    }
  });

  // 3. Trigger Form Fill (Module 1)
  fillFormBtn.addEventListener('click', () => {
    triggerAction('FILL_FORM');
  });

  // 4. Trigger Summarize (Module 3)
  summarizeBtn.addEventListener('click', () => {
    triggerAction('SUMMARIZE_PAGE');
  });

  // Helper function to send messages to the webpage
  function triggerAction(action) {
    chrome.storage.local.get(['openaiApiKey'], (result) => {
      if (!result.openaiApiKey) {
        showStatus('Please save your API key first!', true);
        return;
      }

      showStatus('Connecting to page...');

      // Find the active tab the user is currently looking at
      chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
        const activeTab = tabs[0];
        
        // Send a message to content.js
        chrome.tabs.sendMessage(activeTab.id, { action: action }, (response) => {
          if (chrome.runtime.lastError) {
            // This error is expected right now because content.js doesn't exist yet!
            showStatus('Error: Reload the page and try again.', true);
            console.error(chrome.runtime.lastError.message);
          } else if (response && response.status === 'success') {
            showStatus(response.message || 'Done!');
          } else {
            showStatus('Action failed.', true);
          }
        });
      });
    });
  }

  // Helper function to update the status text at the bottom
  function showStatus(message, isError = false) {
    statusText.textContent = message;
    statusText.style.color = isError ? '#dc2626' : '#059669'; // Red for error, Green for success
    
    // Reset back to 'Ready' after 3 seconds
    setTimeout(() => {
      statusText.textContent = 'Ready';
      statusText.style.color = '#059669';
    }, 3000);
  }
});