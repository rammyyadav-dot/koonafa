const widget = document.querySelector('[data-dmc-wa]');
if (widget) {
  const trigger = widget.querySelector('summary');
  const closeButton = widget.querySelector('[data-dmc-wa-close]');

  function closeWidget() {
    widget.open = false;
    trigger.focus();
  }

  closeButton.hidden = false;
  closeButton.addEventListener('click', closeWidget);
  widget.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && widget.open) {
      event.preventDefault();
      closeWidget();
    }
  });
}
