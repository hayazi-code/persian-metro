/* Public configuration only: responder URL and public Web Analytics site token.
   Never put a response sheet URL, API token, credentials, or private data here. */
(() => {
  "use strict";
  const config = Object.freeze({feedbackUrl: "https://docs.google.com/forms/d/e/1FAIpQLScAa49Q1wiiyat6GW2B4q6LgH6wosc7k3gJrh9b-X54F5UEHA/viewform", analyticsSiteToken: "dfb18c0bdcc64dac8ec37d0c0706d378"});
  const consentKey = "metro-anonymous-analytics-v1";
  const validFeedback = value => {
    try {
      const u = new URL(value);
      return u.protocol === "https:" && (
        (u.hostname === "docs.google.com" && /^\/forms\/d\/(?:e\/)?[\w-]+\/viewform\/?$/.test(u.pathname)) ||
        (u.hostname === "forms.gle" && /^\/[\w-]+\/?$/.test(u.pathname))
      ) && !u.username && !u.password && !u.search && !u.hash ? u.href : "";
    } catch (_) { return ""; }
  };
  const feedback = validFeedback(config.feedbackUrl);
  const token = /^[a-f0-9]{32}$/i.test(config.analyticsSiteToken) ? config.analyticsSiteToken : "";
  function permitted() {
    try {
      return navigator.globalPrivacyControl !== true && navigator.doNotTrack !== "1" &&
        localStorage.getItem(consentKey) !== "no";
    } catch (_) { return false; }
  }
  function enableAnalytics() {
    if (!token || !permitted() || location.hostname !== "hayazi-code.github.io" ||
        !location.pathname.startsWith("/persian-metro/") || document.getElementById("metro-analytics-beacon")) return;
    const script = document.createElement("script");
    script.id = "metro-analytics-beacon";
    script.type = "module";
    script.src = "https://static.cloudflareinsights.com/beacon.min.js";
    script.dataset.cfBeacon = JSON.stringify({token, spa: false});
    script.referrerPolicy = "no-referrer";
    document.head.append(script);
  }
  function mount(settings) {
    if (!settings || settings.querySelector("#metro-audience")) return;
    if (!feedback && !token) return;
    const section = document.createElement("section");
    section.id = "metro-audience";
    section.dir = "rtl";
    section.style.cssText = "border-top:1px solid var(--edge);margin-top:14px;padding-top:12px;display:grid;gap:8px";
    const heading = document.createElement("h3");
    heading.textContent = "بازخورد و حریم خصوصی";
    heading.style.margin = "0";
    section.append(heading);
    if (feedback) {
      const a = document.createElement("a");
      a.id = "metro-feedback-link";
      a.href = feedback;
      a.target = "_blank";
      a.rel = "noopener noreferrer";
      a.textContent = "ارسال بازخورد";
      a.style.cssText = "min-height:44px;display:flex;align-items:center;color:inherit";
      const note = document.createElement("p");
      note.className = "creative-intro";
      note.textContent = "فرم بازخورد در گوگل باز می‌شود. نیازی به نوشتن نام یا اطلاعات شخصی نیست. پاسخ‌ها برای بررسی به دست گردانندهٔ نقشه می‌رسند و عمومی نیستند.";
      section.append(a, note);
    }
    if (token) {
      const label = document.createElement("label");
      label.htmlFor = "metro-analytics-consent";
      label.textContent = "مشارکت در آمار بازدید";
      const input = document.createElement("input");
      input.type = "checkbox";
      input.id = "metro-analytics-consent";
      input.checked = permitted();
      input.disabled = navigator.globalPrivacyControl === true || navigator.doNotTrack === "1";
      label.append(input);
      const note = document.createElement("p");
      note.className = "creative-intro";
      note.textContent = "آمار کلی بازدید و کارایی صفحه به‌طور پیش‌فرض از طریق کلادفلر گردآوری می‌شود. موقعیت مکانی دقیق و پاسخ‌های بازخورد به این سامانه فرستاده نمی‌شود. با برداشتن تیک، گردآوری برای بازدیدهای بعدی متوقف می‌شود. تنظیمات حریم خصوصی مرورگر نیز رعایت می‌شود.";
      input.addEventListener("change", () => {
        try { localStorage.setItem(consentKey, input.checked ? "yes" : "no"); }
        catch (_) { input.checked = false; return; }
        if (input.checked) enableAnalytics();
        else if (document.getElementById("metro-analytics-beacon")) location.reload();
      });
      section.append(label, note);
    }
    settings.append(section);
  }
  enableAnalytics();
  if (!feedback && !token) return;
  const ready = () => {
    const current = document.getElementById("creative-settings");
    if (current) { mount(current); return; }
    const observer = new MutationObserver(() => {
      const settings = document.getElementById("creative-settings");
      if (settings) { observer.disconnect(); mount(settings); }
    });
    observer.observe(document.body, {childList:true, subtree:true});
    window.setTimeout(() => observer.disconnect(), 60000);
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", ready, {once:true});
  else ready();
})();
