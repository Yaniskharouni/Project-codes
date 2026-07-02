const output = document.getElementById('response-output');

const toJson = async response => {
  const text = await response.text();
  try {
    return JSON.parse(text);
  } catch {
    return { message: text };
  }
};

const request = async (url, body) => {
  const response = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  const data = await toJson(response);
  output.textContent = JSON.stringify({ status: response.status, data }, null, 2);
};

const initForm = (selector, callback) => {
  const form = document.querySelector(selector);
  form.addEventListener('submit', async event => {
    event.preventDefault();
    const data = Object.fromEntries(new FormData(form).entries());
    await callback(data);
  });
};

initForm('#create-license-form', async data => {
  await request('/licenses', data);
});

initForm('#transfer-license-form', async data => {
  await request(`/licenses/${data.license_id}/transfer`, {
    current_code: data.current_code,
    buyer: data.buyer,
  });
});

initForm('#confirm-reception-form', async data => {
  await request(`/licenses/${data.license_id}/confirm-reception`, {
    received_code: data.received_code,
    buyer: data.buyer,
  });
});

initForm('#verify-code-form', async data => {
  await request('/verify-code', { code: data.code });
});
