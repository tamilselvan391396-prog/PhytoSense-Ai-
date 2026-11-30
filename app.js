// Set this to your deployed Render backend URL, without a trailing slash.
const API_BASE = "https://YOUR-RENDER-SERVICE.onrender.com";

const form = document.getElementById("chatForm");
const input = document.getElementById("messageInput");
const messagesEl = document.getElementById("messages");
const sendBtn = document.getElementById("sendBtn");
const imageInput = document.getElementById("imageInput");
const fileName = document.getElementById("fileName");
const history = [];

imageInput.addEventListener("change", () => {
  fileName.textContent = imageInput.files?.[0]?.name || "No image selected";
});

function addBubble(role, text) {
  const article = document.createElement("article");
  article.className = `bubble ${role}`;
  const label = document.createElement("b");
  label.textContent = role === "user" ? "You" : "PhytoSense";
  const paragraph = document.createElement("p");
  paragraph.textContent = text;
  article.append(label, paragraph);
  messagesEl.appendChild(article);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

async function imageAsDataUrl(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result);
    reader.onerror = reject;
    reader.readAsDataURL(file);
  });
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const question = input.value.trim();
  const file = imageInput.files?.[0];
  if (!question && !file) return;
  if (question) addBubble("user", question);
  else addBubble("user", "Please analyze this plant photo.");
  input.value = "";
  sendBtn.disabled = true;
  sendBtn.textContent = "Thinking…";
  try {
    let response;
    if (file) {
      if (!file.type.startsWith("image/")) throw new Error("Please select an image file.");
      if (file.size > 8 * 1024 * 1024) throw new Error("Image must be 8 MB or smaller.");
      const image_data = await imageAsDataUrl(file);
      response = await fetch(`${API_BASE}/analyze-image`, {
        method: "POST", headers: {"Content-Type":"application/json"},
        body: JSON.stringify({image_data, question: question || "Identify visible plant health issues and suggest next steps."})
      });
      imageInput.value = "";
      fileName.textContent = "No image selected";
    } else {
      history.push({role:"user", content:question});
      response = await fetch(`${API_BASE}/chat`, {
        method: "POST", headers: {"Content-Type":"application/json"},
        body: JSON.stringify({messages:history.slice(-12)})
      });
    }
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "The AI service returned an error.");
    const answer = data.answer || "I couldn't generate a response. Please try again.";
    addBubble("assistant", answer);
    if (!file) history.push({role:"assistant", content:answer});
  } catch (error) {
    addBubble("assistant", `Sorry, something went wrong: ${error.message}. Check the backend URL and Render service.`);
  } finally {
    sendBtn.disabled = false;
    sendBtn.textContent = "Send";
  }
});

document.getElementById("clearBtn").addEventListener("click", () => {
  history.length = 0;
  messagesEl.innerHTML = "";
  addBubble("assistant", "Chat cleared. What would you like to know about your plant?");
});

if ("serviceWorker" in navigator) {
  window.addEventListener("load", () => navigator.serviceWorker.register("./sw.js").catch(console.error));
}