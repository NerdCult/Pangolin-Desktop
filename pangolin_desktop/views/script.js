
document.addEventListener('keydown', (e) => {
    if (e.ctrlKey && e.key === 'Enter') {
        const btn = document.getElementById("send-btn");
        if (btn) btn.click();
    }
});