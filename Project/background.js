chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  console.log("1. Background script received action:", request.action);
  
  if (request.action === 'PROCESS_SUMMARY') {
    if (sender.tab && sender.tab.id) {
      handleSummarization(request.text, sender.tab.id);
    } else {
      console.error("CRITICAL ERROR: Could not identify sender tab.");
    }
  }
  return true;
});

async function handleSummarization(text, tabId) {
  chrome.storage.local.get(['openaiApiKey'], async (result) => {
    const apiKey = result.openaiApiKey; 
    console.log("2. API Key retrieved. Exists?", !!apiKey);
    
    if (!apiKey) {
      showAlertOnPage(tabId, "Error: Missing API key. Please save your key in the popup.");
      return;
    }

    showAlertOnPage(tabId, "AI is reading the page... Give it a few seconds.");
    console.log("3. Sending native request to Gemini 3.5 Flash...");

    try {
      const prompt = `You are a sharp career and research assistant. Summarize the provided webpage text into a clean, structured digest. If the text looks like a Job Description, extract: 1. Core Responsibilities 2. Required Skills 3. What to highlight. If it is an article, provide a 3-sentence TL;DR and 3 key takeaways. Keep it concise. Here is the text: \n\n ${text}`;

      // Hitting the native Gemini endpoint using the current 3.5-flash model
      const response = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash:generateContent?key=${apiKey}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          contents: [{ parts: [{ text: prompt }] }]
        })
      });

      console.log("4. Received response. Parsing JSON...");
      const data = await response.json();

      if (data.error) {
        console.error("API ERROR:", data.error.message);
        showAlertOnPage(tabId, `API Error: ${data.error.message}`);
        return;
      }

      // Check to ensure the response isn't unexpectedly empty
      if (!data.candidates || !data.candidates[0]) {
        console.error("UNEXPECTED RESPONSE:", data);
        showAlertOnPage(tabId, "Error: Unexpected response format from Gemini. Check the service worker console.");
        return;
      }

      // Extract the summary using the native Gemini JSON path
      const summary = data.candidates[0].content.parts[0].text;
      console.log("5. Summary successfully generated!");
      
      showAlertOnPage(tabId, summary);

    } catch (error) {
      console.error("CONNECTION ERROR:", error);
      showAlertOnPage(tabId, `Connection Error: ${error.message}`);
    }
  });
}

function showAlertOnPage(tabId, message) {
  chrome.scripting.executeScript({
    target: { tabId: tabId },
    func: (msg) => alert(msg),
    args: [message]
  }).catch(err => console.error("FAILED to inject alert:", err));
}