// STR Restaurant - Simple Client-Side Helpers

function toggleMobileMenu() {
    const navLinks = document.getElementById("navLinks");
    if (navLinks) {
        navLinks.classList.toggle("open");
    }
}

// Toggle Online Payment Demo Fields on Checkout Page
function togglePaymentDemo() {
    const onlineRadio = document.getElementById("pay_online");
    const demoBox = document.getElementById("demoPaymentBox");
    if (!demoBox || !onlineRadio) return;
    demoBox.style.display = onlineRadio.checked ? "block" : "none";
}

// Fetch available tables on Reservation Page
async function fetchAvailableTables() {
    const dateEl = document.getElementById("res_date");
    const timeEl = document.getElementById("res_time");
    const purposeEl = document.getElementById("res_purpose");
    const guestsEl = document.getElementById("res_guests");
    const tableSelect = document.getElementById("res_table_id");
    const tableInfo = document.getElementById("availableTablesInfo");

    if (!purposeEl || !tableSelect || !tableInfo) return;

    const params = new URLSearchParams({
        date: dateEl ? dateEl.value : "",
        time_slot: timeEl ? timeEl.value : "",
        purpose: purposeEl.value,
        guests: guestsEl ? guestsEl.value : "2"
    });

    try {
        const res = await fetch(`/api/available-tables?${params.toString()}`);
        const tables = await res.json();

        tableSelect.innerHTML = "";
        if (tables.length === 0) {
            tableSelect.innerHTML = '<option value="">No tables available</option>';
            tableInfo.innerHTML = '<p style="color:#800020;">No tables available for this selection. Try another time slot or purpose.</p>';
            return;
        }

        let infoHtml = "<ul style='padding-left:1.2rem;'>";
        tables.forEach(t => {
            const opt = document.createElement("option");
            opt.value = t.id;
            opt.textContent = `${t.table_number} (${t.capacity} Seats) - ${t.arrangement}`;
            tableSelect.appendChild(opt);
            infoHtml += `<li><strong>${t.table_number}</strong> (${t.capacity} seats): ${t.arrangement}</li>`;
        });
        infoHtml += "</ul>";
        tableInfo.innerHTML = infoHtml;
    } catch (err) {
        console.error("Failed to fetch tables:", err);
    }
}

document.addEventListener("DOMContentLoaded", () => {
    togglePaymentDemo();
    const resFields = ["res_date", "res_time", "res_purpose", "res_guests"];
    if (document.getElementById("res_purpose")) {
        fetchAvailableTables();
        resFields.forEach(id => {
            const el = document.getElementById(id);
            if (el) el.addEventListener("change", fetchAvailableTables);
        });
    }
});
