document.addEventListener('DOMContentLoaded', () => {
  const btnVulnerable = document.getElementById('btnVulnerable');
  const btnHardened = document.getElementById('btnHardened');
  const envModeInput = document.getElementById('envMode');
  const statusBanner = document.getElementById('statusBanner');
  const loginSubtitle = document.getElementById('loginSubtitle');
  const submitBtn = document.getElementById('submitBtn');
  const captchaBox = document.getElementById('captchaBox');
  const loginFeedback = document.getElementById('loginFeedback');
  const loginForm = document.getElementById('loginForm');
  const togglePassword = document.getElementById('togglePassword');
  const passwordInput = document.getElementById('password');
  const runSimBtn = document.getElementById('runSimBtn');
  const simOutput = document.getElementById('simOutput');
  const scenarioSelect = document.getElementById('scenarioSelect');

  let currentMode = 'vulnerable';
  let failedAttempts = 0;

  function setMode(mode) {
    currentMode = mode;
    envModeInput.value = mode;
    loginFeedback.classList.add('hidden');
    failedAttempts = 0;

    if (mode === 'vulnerable') {
      btnVulnerable.classList.add('active');
      btnHardened.classList.remove('active');
      statusBanner.className = 'status-banner warn';
      statusBanner.innerHTML = '<span>⚠ Vulnerable Demo: No security protections applied</span><span class="badge warn">Unprotected</span>';
      loginSubtitle.textContent = 'Try logging in to observe unprotected behavior';
      submitBtn.className = 'btn-primary warn';
      captchaBox.classList.add('hidden');
    } else {
      btnHardened.classList.add('active');
      btnVulnerable.classList.remove('active');
      statusBanner.className = 'status-banner ok';
      statusBanner.innerHTML = '<span>✓ Hardened Demo: All security protections active</span><span class="badge ok">Protected</span>';
      loginSubtitle.textContent = 'Rate limiting, lockout & safe errors enabled';
      submitBtn.className = 'btn-primary';
      captchaBox.classList.remove('hidden');
    }
  }

  btnVulnerable.addEventListener('click', () => setMode('vulnerable'));
  btnHardened.addEventListener('click', () => setMode('hardened'));

  togglePassword.addEventListener('click', () => {
    const isHidden = passwordInput.type === 'password';
    passwordInput.type = isHidden ? 'text' : 'password';
    togglePassword.textContent = isHidden ? 'Hide' : 'Show';
  });

  loginForm.addEventListener('submit', (e) => {
    e.preventDefault();
    const user = document.getElementById('username').value.trim();
    const pass = passwordInput.value;

    loginFeedback.classList.remove('hidden', 'ok', 'err');

    if (currentMode === 'hardened') {
      if (!document.getElementById('mockCaptcha').checked) {
        loginFeedback.classList.add('err');
        loginFeedback.textContent = 'Blocked: Please complete the Mock CAPTCHA check.';
        return;
      }
      if (user === 'demo_user' && pass === 'SecurePass!23') {
        loginFeedback.classList.add('ok');
        loginFeedback.textContent = 'Allowed: Valid session created (constant-time response).';
        failedAttempts = 0;
      } else {
        failedAttempts++;
        loginFeedback.classList.add('err');
        loginFeedback.textContent =
          failedAttempts >= 5
            ? 'Blocked: Account lockout threshold reached (5 failed attempts).'
            : `Blocked: Invalid credentials (attempt ${failedAttempts}/5). Generic error returned.`;
      }
    } else {
      if (user === 'demo_user' && pass === 'SecurePass!23') {
        loginFeedback.classList.add('ok');
        loginFeedback.textContent = 'Allowed: Logged in (no rate limit or lockout active).';
      } else {
        loginFeedback.classList.add('err');
        loginFeedback.textContent = user !== 'demo_user'
          ? 'Error: Username does not exist (User Enumeration risk!).'
          : 'Error: Wrong password for this user.';
      }
    }
  });

  runSimBtn.addEventListener('click', () => {
    const scenario = scenarioSelect.options[scenarioSelect.selectedIndex].text;
    simOutput.classList.remove('hidden');
    if (currentMode === 'vulnerable') {
      simOutput.innerHTML = `<strong>${scenario} (Vulnerable):</strong><br>50 requests sent → <b>42 allowed</b>, <b>8 blocked</b>.<br><span style="color:#F59E0B">No rate limiting or lockout triggered.</span>`;
    } else {
      simOutput.innerHTML = `<strong>${scenario} (Hardened):</strong><br>50 requests sent → <b>5 allowed</b>, <b>45 blocked</b>.<br><span style="color:#22C55E">Rate limiting & lockout blocked 90% of attempts.</span>`;
    }
  });
});