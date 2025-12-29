async function getNext() {
  const res = await fetch('/api/next');
  const data = await res.json();

  const fullNameEl = document.getElementById('fullName');
  const jobTitleEl = document.getElementById('jobTitle');
  const subRoleEl = document.getElementById('subRole');
  const industryEl = document.getElementById('industry');
  const phoneDisplayEl = document.getElementById('phoneDisplay');

  const calledCountEl = document.getElementById('calledCount');
  const callLink = document.getElementById('callLink');
  const metaEl = document.getElementById('meta');

  // --- helpers ---
  function setRowText(rowId, valueId, val) {
    const row = document.getElementById(rowId);
    const el  = document.getElementById(valueId);
    const v = (val || '').trim();
    if (!v) { row.style.display = 'none'; return; }
    row.style.display = '';
    el.textContent = v;
  }

  function setRowLink(rowId, valueId, url) {
    const row = document.getElementById(rowId);
    const el  = document.getElementById(valueId);
    const v = (url || '').trim();
    if (!v) { row.style.display = 'none'; return; }
    row.style.display = '';
    el.innerHTML = ''; // clear
    const a = document.createElement('a');
    a.href = v;
    a.target = '_blank';
    a.rel = 'noopener noreferrer';
    a.textContent = v;
    el.appendChild(a);
  }

  // --- no data case ---
  if (!data.number) {
    fullNameEl.innerHTML = '<span class="warn">No contacts remaining</span>';
    jobTitleEl.textContent = '';
    subRoleEl.textContent = '';
    industryEl.textContent = '';
    phoneDisplayEl.textContent = '';

    // Called badge: show just the number
    calledCountEl.textContent = `${data.called_count ?? 0}`;

    callLink.setAttribute('href', '#');
    callLink.textContent = 'Call';
    callLink.dataset.number = '';

    // Hide profile rows
    document.getElementById('companyRow').style.display = 'none';
    document.getElementById('locationRow').style.display = 'none';
    document.getElementById('linkedinRow').style.display = 'none';

    metaEl.textContent = `Uncalled: ${data.uncalled_rows} | Called at least once: ${data.called_rows}`;
    return null;
  }

  // --- main fields ---
  fullNameEl.textContent = data.full_name || '(No name)';
  jobTitleEl.textContent = data.job_title || '';
  subRoleEl.textContent = data.sub_role || '';
  industryEl.textContent = data.industry || '';
  phoneDisplayEl.textContent = data.phone_display || data.number;

  // Called badge: show just the number (compact)
  calledCountEl.textContent = `${data.called_count ?? 0}`;

  callLink.setAttribute('href', data.tel_uri);
  callLink.textContent = 'Call';
  callLink.dataset.number = data.number;

  // --- mini profile (these keys must come from your /api/next JSON) ---
  // Recommended backend mapping from your CSV header:
  // company  -> "Company Name"
  // location -> "Location"
  // email    -> "Emails"
  // linkedin -> "LinkedIn Url"
  setRowText('companyRow',  'company',  data.company_name || data.company || '');
  setRowText('locationRow', 'location', data.location || '');
  setRowLink('linkedinRow', 'linkedin', data.linkedin_url || data.linkedin || '');

  metaEl.textContent = `Uncalled: ${data.uncalled_rows} | Called at least once: ${data.called_rows}`;
  return data.number;
}

async function markCalled(number) {
  const res = await fetch('/api/mark_called', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ number })
  });
  return await res.json();
}

document.getElementById('callLink').addEventListener('click', (e) => {
  const number = e.currentTarget.dataset.number;
  if (!number) {
    e.preventDefault();
    getNext();
    return;
  }
  // Do not preventDefault so the dialer opens immediately.
  markCalled(number).then(() => getNext()).catch(() => getNext());
});

document.getElementById('skipBtn').addEventListener('click', async () => {
  await getNext();
});

getNext();


// Prevent scroll / rubber-banding on iOS
document.addEventListener('touchmove', (e) => {
  e.preventDefault();
}, { passive: false });

// Prevent double-tap zoom (iOS)
let lastTouchEnd = 0;
document.addEventListener('touchend', (e) => {
  const now = Date.now();
  if (now - lastTouchEnd <= 300) {
    e.preventDefault();
  }
  lastTouchEnd = now;
}, { passive: false });
