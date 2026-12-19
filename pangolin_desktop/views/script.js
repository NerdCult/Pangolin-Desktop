
document.addEventListener('keydown', (e) => {
    if (e.ctrlKey && e.key === 'Enter') {
        const btn = document.getElementById("send-btn");
        if (btn) btn.click();
    }
});

window.startStt = function () {
    console.log('startStt called');
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
        console.log('Speech recognition not supported');
        alert('Speech recognition not supported in this browser');
        return 'not supported';
    }

    const recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.lang = 'en-US';

    recognition.onresult = (e) => {
        console.log('onresult fired');
        const transcript = e.results[0][0].transcript;
        console.log('Transcript:', transcript);

        let inputBox = document.getElementById('input-box');

        if (!inputBox) {
            // NiceGUI often wraps the textarea in a div with the class
            const wrapper = document.querySelector('.chat-input-text-area');
            if (wrapper) {
                inputBox = wrapper.querySelector('textarea');
            }
        }

        // Last resort: any textarea on the page
        if (!inputBox) {
            inputBox = document.querySelector('textarea');
        }
        
        if (inputBox) {
            inputBox.value = transcript;
            // This tells NiceGUI the value changed so it updates the UI (and Python state)
            inputBox.dispatchEvent(new Event('input', { bubbles: true })); 
            const stopBtn = document.getElementById('stop-btn');
            if (stopBtn) {
                stopBtn.click();
            }
            const sendBtn = document.getElementById('send-btn');
            if (sendBtn) {
                sendBtn.click();
            }
            console.log('Value set and input event dispatched');
        } else {
            console.log('inputBox NOT found — check the element ID in DevTools');
        }

        recognition.stop();
    };

    recognition.onerror = (e) => {
        console.log('STT error:', e.error);
        alert('STT error: ' + e.error);
        recognition.stop();
    };

    recognition.onend = () => {
        console.log('recognition ended');
    };

    recognition.start();
    return 'started';
};