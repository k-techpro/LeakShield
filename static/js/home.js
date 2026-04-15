function analyze() {
    const emailInput = document.getElementById("email");
    const errorBox = document.getElementById("error");

    const email = emailInput.value.trim();

    errorBox.textContent = "";

    if (!email) {
        errorBox.textContent = "Please enter your email address.";
        return;
    }

    if (!email.includes("@") || !email.includes(".")) {
        errorBox.textContent = "Please enter a valid email address.";
        return;
    }

    localStorage.setItem("leakshield_email", email);
    window.location.href = "/analysis";
}