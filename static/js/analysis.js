document.addEventListener("DOMContentLoaded", () => {
    const progressBar = document.getElementById("progress");
    const statusText = document.getElementById("status");
    const percentText = document.getElementById("percentText");

    const email = localStorage.getItem("leakshield_email");

    if (!email) {
        statusText.textContent = "No email found. Redirecting to home page...";
        setTimeout(() => {
            window.location.href = "/home";
        }, 1200);
        return;
    }

    const steps = [
        "Initializing secure scan...",
        "Checking breach databases...",
        "Evaluating exposed data...",
        "Calculating risk level...",
        "Preparing recommendations...",
        "Finalizing result..."
    ];

    let progress = 0;
    let stepIndex = 0;

    const interval = setInterval(() => {
        progress += 17;
        if (progress > 100) progress = 100;

        progressBar.style.width = progress + "%";
        percentText.textContent = progress + "%";
        statusText.textContent = steps[Math.min(stepIndex, steps.length - 1)];

        updateActiveStep(stepIndex + 1);
        stepIndex++;

        if (progress >= 100) {
            clearInterval(interval);
            setTimeout(() => {
                callBreachAPI(email);
            }, 600);
        }
    }, 550);
});

function updateActiveStep(stepNumber) {
    for (let i = 1; i <= 6; i++) {
        const step = document.getElementById(`step${i}`);
        if (step) {
            step.classList.remove("active-step");
        }
    }

    const current = document.getElementById(`step${Math.min(stepNumber, 6)}`);
    if (current) {
        current.classList.add("active-step");
    }
}

function callBreachAPI(email) {
    fetch("/api/check-breach", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ email: email })
    })
    .then(async (response) => {
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || "Something went wrong during analysis.");
        }

        localStorage.setItem("leakshield_result", JSON.stringify(data));
        window.location.href = "/result";
    })
    .catch((error) => {
        const statusText = document.getElementById("status");
        statusText.textContent = "Error: " + error.message;
    });
}