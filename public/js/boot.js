// Let the page paint its static opening before starting the 3D bundle.
(() => {
  const root = document.documentElement;
  let started = false;

  function start() {
    if (started) return;
    started = true;
    const script = document.createElement("script");
    script.src = "js/site.js";
    script.onload = () => {
      if (!("__air" in window)) {
        fallback();
        return;
      }
      // The scene's first animation frame runs before the static cover is removed.
      requestAnimationFrame(() => root.classList.remove("booting"));
    };
    function fallback() {
      root.classList.remove("booting");
      root.classList.add("flat", "nostage");
    }
    script.onerror = fallback;
    document.head.appendChild(script);
  }

  requestAnimationFrame(() => setTimeout(start, 0));
  // Background tabs may not receive animation frames.
  setTimeout(start, 150);
})();
