
document.addEventListener('keydown', (e) => {
    if (e.ctrlKey && e.key === 'Enter') {
        const btn = document.getElementById("send-btn");
        if (btn) btn.click();
    }
});

let recognition = null;
let speaking = false;
window.startStt = function () {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
        alert('Speech recognition not supported in this browser. (Possible this connection is not using https).');
        return 'not supported';
    }

    recognition = new SpeechRecognition();
    recognition.continuous = true;
    recognition.interimResults = true; // <-- shows text as you speak
    recognition.lang = 'en-US';

    let sendTimer = null;
    let committedText = ''; // finalized chunks

    // append text and update the input text area
    // reset the timeout to send
    recognition.onresult = (e) => {
        if (speaking) return;
        let interimTranscript = '';
        let finalTranscript = '';

        for (let i = e.resultIndex; i < e.results.length; ++i) {
            const transcript = e.results[i][0].transcript;
            if (e.results[i].isFinal) {
                finalTranscript += transcript + ' ';
            } else {
                interimTranscript += transcript;
            }
        }

        // Commit any new final text
        if (finalTranscript.trim() !== '') {
            committedText = (committedText ? committedText + ' ' : '') + finalTranscript.trim();
        }

        let inputBox = document.getElementById('input-box');
        if (!inputBox) {
            const wrapper = document.querySelector('.chat-input-text-area');
            if (wrapper) inputBox = wrapper.querySelector('textarea');
        }
        if (!inputBox) inputBox = document.querySelector('textarea');

        if (inputBox) {
            // Show committed + live interim text
            const displayText = committedText + (interimTranscript ? ' ' + interimTranscript : '');
            inputBox.value = displayText;
            inputBox.dispatchEvent(new Event('input', { bubbles: true }));
        }

        // Restart the silence timer on any speech activity
        if (sendTimer) clearTimeout(sendTimer);
        sendTimer = setTimeout(() => {
            committedText = '';
            const stopBtn = document.getElementById('stop-btn');
            if (stopBtn) stopBtn.click();
            setTimeout(() => {
                const sendBtn = document.getElementById('send-btn');
                if (sendBtn) sendBtn.click();

            }, 500)// delay to allow the stop button to fully work correctly (race condition stuff)

            sendTimer = null;
        }, 3000); // tweak this to your patience level, waits this long after you stop talking to send
    };

    recognition.onerror = (e) => {
        console.log('STT error:', e.error);
    };

    // restart if recognition stops
    recognition.onend = () => {
        setTimeout(() => {
            try { recognition.start(); } catch (err) { }
        }, 300);
    };

    recognition.start();
    return 'started';
};

window.stopStt = function () {
    if (recognition) {
        recognition.stop();
        recognition = null;
    }
};

window.getVoices = function () {
    const voices = speechSynthesis.getVoices();
    return voices.map(v => v.name)
};

window.speak = function (msg, voice) {
    if ('speechSynthesis' in window) {
        const voices = speechSynthesis.getVoices();

        window.speechSynthesis.cancel();  // stop anything already talking
        const u = new SpeechSynthesisUtterance(msg);
        u.rate = 1.0;
        u.pitch = 1.0;
        if (voice !== '') {
            u.voice = voices.find(v => v.name === voice);
            u.lang = u.voice.lang
        }
        stopStt();
        u.onend = () => startStt();
        window.speechSynthesis.speak(u);
    }
}

window.cancelSpeaking = function () {
    window.speechSynthesis.cancel();
}