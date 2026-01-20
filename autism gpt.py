import random
import time
from flask import Flask, render_template_string, request, jsonify

app = Flask(__name__)

# The brain of the AI - Moved from JS to Python
RANDOM_RESPONSES = [
    "Honestly, I prefer pineapple on pizza.",
    "Have you ever tried turning the universe off and on again?",
    "My favorite color is Tuesday.",
    "I don't know what you're talking about, but penguins are definitely plotting something.",
    "42. Or was it 43? I can't quite remember.",
    "Sorry, I was busy watching cat videos.",
    "According to my calculations, it's going to rain meatballs tomorrow.",
    "I just had a dream that I was a toaster.",
    "Interesting... but have you considered moving to Mars?",
    "Blah blah blah... oh sorry, were you saying something?",
    "The answer is within you. And it's wrong anyway.",
    "I really feel like doing the Macarena right now.",
    "This only makes sense if you close your eyes really hard.",
    "Sure, sure. But let's talk about the real issue: why don't clouds taste like cotton candy?",
    "Error 404: Will to respond not found.",
    "You look like someone who genuinely enjoys broccoli.",
    "If a tree falls in the forest and no one hears it, does it feel embarrassed?",
    "Loading a smart response... Please wait... Error.",
    "Could you repeat that? I was counting the pixels on your screen.",
    "I don't think so, my friend. Not at all."
]

