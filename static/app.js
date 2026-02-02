// ============ DOM ELEMENTS ============
const chatContainer = document.getElementById('chatContainer');
const chatMessages = document.getElementById('chatMessages');
const welcomeMessage = document.getElementById('welcomeMessage');
const textInput = document.getElementById('textInput');
const sendBtn = document.getElementById('sendBtn');
const micBtn = document.getElementById('micBtn');
const micIcon = document.getElementById('micIcon');
const waveform = document.getElementById('waveform');
const recordingTimer = document.getElementById('recordingTimer');
const statusBar = document.getElementById('statusBar');
const statusText = document.getElementById('statusText');
const clearBtn = document.getElementById('clearBtn');
const audioPlayer = document.getElementById('audioPlayer');
const particles = document.getElementById('particles');

// ============ STATE ============
let mediaRecorder;
let audioChunks = [];
let isRecording = false;
let recordingStartTime;
let timerInterval;

// ============ INITIALIZE ============
function init() {
    createParticles();
    setupEventListeners();
    textInput.focus();
}

// ============ BACKGROUND PARTICLES ============
function createParticles() {
    for (let i = 0; i < 12; i++) {
        const particle = document.createElement('div');
        particle.className = 'particle';
        const size = Math.random() * 150 + 50;
        particle.style.width = size + 'px';
        particle.style.height = size + 'px';
        particle.style.left = Math.random() * 100 + '%';
        particle.style.animationDelay = Math.random() * 25 + 's';
        particle.style.animationDuration = (Math.random() * 15 + 20) + 's';
        particles.appendChild(particle);
    }
}

// ============ EVENT LISTENERS ============
function setupEventListeners() {
    // Text input
    textInput.addEventListener('input', handleTextInput);
    textInput.addEventListener('keydown', handleKeyDown);
    sendBtn.addEventListener('click', sendTextMessage);

    // Voice recording
    micBtn.addEventListener('click', toggleRecording);

    // Suggestion chips
    document.querySelectorAll('.suggestion-chip').forEach(chip => {
        chip.addEventListener('click', () => {
            textInput.value = chip.dataset.text;
            sendTextMessage();
        });
    });

    // Clear chat
    clearBtn.addEventListener('click', clearChat);

    // Keyboard shortcuts
    document.addEventListener('keydown', handleGlobalKeyDown);
}

// ============ TEXT INPUT ============
function handleTextInput() {
    // Auto-resize textarea
    textInput.style.height = 'auto';
    textInput.style.height = Math.min(textInput.scrollHeight, 150) + 'px';

    // Toggle send button
    const hasText = textInput.value.trim().length > 0;
    sendBtn.disabled = !hasText;
    sendBtn.classList.toggle('active', hasText);
}

function handleKeyDown(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendTextMessage();
    }
}

function handleGlobalKeyDown(e) {
    // Space to toggle recording (when not focused on input)
    if (e.code === 'Space' && document.activeElement !== textInput) {
        e.preventDefault();
        toggleRecording();
    }
    // Escape to stop recording
    if (e.code === 'Escape' && isRecording) {
        stopRecording();
    }
}

// ============ SEND TEXT MESSAGE ============
async function sendTextMessage() {
    const text = textInput.value.trim();
    if (!text) return;

    hideWelcome();
    addMessage(text, 'user');

    // Clear input
    textInput.value = '';
    textInput.style.height = 'auto';
    sendBtn.disabled = true;
    sendBtn.classList.remove('active');

    await processMessage(null, text);
}

// ============ VOICE RECORDING ============
function toggleRecording() {
    if (isRecording) {
        stopRecording();
    } else {
        startRecording();
    }
}

async function startRecording() {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        mediaRecorder = new MediaRecorder(stream);
        audioChunks = [];

        mediaRecorder.addEventListener('dataavailable', e => {
            if (e.data.size > 0) audioChunks.push(e.data);
        });

        mediaRecorder.addEventListener('stop', onRecordingStop);
        mediaRecorder.start();

        isRecording = true;
        micBtn.classList.add('recording');
        statusBar.classList.add('recording');
        statusText.textContent = 'Recording... Click to stop';

        // Start timer
        recordingStartTime = Date.now();
        timerInterval = setInterval(updateRecordingTimer, 100);

    } catch (err) {
        console.error('Microphone error:', err);
        statusText.textContent = '❌ Microphone access denied';
        setTimeout(() => {
            statusText.textContent = 'Ready to listen';
        }, 3000);
    }
}

function stopRecording() {
    if (mediaRecorder && mediaRecorder.state !== 'inactive') {
        mediaRecorder.stop();
        mediaRecorder.stream.getTracks().forEach(track => track.stop());

        isRecording = false;
        micBtn.classList.remove('recording');
        statusBar.classList.remove('recording');
        statusText.textContent = 'Processing...';

        clearInterval(timerInterval);
    }
}

