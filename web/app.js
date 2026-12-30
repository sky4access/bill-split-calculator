const form = document.getElementById("split-form");
const statusEl = document.getElementById("status");
const resultEl = document.getElementById("result");
const submitButton = form.querySelector("button");

function money(value) {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
  }).format(value);
}

function setStatus(message, isError) {
  statusEl.hidden = !message;
  statusEl.textContent = message || "";
  statusEl.classList.toggle("error", Boolean(isError));
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  resultEl.hidden = true;

  const apiBaseUrl = window.BILL_SPLIT_API_BASE_URL;
  if (!apiBaseUrl) {
    setStatus("API URL is not configured. Deploy the stack or run the local server.", true);
    return;
  }

  const payload = {
    bill: Number(document.getElementById("bill").value),
    tipPercent: Number(document.getElementById("tipPercent").value),
    people: Number(document.getElementById("people").value),
  };

  submitButton.disabled = true;
  setStatus("Calculating…", false);

  try {
    const response = await fetch(`${apiBaseUrl.replace(/\/$/, "")}/split`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const body = await response.json();
    if (!response.ok) {
      throw new Error(body.error || "Calculation failed");
    }

    document.getElementById("tipAmount").textContent = money(body.tipAmount);
    document.getElementById("total").textContent = money(body.total);
    document.getElementById("perPerson").textContent = money(body.perPerson);
    resultEl.hidden = false;
    setStatus("", false);
  } catch (error) {
    setStatus(error.message, true);
  } finally {
    submitButton.disabled = false;
  }
});
