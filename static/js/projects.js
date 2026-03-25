(function() {
  'use strict';

  // --- Ajuste dinámico para 1 solo proyecto visible ---
  var grid = document.getElementById('projects-grid');
  if (grid) {

    // Limpiar clases de animación al terminar
    grid.addEventListener('animationend', function(e) {
      if (e.target.classList.contains('card-enter')) {
        e.target.classList.remove('card-enter');
        e.target.style.animationDelay = '';
      }
    });
  }

  // --- Contador de imágenes del carrusel ---
  var counter = document.getElementById('carousel-counter');
  var modal = document.getElementById('project-modal');
  var prev = document.getElementById('carousel-prev');
  var next = document.getElementById('carousel-next');
  if (!counter || !modal) return;

  var projectsDataEl = document.getElementById('projects-data');
  var projectsData = projectsDataEl ? JSON.parse(projectsDataEl.textContent) : {};
  var total = 1, current = 1;

  function update() { counter.textContent = current + ' / ' + total; }

  new MutationObserver(function() {
    if (!modal.classList.contains('hidden')) {
      var projectId = modal.dataset.currentProject;
      if (projectId && projectsData[projectId]) {
        total = projectsData[projectId].images.length;
      } else {
        total = 1;
      }
      current = 1;
      update();
    }
  }).observe(modal, { attributes: true, attributeFilter: ['class'] });

  if (prev) prev.addEventListener('click', function() {
    current = current <= 1 ? total : current - 1; update();
  });
  if (next) next.addEventListener('click', function() {
    current = current >= total ? 1 : current + 1; update();
  });
})();
