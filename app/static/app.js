// ── Extension filter (datalist, client-side) ─────────────────
function applyExtFilter() {
  const ext = document.getElementById('ext-input').value.trim();
  document.querySelectorAll('#file-tbody tr.file').forEach(row => {
    row.style.display = (!ext || row.dataset.ext === ext) ? '' : 'none';
  });
}

function clearExtFilter() {
  document.getElementById('ext-input').value = '';
  document.querySelectorAll('#file-tbody tr.file').forEach(row => {
    row.style.display = '';
  });
}

document.getElementById('ext-input').addEventListener('change', applyExtFilter);

// ── Live filename search (client-side, current page) ─────────
document.getElementById('search-input').addEventListener('input', function () {
  const term = this.value.toLowerCase();
  document.querySelectorAll('#file-tbody tr.file').forEach(row => {
    row.style.display = row.dataset.name.includes(term) ? '' : 'none';
  });
});

// ── Scan progress polling ─────────────────────────────────────
const banner  = document.getElementById('progress-banner');
const countEl = document.getElementById('progress-count');
const dirEl   = document.getElementById('progress-dir');

function startPolling() {
  banner.classList.add('active');
  const interval = setInterval(async () => {
    try {
      const data = await fetch('/status').then(r => r.json());
      countEl.textContent = data.file_count.toLocaleString();
      dirEl.textContent   = data.current_dir;
      if (!data.scanning) {
        clearInterval(interval);
        setTimeout(() => window.location.reload(), 800);
      }
    } catch (e) { /* server not yet ready */ }
  }, 1000);
}

if (banner.dataset.scanning === 'true') {
  startPolling();
}
