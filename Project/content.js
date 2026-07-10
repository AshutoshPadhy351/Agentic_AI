// Listen for commands coming from popup.js
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.action === 'FILL_FORM') {
    const fieldsFilled = autoFillForm();
    if (fieldsFilled > 0) {
      sendResponse({ status: 'success', message: `Filled ${fieldsFilled} fields!` });
    } else {
      sendResponse({ status: 'success', message: 'No recognizable fields found.' });
    }
  } else if (request.action === 'SUMMARIZE_PAGE') {
    const pageText = extractPageText();
    // Send the scraped text to the background script where the AI will process it
    chrome.runtime.sendMessage({ action: 'PROCESS_SUMMARY', text: pageText });
    sendResponse({ status: 'success', message: 'Summarizing... check page alert!' });
  }
  return true; 
});

// --- MODULE 1: INTELLIGENT FORM FILLER ---
function autoFillForm() {
  // Module 6: User Memory. In a full build, this comes from a database. 
  // For the MVP, we store the core profile locally here.
  const userProfile = {
    firstName: "Ashutosh",
    lastName: "Padhy",
    fullName: "Ashutosh Padhy",
    sex: "Male",
    email: "ashutosh@example.com", 
    phone: "9876543210",
    university: "Indian Institute of Technology Bombay",
    degree: "BTech",
    major: "Electrical Engineering",
    city: "Mumbai",
    state: "Maharashtra",
    country: "India",
    linkedin: "https://linkedin.com/in/ashutoshpadhy",
    github: "https://github.com/ashutoshpadhy"
  };

  // Grab every input field and text box on the page
  const inputs = document.querySelectorAll('input, textarea');
  let filledCount = 0;

  inputs.forEach(input => {
    // Get the name, id, or placeholder to figure out what this field wants
    const identifier = (input.name || input.id || input.placeholder || '').toLowerCase();
    
    // Skip hidden fields or buttons
    if (input.type === 'hidden' || input.type === 'submit' || input.type === 'button') return;

    let valueToInject = null;

    // Basic logic mapping 
    if (identifier.includes('first') && identifier.includes('name')) {
      valueToInject = userProfile.firstName;
    } else if (identifier.includes('last') && identifier.includes('name')) {
      valueToInject = userProfile.lastName;
    } else if (identifier.includes('name')) {
      valueToInject = userProfile.fullName;
    } else if (identifier.includes('email')) {
      valueToInject = userProfile.email;
    } else if (identifier.includes('phone') || identifier.includes('mobile')) {
      valueToInject = userProfile.phone;
    } else if (identifier.includes('university') || identifier.includes('college') || identifier.includes('institution')) {
      valueToInject = userProfile.university;
    } else if (identifier.includes('degree')) {
      valueToInject = userProfile.degree;
    } else if (identifier.includes('major') || identifier.includes('department') || identifier.includes('branch')) {
      valueToInject = userProfile.major;
    } else if (identifier.includes('city') || identifier.includes('location')) {
      valueToInject = userProfile.city;
    } else if (identifier.includes('linkedin')) {
      valueToInject = userProfile.linkedin;
    } else if (identifier.includes('github')) {
      valueToInject = userProfile.github;
    } else if (identifier.includes('sex')|| identifier.includes('gender')) {
      valueToInject = userProfile.sex;
    } else if (identifier.includes('state')) {
      valueToInject = userProfile.state;
    } else if (identifier.includes('country')) {
      valueToInject = userProfile.country;
    }

    // Inject the value and trick the website into thinking a real human typed it
    if (valueToInject && input.value === '') {
      input.value = valueToInject;
      
      // Highlight the field green so the user sees what changed
      input.style.border = "2px solid #059669";
      input.style.backgroundColor = "#ecfdf5";
      
      // Dispatch events so React/Vue/Angular websites register the keystrokes
      input.dispatchEvent(new Event('input', { bubbles: true }));
      input.dispatchEvent(new Event('change', { bubbles: true }));
      
      filledCount++;
    }
  });

  return filledCount;
}

// --- MODULE 3: PAGE CONTENT EXTRACTOR ---
function extractPageText() {
  // Target readable elements (headers, paragraphs, lists)
  const elements = document.querySelectorAll('h1, h2, h3, p, li');
  let extractedText = '';
  
  elements.forEach(el => {
    extractedText += el.innerText + '\n';
  });
  
  // Cap it at ~5000 characters so we don't blow up the LLM context window
  return extractedText.substring(0, 5000); 
}