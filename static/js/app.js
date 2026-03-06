document.addEventListener("DOMContentLoaded", () => {
    const passwordInput = document.querySelector("#password");
    const strengthBar = document.querySelector("#strengthBar");
    const toggleBtn = document.querySelector("#togglePassword");

    if (passwordInput && strengthBar) {
        passwordInput.addEventListener("input", () => {
            const value = passwordInput.value;
            let score = 0;

            if (value.length >= 12) score++;
            if (/[A-Z]/.test(value)) score++;
            if (/[a-z]/.test(value)) score++;
            if (/[0-9]/.test(value)) score++;
            if (/[^A-Za-z0-9]/.test(value)) score++;

            const percent = (score / 5) * 100;
            strengthBar.style.width = percent + "%";

            if (percent <= 20) strengthBar.style.background = "#f87171";
            else if (percent <= 40) strengthBar.style.background = "#fb7185";
            else if (percent <= 60) strengthBar.style.background = "#facc15";
            else if (percent <= 80) strengthBar.style.background = "#4ade80";
            else strengthBar.style.background = "#22c55e";
        });
    }

    if (passwordInput && toggleBtn) {
        toggleBtn.addEventListener("click", () => {
            const hidden = passwordInput.type === "password";
            passwordInput.type = hidden ? "text" : "password";
            toggleBtn.textContent = hidden ? "Yashirish" : "Ko‘rsatish";
        });
    }
});