const sections = { analyze: null, history: null, api: null };
const navLinks = { analyze: null, history: null, api: null };

let currentPage = 1;
let selectedFile = null;

function init() {
    sections.analyze = document.getElementById('analyze');
    sections.history = document.getElementById('history');
    sections.api = document.getElementById('api');

    navLinks.analyze = document.getElementById('nav-analyze');
    navLinks.history = document.getElementById('nav-history');
    navLinks.api = document.getElementById('nav-api');

    navLinks.analyze.addEventListener('click', () => showSection('analyze'));
    navLinks.history.addEventListener('click', () => { showSection('history'); loadHistory(1); });
    navLinks.api.addEventListener('click', () => showSection('api'));

    setupUpload();
    document.getElementById('analyze-btn').addEventListener('click', runAnalysis);
    document.getElementById('refresh-history-btn').addEventListener('click', () => loadHistory(currentPage));

    loadStats();
}

function showSection(name) {
    Object.keys(sections).forEach(k => {
        sections[k].style.display = k === name ? 'block' : 'none';
        navLinks[k].classList.toggle('active', k === name);
    });
}

function setupUpload() {
    const zone = document.getElementById('upload-zone');
    const input = document.getElementById('file-input');
    const browseLink = document.getElementById('browse-link');
    const removeBtn = document.getElementById('remove-btn');

    browseLink.addEventListener('click', () => input.click());
    zone.addEventListener('click', () => input.click());

    input.addEventListener('change', () => {
        if (input.files.length > 0) handleFile(input.files[0]);
    });

    zone.addEventListener('dragover', e => { e.preventDefault(); zone.classList.add('drag-over'); });
    zone.addEventListener('dragleave', () => zone.classList.remove('drag-over'));
    zone.addEventListener('drop', e => {
        e.preventDefault();
        zone.classList.remove('drag-over');
        if (e.dataTransfer.files.length > 0) handleFile(e.dataTransfer.files[0]);
    });

    removeBtn.addEventListener('click', clearFile);
}

function handleFile(file) {
    const allowed = ['image/png', 'image/jpeg', 'image/jpg'];
    if (!allowed.includes(file.type)) {
        showToast('Please upload a PNG or JPG image.');
        return;
    }

    selectedFile = file;
    document.getElementById('upload-zone').style.display = 'none';

    const previewBox = document.getElementById('preview-box');
    const previewImg = document.getElementById('preview-img');
    const previewName = document.getElementById('preview-name');

    const reader = new FileReader();
    reader.onload = e => { previewImg.src = e.target.result; };
    reader.readAsDataURL(file);

    previewName.textContent = file.name;
    previewBox.style.display = 'block';
    document.getElementById('analyze-btn').disabled = false;
}

function clearFile() {
    selectedFile = null;
    document.getElementById('preview-box').style.display = 'none';
    document.getElementById('upload-zone').style.display = 'block';
    document.getElementById('analyze-btn').disabled = true;
    document.getElementById('file-input').value = '';
    hideResult();
}

function hideResult() {
    document.getElementById('result-placeholder').style.display = 'flex';
    document.getElementById('result-content').style.display = 'none';
}

async function runAnalysis() {
    if (!selectedFile) return;

    const btn = document.getElementById('analyze-btn');
    btn.querySelector('.btn-text').style.display = 'none';
    btn.querySelector('.btn-spinner').style.display = 'flex';
    btn.disabled = true;

    const form = new FormData();
    form.append('image', selectedFile);

    try {
        const res = await fetch('/api/predict', { method: 'POST', body: form });
        const data = await res.json();

        if (!res.ok) {
            showToast(data.error || 'Analysis failed. Please try again.');
            return;
        }

        showResult(data);
        loadStats();
    } catch (err) {
        showToast('Network error. Make sure the server is running.');
    } finally {
        btn.querySelector('.btn-text').style.display = 'inline';
        btn.querySelector('.btn-spinner').style.display = 'none';
        btn.disabled = false;
    }
}

function showResult(data) {
    document.getElementById('result-placeholder').style.display = 'none';

    const content = document.getElementById('result-content');
    content.style.display = 'block';

    const isPneumonia = data.prediction === 'Pneumonia';
    const verdictCard = document.getElementById('verdict-card');
    verdictCard.className = 'verdict-card ' + (isPneumonia ? 'pneumonia' : 'normal');

    document.getElementById('verdict-text').textContent = data.prediction;
    document.getElementById('conf-text').textContent = `${data.confidence}% confidence`;
    document.getElementById('timestamp-badge').textContent = data.timestamp;

    const confBar = document.getElementById('conf-bar');
    confBar.style.width = '0%';
    setTimeout(() => { confBar.style.width = data.confidence + '%'; }, 100);

    document.getElementById('result-original').src = data.image_url;
    document.getElementById('result-gradcam').src = data.gradcam_url;
    document.getElementById('report-text').textContent = data.report;
}

async function loadHistory(page) {
    currentPage = page;
    const tbody = document.getElementById('history-body');
    tbody.innerHTML = '<tr><td colspan="6" class="empty-row">Loading...</td></tr>';

    try {
        const res = await fetch(`/api/history?page=${page}&per_page=10`);
        const data = await res.json();

        if (data.predictions.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" class="empty-row">No predictions yet.</td></tr>';
            return;
        }

        tbody.innerHTML = data.predictions.map(p => `
            <tr>
                <td>${p.id}</td>
                <td>${escHtml(p.original_filename || p.filename)}</td>
                <td><span class="badge badge-${p.predicted_class.toLowerCase()}">${p.predicted_class}</span></td>
                <td>${p.confidence}%</td>
                <td>${p.timestamp}</td>
                <td>
                    <button class="action-btn del" onclick="deleteRecord(${p.id})">Delete</button>
                </td>
            </tr>
        `).join('');

        renderPagination(data.pages, data.current_page);
    } catch (err) {
        tbody.innerHTML = '<tr><td colspan="6" class="empty-row">Failed to load history.</td></tr>';
    }
}

function renderPagination(total, current) {
    const pg = document.getElementById('pagination');
    if (total <= 1) { pg.innerHTML = ''; return; }

    pg.innerHTML = Array.from({ length: total }, (_, i) => i + 1).map(n =>
        `<button class="page-btn ${n === current ? 'active' : ''}" onclick="loadHistory(${n})">${n}</button>`
    ).join('');
}

async function deleteRecord(id) {
    if (!confirm('Delete this prediction record?')) return;

    try {
        await fetch(`/api/prediction/${id}`, { method: 'DELETE' });
        loadHistory(currentPage);
    } catch (err) {
        showToast('Failed to delete record.');
    }
}

async function loadStats() {
    try {
        const res = await fetch('/api/stats');
        const data = await res.json();
        document.getElementById('stat-total').textContent = data.total_predictions;
        document.getElementById('stat-pneumonia').textContent = data.pneumonia_cases;
        document.getElementById('stat-normal').textContent = data.normal_cases;
    } catch (err) {
        // stats are non-critical
    }
}

function showToast(msg) {
    const existing = document.querySelector('.error-toast');
    if (existing) existing.remove();

    const toast = document.createElement('div');
    toast.className = 'error-toast';
    toast.textContent = msg;
    document.body.appendChild(toast);
    setTimeout(() => toast.remove(), 4000);
}

function escHtml(str) {
    return str.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

document.addEventListener('DOMContentLoaded', init);
