const form = document.querySelector("#request-form"),
  send = document.querySelector("#send"),
  viewer = document.querySelector("#response-viewer"),
  responseTitle = document.querySelector("#response-title"),
  responseMeta = document.querySelector("#response-meta");

// Cat meme images for reactions
const catImages = {
  blep: "/assets/img/cat-blep.png",
  hi:   "/assets/img/cat-hi.png",
  cute: "/assets/img/cat-cute.png"
};

// Tab switching
document.querySelectorAll(".tabs button").forEach(tab =>
  tab.onclick = () => {
    document.querySelectorAll(".tabs button,.tab-panel").forEach(x => x.classList.remove("active"));
    tab.classList.add("active");
    document.querySelector(`[data-panel="${tab.dataset.tab}"]`).classList.add("active");
  }
);

function parse(value, name) {
  if (!value.trim()) return null;
  try { return JSON.parse(value); }
  catch { throw Error(`${name} must contain valid JSON.`); }
}

// Get a human-friendly status text
function statusText(code) {
  const map = {
    200: "OK", 201: "Created", 204: "No Content",
    301: "Moved Permanently", 302: "Found", 304: "Not Modified",
    400: "Bad Request", 401: "Unauthorized", 403: "Forbidden",
    404: "Not Found", 405: "Method Not Allowed", 408: "Request Timeout",
    418: "I'm a Teapot", 422: "Unprocessable Entity", 429: "Too Many Requests",
    500: "Internal Server Error", 502: "Bad Gateway", 503: "Service Unavailable"
  };
  return map[code] || "";
}

// Cat reactions keyed by status range
const reactions = {
  "2xx": [
    { img: "hi",   text: "Purrfect response!",      sub: "Everything came back just right." },
    { img: "cute", text: "Meow-velous! It worked!",  sub: "The server is happy to see you." },
    { img: "blep", text: "Nailed it. Blep.",         sub: "Smooth like a cat nap." },
  ],
  "3xx": [
    { img: "cute", text: "Redirected!",              sub: "The cat moved to a sunnier spot." },
    { img: "hi",   text: "Follow the cat…",          sub: "It went somewhere else." },
  ],
  "4xx": [
    { img: "blep", text: "Oops... blep.",            sub: "That request didn't land right." },
    { img: "cute", text: "Cat stares in confusion.", sub: "The server said no." },
  ],
  "5xx": [
    { img: "blep", text: "Server cat tripped.",      sub: "It knocked something off the table." },
    { img: "cute", text: "Internal cat error.",      sub: "The server is having a moment." },
  ],
  "fail": [
    { img: "blep", text: "Couldn't connect.",        sub: "The cat lost the signal." },
    { img: "hi",   text: "Hi... it broke.",          sub: "Something went very wrong." },
    { img: "cute", text: "No response at all.",      sub: "The server ghosted us." },
  ]
};

function getReaction(httpCode, curlSuccess) {
  let pool;
  if (!curlSuccess || httpCode === null) pool = reactions["fail"];
  else if (httpCode < 300) pool = reactions["2xx"];
  else if (httpCode < 400) pool = reactions["3xx"];
  else if (httpCode < 500) pool = reactions["4xx"];
  else pool = reactions["5xx"];
  return pool[Math.floor(Math.random() * pool.length)];
}

// Show loading state — clears old response immediately
function showLoading() {
  responseTitle.textContent = "Sending request…";
  responseMeta.textContent = "waiting";
  viewer.innerHTML = `
    <div class="empty">
      <img src="${catImages.cute}" alt="Waiting cat" class="empty-cat loading-spin">
      <p>Fetching your response…</p>
      <span>Hang tight, the cat is on it!</span>
    </div>
  `;
}

// Build the response view with status code, cat reaction, and body
function showResponse(result) {
  const httpCode = result.http_status ?? null;
  const reaction = getReaction(httpCode, result.success);

  // Title
  if (result.success && httpCode && httpCode < 400) {
    responseTitle.textContent = "Request completed";
  } else if (result.success) {
    responseTitle.textContent = "Request returned an error";
  } else {
    responseTitle.textContent = "Request failed";
  }

  // Meta — show HTTP status code + curl return code
  let metaParts = [];
  if (httpCode) metaParts.push(`${httpCode} ${statusText(httpCode)}`);
  metaParts.push(`curl ${result.return_code ?? "timeout"}`);
  responseMeta.textContent = metaParts.join(" · ");

  // Status badge class
  let badgeClass = "badge-success";
  if (!httpCode) badgeClass = "badge-error";
  else if (httpCode >= 500) badgeClass = "badge-error";
  else if (httpCode >= 400) badgeClass = "badge-warn";
  else if (httpCode >= 300) badgeClass = "badge-info";

  // Build viewer HTML
  viewer.innerHTML = `
    <div class="response-header">
      <div class="cat-reaction">
        <img src="${catImages[reaction.img]}" alt="cat reaction">
        <div class="reaction-text">
          <strong>${reaction.text}</strong>
          <small>${reaction.sub}</small>
        </div>
      </div>
      ${httpCode ? `<span class="status-badge ${badgeClass}">${httpCode} ${statusText(httpCode)}</span>` : ''}
    </div>
    <pre class="response-content"></pre>
  `;
  viewer.querySelector("pre").textContent =
    result.stdout || result.stderr || "No response body.";
}

// Show error
function showError(error) {
  const reaction = getReaction(null, false);
  responseTitle.textContent = "Something went wrong";
  responseMeta.textContent = "error";

  viewer.innerHTML = `
    <div class="response-header">
      <div class="cat-reaction">
        <img src="${catImages[reaction.img]}" alt="cat reaction">
        <div class="reaction-text">
          <strong>${reaction.text}</strong>
          <small>${error.message}</small>
        </div>
      </div>
      <span class="status-badge badge-error">ERROR</span>
    </div>
    <pre class="response-content"></pre>
  `;
  viewer.querySelector("pre").textContent = error.message;
}

// Form submission
form.onsubmit = async event => {
  event.preventDefault();
  send.disabled = true;
  send.textContent = "Sending…";

  // ★ Clear old response immediately
  showLoading();

  try {
    const body = document.querySelector("#body").value,
      payload = {
        method: method.value,
        url: url.value,
        headers: parse(headers.value, "Headers"),
        query_params: parse(params.value, "Query parameters"),
        body: body || null,
        content_type: body ? document.querySelector("#content-type").value : null
      };

    const response = await fetch("/requests", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    }),
      result = await response.json();

    showResponse(result);

  } catch (error) {
    showError(error);
  } finally {
    send.disabled = false;
    send.textContent = "Send ↗";
  }
};
