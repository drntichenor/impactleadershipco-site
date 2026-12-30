// Impact Leadership Co. — site behavior: the contact form.
(function () {
  // On the live site (data-live) the form sends through Web3Forms, which emails
  // the message to Nathan. In the Claude preview nothing is sent.
  var form = document.getElementById('contact-form');
  if (!form) return;
  var status = document.getElementById('form-status');
  var button = form.querySelector('button[type="submit"]');
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var missing = ['c-name', 'c-email', 'c-message'].filter(function (id) {
      return !document.getElementById(id).value.trim();
    });
    if (missing.length) {
      status.textContent = 'Add your name, your email and a short message.';
      document.getElementById(missing[0]).focus();
      return;
    }
    var email = document.getElementById('c-email');
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email.value.trim())) {
      status.textContent = 'Check the email address so Nathan can reply.';
      email.focus();
      return;
    }
    if (!form.hasAttribute('data-live')) {
      status.textContent = 'Preview only. Nothing was sent. On the live site this goes to Nathan.';
      return;
    }
    var failed = function () {
      status.textContent = 'That did not send. Please email nathan@impactleadershipco.com directly.';
      button.disabled = false;
    };
    button.disabled = true;
    status.textContent = 'Sending...';
    fetch(form.action, { method: 'POST', headers: { Accept: 'application/json' }, body: new FormData(form) })
      .then(function (r) { return r.json(); })
      .then(function (d) {
        if (!d || !d.success) return failed();
        status.textContent = 'Thank you. Your message is on its way, and Nathan will reply by email.';
        form.reset();
        button.disabled = false;
      })
      .catch(failed);
  });
})();
