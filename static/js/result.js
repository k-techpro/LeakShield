document.addEventListener("DOMContentLoaded", () => {
    const resultData = localStorage.getItem("leakshield_result");

    if (!resultData) {
        if (document.getElementById("resultBox")) {
            document.getElementById("resultBox").innerHTML = "<p>No scan result found.</p>";
        }

        if (document.getElementById("manualSteps")) {
            document.getElementById("manualSteps").innerHTML = "<li>No manual help available.</li>";
        }
        return;
    }

    const data = JSON.parse(resultData);

    if (document.getElementById("resultBox")) {
        renderResultPage(data);
    }

    if (document.getElementById("manualSteps")) {
        renderManualHelp(data);
    }
});

function renderResultPage(data) {
    const resultBox = document.getElementById("resultBox");
    const riskBox = document.getElementById("riskBox");
    const breachList = document.getElementById("breachList");

    if (!data.success) {
        resultBox.innerHTML = `<p>${data.message || "Unable to fetch result."}</p>`;
        return;
    }

    const modeText = data.mode === "real" ? "Real API Mode" : "Demo Mode";

    if (data.breach_found) {
        resultBox.innerHTML = `
            <h2>Breach Found</h2>
            <p><strong>Email:</strong> ${data.masked_email}</p>
            <p><strong>Mode:</strong> ${modeText}</p>
            <p><strong>Total Breaches:</strong> ${data.breach_count}</p>
        `;
    } else {
        resultBox.innerHTML = `
            <h2>No Known Breach Found</h2>
            <p><strong>Email:</strong> ${data.masked_email}</p>
            <p><strong>Mode:</strong> ${modeText}</p>
        `;
    }

    riskBox.innerHTML = `
        <h3>Risk Level: ${data.risk.level}</h3>
        <p>Risk Score: ${data.risk.score}</p>
        <p>Exposed Data: ${data.exposed_data.length ? data.exposed_data.join(", ") : "None"}</p>
    `;

    if (data.breach_found && data.breaches.length > 0) {
        let breachHTML = "<h3>Breach Details</h3>";

        data.breaches.forEach((breach) => {
            breachHTML += `
                <div style="margin: 20px auto; max-width: 700px; padding: 15px; border: 1px solid #00f2fe; border-radius: 10px;">
                    <p><strong>Name:</strong> ${breach.name}</p>
                    <p><strong>Domain:</strong> ${breach.domain}</p>
                    <p><strong>Date:</strong> ${breach.breach_date}</p>
                    <p><strong>Exposed Data:</strong> ${breach.data_classes.join(", ")}</p>
                    <p><strong>Description:</strong> ${breach.description}</p>
                </div>
            `;
        });

        breachHTML += "<h3>Recommended Safety Steps</h3><ul>";

        data.safety_steps.forEach((step) => {
            breachHTML += `<li style="margin: 10px 0;">${step}</li>`;
        });

        breachHTML += "</ul>";
        breachList.innerHTML = breachHTML;
    } else {
        breachList.innerHTML = `
            <h3>Conclusion</h3>
            <p>No known public breach was found for this email in the current check.</p>
            <p>You should still use a strong password and enable 2FA for safety.</p>
        `;
    }
}

function secure() {
    window.location.href = "/manual-help";
}

function renderManualHelp(data) {
    const manualSteps = document.getElementById("manualSteps");

    if (!data.manual_help || data.manual_help.length === 0) {
        manualSteps.innerHTML = "<li>No manual protection steps available.</li>";
        return;
    }

    let html = "";
    data.manual_help.forEach((step) => {
        html += `<li style="margin: 12px 0;">${step}</li>`;
    });

    manualSteps.innerHTML = html;
}