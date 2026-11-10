/* Add this script from your Memora HTTPS origin to the KTP MkDocs extra_javascript.
   The cross-origin iframe exposes only the published-wiki assistant. */
(() => {
  const script = document.currentScript;
  if (!script || document.getElementById("memora-ktp-assistant")) return;
  const origin = new URL(script.src).origin;
  const wrapper = document.createElement("div");
  wrapper.id = "memora-ktp-assistant";
  const root = wrapper.attachShadow({ mode: "closed" });
  const style = document.createElement("style");
  style.textContent =
    ":host{position:fixed;bottom:24px;right:24px;z-index:10000;font-family:system-ui}button{border:0;border-radius:24px;padding:13px 20px;background:#245b47;color:white;font:600 14px system-ui;cursor:pointer;box-shadow:0 4px 18px #1233}iframe{display:block;width:min(390px,calc(100vw - 32px));height:min(660px,calc(100dvh - 120px));border:1px solid #d7e1d4;border-radius:14px;margin-bottom:12px;box-shadow:0 10px 40px #1233;background:white}iframe[hidden]{display:none}";
  const frame = document.createElement("iframe");
  frame.title = "KTP wiki assistant";
  frame.hidden = true;
  frame.referrerPolicy = "no-referrer";
  frame.setAttribute(
    "sandbox",
    "allow-scripts allow-same-origin allow-popups allow-popups-to-escape-sandbox",
  );
  const button = document.createElement("button");
  button.textContent = "✳ Ask the playbook";
  button.setAttribute("aria-expanded", "false");
  button.addEventListener("click", () => {
    if (!frame.src) frame.src = origin + "/ktp/assistant";
    frame.hidden = !frame.hidden;
    button.setAttribute("aria-expanded", String(!frame.hidden));
    button.textContent = frame.hidden
      ? "✳ Ask the playbook"
      : "Close assistant";
  });
  root.append(style, frame, button);
  document.body.append(wrapper);
})();
