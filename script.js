const requestForm = document.getElementById('requestForm');
const formMessage = document.getElementById('formMessage');
const trackingEmpty = document.getElementById('trackingEmpty');
const trackingDetails = document.getElementById('trackingDetails');
const trackingTitle = document.getElementById('trackingTitle');
const trackingSummary = document.getElementById('trackingSummary');
const themeToggle = document.getElementById('themeToggle');

// Dark mode
themeToggle.addEventListener('click', () => {
    document.body.classList.toggle('dark');

    const isDark = document.body.classList.contains('dark');
    themeToggle.textContent = isDark ? '☀' : '☾';
    themeToggle.setAttribute(
        'aria-label',
        isDark ? 'Switch to light mode' : 'Switch to dark mode'
    );
});

// Ambulance request form
requestForm.addEventListener('submit', (event) => {
    event.preventDefault();

    const patientName = document.getElementById('patientName').value.trim();
    const phone = document.getElementById('phone').value.trim();
    const pickup = document.getElementById('pickup').value.trim();
    const emergencyType = document.getElementById('emergencyType').value;

    if (!patientName || !phone || !pickup || !emergencyType) {
        formMessage.textContent = 'Please complete all required fields.';
        return;
    }

    const digits = phone.replace(/\D/g, '');

    if (digits.length < 10) {
        formMessage.textContent = 'Please enter a valid contact number.';
        return;
    }

    trackingTitle.textContent = 'Demo request received';
    trackingSummary.textContent =
        `${emergencyType} · Pickup: ${pickup}`;

    trackingEmpty.classList.add('hidden');
    trackingDetails.classList.remove('hidden');

    formMessage.textContent =
        'Your request has been added to this demo page. No ambulance was contacted.';

    document.getElementById('tracking').scrollIntoView({
        behavior: 'smooth'
    });
});
