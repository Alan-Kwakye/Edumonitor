document.addEventListener('DOMContentLoaded', function () {

    /*
     * Page entrance animation
     */
    const pageContent = document.querySelector('main');

    if (pageContent) {
        pageContent.classList.add('page-enter');
    }


    /*
     * Form loading states
     */
    const forms = document.querySelectorAll('form');

    forms.forEach(function (form) {

        form.addEventListener('submit', function () {

            const submitButton = form.querySelector(
                'button[type="submit"]'
            );

            if (!submitButton) {
                return;
            }

            /*
             * Prevent the button from being clicked
             * multiple times while the request is processing.
             */
            submitButton.disabled = true;

            /*
             * Save the original button contents
             * so we can replace it with the loading state.
             */
            const originalContent = submitButton.innerHTML;

            submitButton.dataset.originalContent = originalContent;

            submitButton.innerHTML = `
                <span class="loading-spinner"></span>
                <span>Processing...</span>
            `;

        });

    });

});


/*
 * Navigation loading states
 */
const navigationLinks = document.querySelectorAll(
    'a[href]:not([target="_blank"])'
);

navigationLinks.forEach(function (link) {

    link.addEventListener('click', function (event) {

        /*
         * Ignore links that should not trigger
         * a loading state.
         */
        if (
            event.ctrlKey ||
            event.shiftKey ||
            event.metaKey ||
            event.altKey
        ) {
            return;
        }

        const href = link.getAttribute('href');

        if (
            !href ||
            href.startsWith('#') ||
            href.startsWith('javascript:') ||
            link.classList.contains('no-loading')
        ) {
            return;
        }

        /*
         * Add a subtle loading state to the page.
         */
        document.body.classList.add('navigation-loading');

    });

});



document.addEventListener('DOMContentLoaded', () => {
    const input = document.getElementById('student-search');
    const container = document.getElementById('student-table-container');

    if (!input || !container) return;

    let timer;
    let controller;

    input.addEventListener('input', () => {
        clearTimeout(timer);

        timer = setTimeout(async () => {
            controller?.abort();
            controller = new AbortController();

            const url = new URL(
                input.dataset.searchUrl,
                window.location.origin
            );

            url.searchParams.set('q', input.value.trim());

            try {
                const response = await fetch(url, {
                    headers: {
                        'X-Requested-With': 'XMLHttpRequest'
                    },
                    signal: controller.signal
                });

                if (!response.ok) {
                    throw new Error('Failed to fetch students.');
                }

                const data = await response.json();
                container.innerHTML = data.html;
            } catch (error) {
                if (error.name !== 'AbortError') {
                    console.error('Student search failed:', error);
                }
            }
        }, 250);
    });
});


document.addEventListener('DOMContentLoaded', () => {
    const input = document.getElementById('admin-student-search');
    const container = document.getElementById('admin-student-table');

    if (!input || !container) return;

    let timer;
    let controller;

    async function searchStudents() {
        controller?.abort();
        controller = new AbortController();

        const url = new URL(
            input.dataset.searchUrl,
            window.location.origin
        );

        url.searchParams.set('q', input.value.trim());

        try {
            const response = await fetch(url, {
                headers: {
                    'X-Requested-With': 'XMLHttpRequest'
                },
                signal: controller.signal
            });

            if (!response.ok) {
                throw new Error(`Search failed: ${response.status}`);
            }

            const data = await response.json();
            container.innerHTML = data.html;
        } catch (error) {
            if (error.name !== 'AbortError') {
                console.error('Admin student search failed:', error);
            }
        }
    }

    input.addEventListener('input', () => {
        clearTimeout(timer);
        timer = setTimeout(searchStudents, 250);
    });
});


document.addEventListener('DOMContentLoaded', () => {
    const messages = document.querySelectorAll('.django-message');

    messages.forEach((message) => {
        const dismiss = () => {
            message.classList.add('opacity-0', '-translate-y-2');

            setTimeout(() => {
                message.remove();

                const container = document.getElementById('django-messages');

                if (container && container.children.length === 0) {
                    container.remove();
                }
            }, 300);
        };

        const dismissButton = message.querySelector('.dismiss-message');

        dismissButton?.addEventListener('click', dismiss);

        // Automatically dismiss after 4 seconds.
        setTimeout(dismiss, 4000);
    });
});


document.addEventListener("DOMContentLoaded", () => {
    const searchInput = document.getElementById("admin-lecturer-search");
    const tableContainer = document.getElementById(
        "admin-lecturer-table"
    );

    if (!searchInput || !tableContainer) return;

    let debounceTimer;
    let controller;

    async function searchLecturers() {
        const query = searchInput.value.trim();

        if (controller) {
            controller.abort();
        }

        controller = new AbortController();

        tableContainer.style.opacity = "0.5";

        try {
            const url = new URL(
                "/lecturers/search/",
                window.location.origin
            );

            url.searchParams.set("q", query);

            const response = await fetch(url, {
                headers: {
                    "X-Requested-With": "XMLHttpRequest"
                },
                signal: controller.signal
            });

            if (!response.ok) {
                throw new Error("Unable to search lecturers.");
            }

            const data = await response.json();
            tableContainer.innerHTML = data.html;

        } catch (error) {
            if (error.name !== "AbortError") {
                console.error("Lecturer search failed:", error);
            }
        } finally {
            tableContainer.style.opacity = "1";
        }
    }

    searchInput.addEventListener("input", () => {
        clearTimeout(debounceTimer);

        debounceTimer = setTimeout(searchLecturers, 250);
    });
});
