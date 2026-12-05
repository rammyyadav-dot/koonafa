const form = document.getElementById("trade-roi");
const currency = new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR" });

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const values = new FormData(form);
  const opportunities = Number(values.get("opportunities"));
  const conversion = Number(values.get("conversion")) / 100;
  const retained = 1 - Number(values.get("cancellation")) / 100;
  const margin = Number(values.get("margin"));
  const cost = Number(values.get("costs"));
  const contribution = opportunities * conversion * retained * margin - cost;
  const output = form.querySelector("output");
  if (!Number.isFinite(contribution)) {
    output.value = "Enter smaller values to calculate the estimate.";
    return;
  }
  const roi = cost > 0 ? contribution / cost : null;
  const returnText = Number.isFinite(roi)
    ? new Intl.NumberFormat("en-IN", { style: "percent", maximumFractionDigits: 1 }).format(roi)
    : "unavailable with zero or unrepresentable investment";
  output.value = "Estimated net contribution: " + currency.format(contribution) + ". ROI: " + returnText + ".";

});
