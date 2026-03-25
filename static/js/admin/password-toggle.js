/**
 * Password visibility toggle for admin login pages.
 * Loaded via Unfold SCRIPTS setting on all admin pages.
 * Only activates on pages with a #id_password input (login, password change).
 */
document.addEventListener('DOMContentLoaded', function () {
    var input = document.getElementById('id_password');
    if (!input) return;

    // Wrap input in a relative container for absolute positioning of the button
    var parent = input.parentNode;
    var wrapper = document.createElement('div');
    wrapper.style.position = 'relative';
    parent.insertBefore(wrapper, input);
    wrapper.appendChild(input);

    // Reserve space for the toggle button
    input.style.paddingRight = '44px';

    // Create toggle button with Material Symbols (already loaded by Unfold)
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'pwd-toggle-btn';
    btn.setAttribute('aria-label', 'Mostrar contraseña');
    btn.innerHTML =
        '<span class="material-symbols-outlined" style="font-size:20px">visibility</span>';
    wrapper.appendChild(btn);

    btn.addEventListener('click', function () {
        var isHidden = input.type === 'password';
        var icon = btn.querySelector('.material-symbols-outlined');

        input.type = isHidden ? 'text' : 'password';
        icon.textContent = isHidden ? 'visibility_off' : 'visibility';
        btn.setAttribute(
            'aria-label',
            isHidden ? 'Ocultar contraseña' : 'Mostrar contraseña'
        );
        input.focus();
    });
});