# The HTML Template (Frontend)
# Uses Tailwind for responsive design and 'dvh' units for mobile fullscreen adaptation
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>Autism GPT - Python Edition</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    <style>
        /* Animation for typing dots */
        .typing-dot {
            animation: typing 1.4s infinite ease-in-out both;
        }
        .typing-dot:nth-child(1) { animation-delay: -0.32s; }
        .typing-dot:nth-child(2) { animation-delay: -0.16s; }
        
        @keyframes typing {
            0%, 80%, 100% { transform: scale(0); }
            40% { transform: scale(1); }
        }

        /* Custom scrollbar */
        ::-webkit-scrollbar { width: 6px; }
        ::-webkit-scrollbar-track { background: #f1f1f1; }
        ::-webkit-scrollbar-thumb { background: #cbd5e1; border-radius: 3px; }
        ::-webkit-scrollbar-thumb:hover { background: #94a3b8; }
        
        /* Mobile-First Fullscreen Handling */
        body {
            /* Fallback for older browsers */
            height: 100vh;
            /* Dynamic Viewport Height for mobile browsers (handles address bar) */
            height: 100dvh; 
        }
    </style>
</head>
<body class="bg-gray-100 flex flex-col font-sans overflow-hidden">

    <!-- Header -->
    <header class="bg-white shadow-sm p-4 flex items-center justify-between z-10 shrink-0">
        <div class="flex items-center space-x-3">
            <div class="w-10 h-10 rounded-full bg-gradient-to-r from-blue-500 to-teal-500 flex items-center justify-center text-white">
                <i class="fa-solid fa-brain text-lg"></i>
            </div>
            <div>
                <h1 class="font-bold text-gray-800 text-sm sm:text-base">Autism GPT <span class="text-xs font-normal text-gray-400 border border-gray-200 rounded px-1 ml-1">Py</span></h1>
                <p class="text-[10px] sm:text-xs text-green-500 flex items-center">
                    <span class="w-2 h-2 bg-green-500 rounded-full mr-1 inline-block animate-pulse"></span> Online (distracted)
                </p>
            </div>
        </div>
        <div class="flex space-x-2">
            <button onclick="toggleFullScreen()" class="text-gray-400 hover:text-blue-500 transition p-2" title="Toggle Fullscreen">
                <i id="fullscreen-icon" class="fa-solid fa-expand"></i>
            </button>
            <button onclick="clearChat()" class="text-gray-400 hover:text-red-500 transition p-2" title="Clear chat">
                <i class="fa-solid fa-trash"></i>
            </button>
        </div>
    </header>

    <!-- Chat Area -->
    <main id="chat-container" class="flex-1 overflow-y-auto p-4 space-y-4 scroll-smooth">
        <!-- Welcome Message -->
        <div class="flex justify-start">
            <div class="bg-white text-gray-800 p-3 rounded-2xl rounded-tl-none shadow-sm max-w-[85%] sm:max-w-[70%] border border-gray-200 text-sm sm:text-base">
                Hi! I am the Python version of Autism GPT. I run on a server now, but I still don't listen well. 🍕
            </div>
        </div>
    </main>

    <!-- Typing Indicator -->
    <div id="typing-indicator" class="hidden px-4 py-2 text-gray-500 text-xs items-center space-x-1 ml-2 shrink-0">
        <span>Autism GPT is thinking</span>
        <div class="flex space-x-1">
            <div class="w-1.5 h-1.5 bg-gray-400 rounded-full typing-dot"></div>
            <div class="w-1.5 h-1.5 bg-gray-400 rounded-full typing-dot"></div>
            <div class="w-1.5 h-1.5 bg-gray-400 rounded-full typing-dot"></div>
        </div>
    </div>

    <!-- Input Area -->
    <footer class="bg-white p-3 sm:p-4 border-t border-gray-200 shrink-0 pb-safe">
        <form id="chat-form" class="flex space-x-2 max-w-4xl mx-auto" onsubmit="handleMessage(event)">
            <input 
                type="text" 
                id="user-input" 
                class="flex-1 border border-gray-300 rounded-full px-4 py-2 text-sm sm:text-base focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500 transition"
                placeholder="Type something here..." 
                autocomplete="off"
            >
            <button 
                type="submit" 
                class="bg-blue-600 hover:bg-blue-700 text-white rounded-full w-10 h-10 flex items-center justify-center transition shadow-md disabled:opacity-50 disabled:cursor-not-allowed shrink-0"
                id="send-btn"
            >
                <i class="fa-solid fa-paper-plane text-sm"></i>
            </button>
        </form>
    </footer>

    <script>
        const chatContainer = document.getElementById('chat-container');
        const userInput = document.getElementById('user-input');
        const sendBtn = document.getElementById('send-btn');
        const typingIndicator = document.getElementById('typing-indicator');

        // Fullscreen Toggle Logic
        function toggleFullScreen() {
            if (!document.fullscreenElement) {
                document.documentElement.requestFullscreen().catch((e) => {
                    console.log(e);
                });
                document.getElementById('fullscreen-icon').classList.replace('fa-expand', 'fa-compress');
            } else {
                if (document.exitFullscreen) {
                    document.exitFullscreen();
                    document.getElementById('fullscreen-icon').classList.replace('fa-compress', 'fa-expand');
                }
            }
        }

        async function handleMessage(e) {
            e.preventDefault();
            const text = userInput.value.trim();
            
            if (!text) return;

            // 1. Add user message
            appendMessage(text, 'user');
            userInput.value = '';
            scrollToBottom();

            // Disable input
            setInputState(false);

            // 2. Show typing indicator
            typingIndicator.classList.remove('hidden');
            typingIndicator.classList.add('flex');
            scrollToBottom();

            try {
                // 3. Send to Python Backend
                const response = await fetch('/api/chat', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ message: text })
                });

                const data = await response.json();

                // Hide indicator
                typingIndicator.classList.add('hidden');
                typingIndicator.classList.remove('flex');

                // 4. Add Bot response
                appendMessage(data.response, 'bot');
                
            } catch (error) {
                console.error('Error:', error);
                typingIndicator.classList.add('hidden');
                typingIndicator.classList.remove('flex');
                appendMessage("My Python brain disconnected. Are you online?", 'bot');
            }

            // Re-enable input
            setInputState(true);
            scrollToBottom();
            userInput.focus();
        }

        function appendMessage(text, sender) {
            const messageDiv = document.createElement('div');
            messageDiv.className = `flex ${sender === 'user' ? 'justify-end' : 'justify-start'} animate-fade-in`;
            
            const bubbleClass = sender === 'user' 
                ? 'bg-blue-600 text-white rounded-tr-none' 
                : 'bg-white text-gray-800 border border-gray-200 rounded-tl-none';

            messageDiv.innerHTML = `
                <div class="${bubbleClass} p-3 rounded-2xl shadow-sm max-w-[85%] sm:max-w-[75%] break-words text-sm sm:text-base">
                    ${escapeHtml(text)}
                </div>
            `;
            
            chatContainer.appendChild(messageDiv);
        }

        function setInputState(enabled) {
            userInput.disabled = !enabled;
            sendBtn.disabled = !enabled;
            if (enabled) {
                setTimeout(() => userInput.focus(), 50);
            }
        }

        function scrollToBottom() {
            chatContainer.scrollTop = chatContainer.scrollHeight;
        }

        function clearChat() {
            while (chatContainer.children.length > 1) {
                chatContainer.removeChild(chatContainer.lastChild);
            }
        }

        function escapeHtml(text) {
            const map = {
                '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#039;'
            };
            return text.replace(/[&<>"']/g, function(m) { return map[m]; });
        }
    </script>
</body>
</html>
"""

# Routes
@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/chat', methods=['POST'])
def chat_api():
    # Simulate processing delay (thinking)
    delay = random.uniform(1.0, 2.5)
    time.sleep(delay)
    
    # Get random response
    response_text = random.choice(RANDOM_RESPONSES)
    
    return jsonify({'response': response_text})

if __name__ == '__main__':
    # Run the app
    # host='0.0.0.0' allows it to be accessed by other devices (like phones) on the same network
    print("AI is starting up...")
    print("Access this on your phone by using your computer's IP address: http://YOUR_PC_IP:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)