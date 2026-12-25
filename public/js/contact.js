(() => {
  const form = document.getElementById("form");
  const note = document.getElementById("note");
  const submit = form.querySelector('[type="submit"]');
  const originalLabel = submit.textContent;

  function details() {
    return Object.fromEntries(new FormData(form).entries());
  }

  function valid() {
    for (const field of [form.elements.name, form.elements.email, form.elements.msg]) {
      if (!field.value.trim() || !field.checkValidity()) {
        field.reportValidity();
        field.focus();
        note.textContent = "Please complete your name, email and message.";
        return false;
      }
    }
    return true;
  }

  form.addEventListener("submit", async event => {
    event.preventDefault();
    if (!valid()) return;
    const endpoint = form.getAttribute("action");
    if (!endpoint || endpoint.includes("YOUR_FORM_ID")) {
      note.textContent = "Contact form setup is pending. Please email ceo@ragasgroups.com directly.";
      return;
    }
    submit.disabled = true;
    submit.textContent = "Sending…";
    note.textContent = "";
    try {
      const data = details();
      data._subject = `[Ragas Aerospace] ${data.topic} — ${data.name}`;
      const response = await fetch(endpoint, {
        method: "POST",
        headers: {"Content-Type": "application/json", "Accept": "application/json"},
        body: JSON.stringify(data)
      });
      if (!response.ok) throw new Error("Delivery failed");
      form.reset();
      note.textContent = "Your message was sent. Thank you for contacting us.";
    } catch {
      note.textContent = "Your message could not be sent. Please try again or copy it and email ceo@ragasgroups.com.";
    } finally {
      submit.disabled = false;
      submit.textContent = originalLabel;
    }
  });

  document.getElementById("copy").addEventListener("click", async () => {
    if (!valid()) return;
    const data = details();
    const message = `To: ceo@ragasgroups.com\nSubject: ${data.topic} — ${data.name}\n\n${data.msg}\n\n${data.name}\n${data.email}\n${data.org || ""}`;
    try {
      await navigator.clipboard.writeText(message);
      note.textContent = "Message copied.";
    } catch {
      const area = document.createElement("textarea");
      area.value = message;
      document.body.appendChild(area);
      area.select();
      const copied = document.execCommand("copy");
      area.remove();
      note.textContent = copied ? "Message copied." : "Copy failed. Please email ceo@ragasgroups.com directly.";
    }
  });
})();
