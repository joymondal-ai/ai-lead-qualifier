/*!
 * AI Lead Qualifier - embeddable lead form.
 * Drop on any website:
 *   <div id="lead-form"></div>
 *   <script src="https://YOUR-SERVER/static/lead-widget.js"
 *           data-target="#lead-form"
 *           data-endpoint="https://YOUR-SERVER/api/leads"></script>
 */
(function () {
  var script = document.currentScript;
  var target = document.querySelector((script && script.dataset.target) || "#lead-form");
  var endpoint = (script && script.dataset.endpoint) || "/api/leads";
  var accent = (script && script.dataset.color) || "#4f46e5";
  if (!target) return;

  var css =
    ".alq-form{display:grid;gap:12px;font:15px/1.4 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}" +
    ".alq-row{display:grid;grid-template-columns:1fr 1fr;gap:12px}" +
    "@media(max-width:560px){.alq-row{grid-template-columns:1fr}}" +
    ".alq-form label{display:grid;gap:4px;font-size:13px;color:#475569}" +
    ".alq-form input,.alq-form select,.alq-form textarea{font:inherit;padding:10px 12px;border:1px solid #cbd5e1;border-radius:10px;width:100%;box-sizing:border-box}" +
    ".alq-form textarea{min-height:110px;resize:vertical}" +
    ".alq-form button{font:inherit;font-weight:600;padding:12px;border:0;border-radius:10px;color:#fff;background:" + accent + ";cursor:pointer}" +
    ".alq-form button:disabled{opacity:.6;cursor:wait}.alq-hp{position:absolute;left:-9999px}" +
    ".alq-msg{font-size:14px}.alq-ok{color:#15803d}.alq-err{color:#b91c1c}";
  var style = document.createElement("style");
  style.textContent = css;
  document.head.appendChild(style);

  target.innerHTML =
    '<form class="alq-form" novalidate>' +
    '<div class="alq-row"><label>Name *<input name="name" required maxlength="120" autocomplete="name"></label>' +
    '<label>Work email *<input name="email" type="email" required autocomplete="email"></label></div>' +
    '<div class="alq-row"><label>Company<input name="company" maxlength="160" autocomplete="organization"></label>' +
    '<label>Website<input name="website" maxlength="300" placeholder="https://"></label></div>' +
    '<div class="alq-row"><label>Budget<select name="budget"><option value="">Select...</option>' +
    "<option>Under $1,000</option><option>$1,000 - $3,000</option><option>$3,000 - $10,000</option><option>$10,000+</option></select></label>" +
    '<label>Timeline<select name="timeline"><option value="">Select...</option>' +
    "<option>ASAP</option><option>Within 1 month</option><option>1-3 months</option><option>Just exploring</option></select></label></div>" +
    '<label>What would you like to automate? *<textarea name="message" required maxlength="5000"></textarea></label>' +
    '<input class="alq-hp" name="hp" tabindex="-1" autocomplete="off" aria-hidden="true">' +
    '<button type="submit">Send</button><div class="alq-msg" role="status"></div></form>';

  var form = target.querySelector("form");
  var msg = form.querySelector(".alq-msg");
  var btn = form.querySelector("button");

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    msg.className = "alq-msg";
    msg.textContent = "";
    var data = {};
    new FormData(form).forEach(function (v, k) { if (String(v).trim()) data[k] = String(v).trim(); });
    if (!data.name || !data.email || !data.message) {
      msg.className = "alq-msg alq-err";
      msg.textContent = "Please fill in your name, email and message.";
      return;
    }
    data.source = data.source || window.location.hostname || "website";
    btn.disabled = true;
    btn.textContent = "Sending...";
    fetch(endpoint, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) })
      .then(function (r) { return r.json().then(function (j) { return { ok: r.ok, body: j }; }); })
      .then(function (res) {
        if (!res.ok) throw new Error(res.body && res.body.detail ? res.body.detail : "Please check the form and try again.");
        form.reset();
        msg.className = "alq-msg alq-ok";
        msg.textContent = "Thanks! We got your message and will reply shortly.";
      })
      .catch(function (err) {
        msg.className = "alq-msg alq-err";
        msg.textContent = typeof err.message === "string" ? err.message : "Something went wrong. Please try again.";
      })
      .finally(function () { btn.disabled = false; btn.textContent = "Send"; });
  });
})();
