
document.addEventListener('keydown', (e) => {
    if (e.ctrlKey && e.key === 'Enter') {
        const btn = document.getElementById("send-btn");
        if (btn) btn.click();
    }
});

window.startStt = function() {
    return new Promise((resolve, reject) => {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (!SpeechRecognition) {
            reject('Not supported');
            return;
        }
        const recognition = new SpeechRecognition();
        recognition.continuous = false;
        recognition.interimResults = false;
        recognition.lang = 'en-US';

        let settled = false;
        recognition.onresult = (e) => {
            if (settled) return;
            settled = true;
            resolve(e.results[0][0].transcript);
            recognition.stop();
        };
        recognition.onerror = (e) => {
            if (settled) return;
            settled = true;
            reject(e.error);
            recognition.stop();
        };
        recognition.onend = () => {
            if (!settled) {
                settled = true;
                reject('No speech detected');
            }
        };
        recognition.start();
    });
};