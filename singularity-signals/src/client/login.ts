import './styles.css';

const form = document.getElementById('login') as HTMLFormElement;
const input = document.getElementById('code') as HTMLInputElement;
const err = document.getElementById('err') as HTMLDivElement;
const submit = document.getElementById('submit') as HTMLButtonElement;
const toggle = document.getElementById('toggle') as HTMLButtonElement;

toggle.addEventListener('click', () => {
  const show = input.type === 'password';
  input.type = show ? 'text' : 'password';
  toggle.textContent = show ? 'Hide' : 'Show';
  toggle.setAttribute('aria-pressed', String(show));
  input.focus();
});

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  err.textContent = '';
  if (!input.value.trim()) {
    err.textContent = 'Please enter the passcode.';
    input.focus();
    return;
  }
  submit.disabled = true;
  submit.textContent = 'Checking…';
  try {
    const res = await fetch('/api/login', {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ code: input.value }),
      credentials: 'same-origin',
    });
    if (res.ok) {
      location.replace('/');
      return;
    }
    const body = (await res.json().catch(() => ({}))) as { error?: string };
    err.textContent = body.error ?? 'Sign-in failed.';
    input.select();
  } catch {
    err.textContent = 'Network error — please try again.';
  } finally {
    submit.disabled = false;
    submit.textContent = 'Unlock';
  }
});