function updateRecordingTimer() {
    const elapsed = Math.floor((Date.now() - recordingStartTime) / 1000);
    const mins = Math.floor(elapsed / 60);
    const secs = elapsed % 60;
    recordingTimer.textContent = `${mins}:${secs.toString().padStart(2, '0')}`;
}

async function onRecordingStop() {
    const blob = new Blob(audioChunks, { type: 'audio/webm' });
    hideWelcome();
    await processMessage(blob, null);
}

// ============ PROCESS MESSAGE ============
async function processMessage(audioBlob, text) {
    const typingId = showTypingIndicator();

    try {
        const form = new FormData();
        if (audioBlob) {
            form.append('audio', audioBlob, 'input.webm');
        } else if (text) {
            form.append('text', text);
        }

        const res = await fetch('/api/ask', {
            method: 'POST',
            body: form
        });

        const data = await res.json();
        removeTypingIndicator(typingId);

        // Show transcription if audio was sent
        if (audioBlob && data.transcription) {
            addMessage(data.transcription, 'user');
        }

        // Show assistant response with typing animation
        if (data.assistant_text) {
            addMessage(data.assistant_text, 'assistant', true);
        }

        // Play audio response
        if (data.audio_base64) {
            playAudioResponse(data.audio_base64);
        } else if (data.assistant_text) {
            // Fallback to browser TTS
            speakText(data.assistant_text);
        }

        statusText.textContent = 'Ready to listen';

    } catch (err) {
        console.error('Server error:', err);
        removeTypingIndicator(typingId);
        addMessage('Sorry, something went wrong. Please try again.', 'assistant');
        statusText.textContent = '❌ Error occurred';
        setTimeout(() => {
            statusText.textContent = 'Ready to listen';
        }, 3000);
    }
}

// ============ AUDIO PLAYBACK ============
function playAudioResponse(base64Audio) {
    const audioBytes = Uint8Array.from(atob(base64Audio), c => c.charCodeAt(0));
    const audioBlob = new Blob([audioBytes], { type: 'audio/mpeg' });
    const url = URL.createObjectURL(audioBlob);
    audioPlayer.src = url;
    audioPlayer.play().catch(e => console.warn('Autoplay prevented:', e));
}

function speakText(text) {
    const utterance = new SpeechSynthesisUtterance(text);
    window.speechSynthesis.speak(utterance);
}

// ============ UI HELPERS ============
function hideWelcome() {
    if (welcomeMessage) {
        welcomeMessage.style.display = 'none';
    }
}

function addMessage(text, type, animate = false) {
    const time = new Date().toLocaleTimeString([], { 
        hour: '2-digit', 
        minute: '2-digit' 
    });
    const avatar = type === 'user' ? '👤' : '🤖';

    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}`;
    messageDiv.innerHTML = `
        <div class="message-avatar">${avatar}</div>
        <div class="message-content">
            <div class="message-text"></div>
            <div class="message-time">${time}</div>
        </div>
    `;

    const messageText = messageDiv.querySelector('.message-text');
    
    chatMessages.appendChild(messageDiv);
    scrollToBottom();

    if (animate && type === 'assistant') {
        typeText(messageText, text);
    } else {
        messageText.textContent = text;
    }
}

function typeText(element, text, speed = 15) {
    let i = 0;
    element.textContent = '';
    
    const interval = setInterval(() => {
        if (i < text.length) {
            element.textContent += text.charAt(i);
            i++;
            scrollToBottom();
        } else {
            clearInterval(interval);
        }
    }, speed);
}

function showTypingIndicator() {
    const id = 'typing-' + Date.now();
    const typingDiv = document.createElement('div');
    typingDiv.className = 'message assistant';
    typingDiv.id = id;
    typingDiv.innerHTML = `
        <div class="message-avatar">🤖</div>
        <div class="message-content">
            <div class="typing-indicator">
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
            </div>
        </div>
    `;
    chatMessages.appendChild(typingDiv);
    scrollToBottom();
    return id;
}

function removeTypingIndicator(id) {
    const el = document.getElementById(id);
    if (el) el.remove();
}

function scrollToBottom() {
    chatContainer.scrollTop = chatContainer.scrollHeight;
}

function clearChat() {
    // Remove all messages except welcome
    const messages = chatMessages.querySelectorAll('.message');
    messages.forEach(msg => msg.remove());

    // Show welcome message again
    if (welcomeMessage) {
        welcomeMessage.style.display = 'block';
    }

    statusText.textContent = 'Chat cleared';
    setTimeout(() => {
        statusText.textContent = 'Ready to listen';
    }, 2000);
}

// ============ START APP ============
document.addEventListener('DOMContentLoaded', init);