(() => {
  const directory = document.querySelector("[data-dubai-directory]");
  if (!directory) return;

  const tabList = directory.querySelector(".dubai-service-tabs");
  const tabs = Array.from(tabList.querySelectorAll("[data-dubai-tab]"));
  const panels = tabs.map(tab => document.getElementById(`dubai-panel-${tab.dataset.dubaiTab}`));

  function select(index, moveFocus = false) {
    tabs.forEach((tab, position) => {
      const active = position === index;
      tab.setAttribute("aria-selected", String(active));
      tab.tabIndex = active ? 0 : -1;
      panels[position].hidden = !active;
    });
    if (moveFocus) tabs[index].focus();
  }

  tabList.setAttribute("role", "tablist");
  tabs.forEach((tab, index) => {
    tab.setAttribute("role", "tab");
    tab.setAttribute("aria-controls", panels[index].id);
    panels[index].setAttribute("role", "tabpanel");
    panels[index].setAttribute("aria-labelledby", tab.id);
    tab.addEventListener("click", () => select(index));
    tab.addEventListener("keydown", event => {
      const positions = {
        ArrowRight: (index + 1) % tabs.length,
        ArrowLeft: (index + tabs.length - 1) % tabs.length,
        Home: 0,
        End: tabs.length - 1,
      };
      if (!(event.key in positions)) return;
      event.preventDefault();
      select(positions[event.key], true);
    });
  });
  select(0);
  tabList.hidden = false;

  const journey = directory.closest(".dubai-journey");
  const motion = window.matchMedia("(prefers-reduced-motion: reduce)");
  if (!journey || motion.matches) return;

  const progress = document.createElement("div");
  progress.className = "dubai-route-progress";
  progress.setAttribute("aria-hidden", "true");
  const trail = document.createElement("span");
  progress.append(trail);
  journey.prepend(progress);

  let pending = false;
  function updateRoute() {
    const bounds = journey.getBoundingClientRect();
    const distance = bounds.height - window.innerHeight;
    const fraction = distance > 0 ? Math.min(1, Math.max(0, -bounds.top / distance)) : 0;
    trail.style.width = `${fraction * 100}%`;
    pending = false;
  }

  function queueRouteUpdate() {
    if (pending) return;
    pending = true;
    window.requestAnimationFrame(updateRoute);
  }

  updateRoute();
  window.addEventListener("scroll", queueRouteUpdate, { passive: true });
  window.addEventListener("resize", queueRouteUpdate);
  if ("ResizeObserver" in window) new ResizeObserver(queueRouteUpdate).observe(journey);

  if ("IntersectionObserver" in window && "animate" in Element.prototype) {
    const arrivals = new IntersectionObserver(entries => {
      entries.forEach(({ target, isIntersecting }) => {
        if (!isIntersecting) return;
        arrivals.unobserve(target);
        if (motion.matches) return;
        target.animate(
          [{ opacity: 0.9, transform: "translateY(8px)" }, { opacity: 1, transform: "translateY(0)" }],
          { duration: 340, easing: "ease-out" }
        );
      });
    }, { threshold: 0.35 });
    journey.querySelectorAll(".section-title, #contact h2").forEach(heading => arrivals.observe(heading));
  }
})();
