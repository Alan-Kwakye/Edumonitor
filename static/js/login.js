const passwordInput = document.getElementById('password');
const togglePassword = document.getElementById('togglePassword');
const passwordIcon = document.getElementById('passwordIcon');

togglePassword.addEventListener('click', function () {

    if (passwordInput.type === 'password') {

        passwordInput.type = 'text';

        passwordIcon.src = '/static/icons/hide.svg';

        togglePassword.setAttribute(
            'aria-label',
            'Hide password'
        );

    } else {

        passwordInput.type = 'password';

        passwordIcon.src = '/static/icons/eye.svg';

        togglePassword.setAttribute(
            'aria-label',
            'Show password'
        );

    }

});