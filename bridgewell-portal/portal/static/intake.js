"use strict";
const form = document.getElementById("intake");
const result = document.getElementById("result");
form.addEventListener("submit", async event => {
  event.preventDefault();
  const files = form.elements.documents.files;
  if (files.length > 3 || [...files].some(f => f.size > 8 * 1024 * 1024)) {
    result.textContent = "Choose up to three files, each no larger than 8 MB.";
    return;
  }
  const button = form.querySelector("button");
  button.disabled = true;
  result.textContent = "Uploading and checking documents…";
  try {
    const body = new FormData(form);
    if (!files.length) body.delete("documents");
    const response = await fetch("/api/intake", {method: "POST", body, credentials: "same-origin"});
    const data = await response.json();
    if (!response.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Submission failed. Check the form.");
    result.textContent = "Submission received. Reference: " + data.reference;
    form.reset();
  } catch (error) {
    result.textContent = error.message || "Submission failed. Please try again.";
  } finally { button.disabled = false; }
});
