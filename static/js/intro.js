document.addEventListener("DOMContentLoaded", () => {
    const startBtn = document.getElementById("startBtn");
    const vault = document.getElementById("vault");

    if (startBtn && vault) {
        startBtn.addEventListener("click", () => {
            vault.classList.add("unlock");

            setTimeout(() => {
                window.location.href = "/home";
            }, 1200);
        });
    }
});