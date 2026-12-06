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
})();
