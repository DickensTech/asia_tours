document.addEventListener('DOMContentLoaded', function () {
  // Graceful fallback when external tour images cannot load offline
  document.querySelectorAll('img[data-fallback-hide]').forEach(function (img) {
    img.addEventListener('error', function () {
      img.style.display = 'none';
    });
  });

  // Live booking price calculator on Tour Detail and Booking pages
  var bookingWidget = document.querySelector('[data-booking-calculator]');
  if (bookingWidget) {
    var basePrice = parseInt(bookingWidget.dataset.basePrice || '0', 10);
    var departureSelect = bookingWidget.querySelector('select[name="departure"]');
    var travelersInput = bookingWidget.querySelector('input[name="travelers"]');
    var unitPriceDisplay = bookingWidget.querySelector('[data-unit-price]');
    var travelerCountDisplay = bookingWidget.querySelector('[data-traveler-count]');
    var totalPriceDisplay = bookingWidget.querySelector('[data-total-price]');

    function updateEstimate() {
      var unitPrice = basePrice;
      if (departureSelect && departureSelect.selectedOptions.length > 0) {
        var opt = departureSelect.selectedOptions[0];
        if (opt.dataset.price) {
          unitPrice = parseInt(opt.dataset.price, 10) || basePrice;
        }
      }
      var travelers = Math.max(1, Math.min(20, parseInt((travelersInput && travelersInput.value) || '1', 10) || 1));
      var total = unitPrice * travelers;

      if (unitPriceDisplay) unitPriceDisplay.textContent = '$' + unitPrice.toLocaleString();
      if (travelerCountDisplay) travelerCountDisplay.textContent = travelers;
      if (totalPriceDisplay) totalPriceDisplay.textContent = '$' + total.toLocaleString();
    }

    if (departureSelect) departureSelect.addEventListener('change', updateEstimate);
    if (travelersInput) travelersInput.addEventListener('input', updateEstimate);
    updateEstimate();
  }

  // Expand / collapse all itinerary accordion panels
  var toggleAllBtn = document.querySelector('[data-toggle-itinerary]');
  if (toggleAllBtn) {
    var expanded = false;
    toggleAllBtn.addEventListener('click', function () {
      expanded = !expanded;
      document.querySelectorAll('#itineraryAccordion .accordion-collapse').forEach(function (panel) {
        if (window.bootstrap && window.bootstrap.Collapse) {
          var instance = window.bootstrap.Collapse.getOrCreateInstance(panel, { toggle: false });
          if (expanded) {
            instance.show();
          } else {
            instance.hide();
          }
        }
      });
      toggleAllBtn.textContent = expanded ? 'Collapse all days' : 'Expand all days';
    });
  }
});
