// Simple tab switcher script
document.addEventListener('DOMContentLoaded', function () {
    const ongoingTab = document.getElementById('ongoing-tab');
    const previousTab = document.getElementById('previous-tab');
    const ongoingPane = document.getElementById('ongoing');
    const previousPane = document.getElementById('previous');

    console.log('Tab elements:', { ongoingTab, previousTab, ongoingPane, previousPane });

    if (ongoingTab && previousTab && ongoingPane && previousPane) {
        ongoingTab.addEventListener('click', function (e) {
            e.preventDefault();
            console.log('Ongoing tab clicked');

            // Update tabs
            ongoingTab.classList.add('active');
            previousTab.classList.remove('active');

            // Update panes
            ongoingPane.classList.add('show', 'active');
            previousPane.classList.remove('show', 'active');
        });

        previousTab.addEventListener('click', function (e) {
            e.preventDefault();
            console.log('Previous tab clicked');

            // Update tabs
            previousTab.classList.add('active');
            ongoingTab.classList.remove('active');

            // Update panes
            previousPane.classList.add('show', 'active');
            ongoingPane.classList.remove('show', 'active');
        });
    } else {
        console.error('Tab elements not found!');
    }
});
