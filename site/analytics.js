// Loads GA4 with the configured ID and sends one sign-up event per successful Kit sign-up.
(function () {
  var cfg = window.SITE_CONFIG || {};
  window.dataLayer = window.dataLayer || [];
  window.gtag = function () { window.dataLayer.push(arguments); };
  gtag("js", new Date());
  gtag("config", cfg.ga4MeasurementId);
  var s = document.createElement("script");
  s.async = true;
  s.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(cfg.ga4MeasurementId);
  document.head.appendChild(s);

  function params() {
    var q = new URLSearchParams(window.location.search);
    return { method: "kit_form", campaign: q.get("utm_campaign") || "(none)", content: q.get("utm_content") || "(none)" };
  }

  document.addEventListener("DOMContentLoaded", function () {
    var form = document.getElementById("signup");
    var msg = document.getElementById("signup-message");
    if (!form) return;
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var button = form.querySelector("button");
      button.disabled = true;
      var body = new FormData(form);
      fetch("https://app.kit.com/forms/" + encodeURIComponent(cfg.kitFormId) + "/subscriptions", {
        method: "POST", body: body, headers: { Accept: "application/json" }
      }).then(function (res) {
        if (!res.ok) throw new Error("Kit returned " + res.status);
        gtag("event", cfg.signUpEvent, params());
        form.hidden = true;
        msg.textContent = "Check your inbox: the checklist is on its way. Confirm your email to receive it.";
      }).catch(function () {
        button.disabled = false;
        msg.textContent = "That did not go through. Please try again in a minute.";
      });
    });
  });
})();
