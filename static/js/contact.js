(function() {
  'use strict';

  var popup = document.getElementById('success-popup');
  if (!popup) return;

  function closeSuccessPopup() {
    if (popup) popup.remove();
  }

  // Cerrar al click en overlay (fondo oscuro)
  var overlay = popup.querySelector('.fixed.inset-0.bg-black');
  if (overlay) overlay.addEventListener('click', closeSuccessPopup);

  // Cerrar al click en botón "Entendido"
  var buttons = popup.querySelectorAll('button');
  buttons.forEach(function(btn) {
    btn.addEventListener('click', closeSuccessPopup);
  });

  // Auto-cerrar a los 8 segundos
  setTimeout(closeSuccessPopup, 8000);
})();
