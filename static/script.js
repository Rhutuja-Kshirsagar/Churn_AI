// ===== Sidebar mobile toggle =====
const menuToggle = document.getElementById('menuToggle');
const sidebar = document.querySelector('.sidebar');
if (menuToggle) {
  menuToggle.addEventListener('click', () => sidebar.classList.toggle('open'));
}

// ===== Nav active state on click =====
document.querySelectorAll('.nav-item[data-section]').forEach(item => {
  item.addEventListener('click', () => {
    document.querySelectorAll('.nav-item[data-section]').forEach(n => n.classList.remove('active'));
    item.classList.add('active');
    sidebar.classList.remove('open');
  });
});

// ===== Dependent field logic (Internet Type / Multiple Lines disabled when service is "No") =====
const internetService = document.getElementById('internetService');
const phoneService = document.getElementById('phoneService');

// ===== Form submission =====
const form = document.getElementById('churnForm');
const predictBtn = document.getElementById('predictBtn');
const resultEmpty = document.getElementById('resultEmpty');
const resultBody = document.getElementById('resultBody');
const resultError = document.getElementById('resultError');

const GAUGE_PATH_LENGTH = 251; // approximate arc length of the gauge path

form.addEventListener('submit', async (e) => {
  e.preventDefault();

  const fd = new FormData(form);
  const payload = Object.fromEntries(fd.entries());

  predictBtn.disabled = true;
  predictBtn.querySelector('span').textContent = 'Scoring...';

  try {
    const res = await fetch('/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    const data = await res.json();

    if (!data.success) throw new Error(data.error || 'Prediction failed');

    renderResult(data);

  } catch (err) {
    resultEmpty.style.display = 'none';
    resultBody.style.display = 'none';
    resultError.style.display = 'block';
    resultError.querySelector('p').textContent = err.message || 'Something went wrong while scoring this customer.';
  } finally {
    predictBtn.disabled = false;
    predictBtn.querySelector('span').textContent = 'Run Prediction';
  }
});

function renderResult(data) {
  resultEmpty.style.display = 'none';
  resultError.style.display = 'none';
  resultBody.style.display = 'flex';

  const pct = data.churn_probability;
  const riskColor = data.risk_level === 'High' ? getVar('--risk-high')
                   : data.risk_level === 'Moderate' ? getVar('--risk-mod')
                   : getVar('--risk-low');

  // Gauge arc
  const arc = document.getElementById('gaugeArc');
  const fillLength = (pct / 100) * GAUGE_PATH_LENGTH;
  requestAnimationFrame(() => {
    arc.style.stroke = riskColor;
    arc.style.strokeDasharray = `${fillLength} ${GAUGE_PATH_LENGTH}`;
  });

  // Percent text
  animateNumber(document.getElementById('gaugePercent'), pct);

  // Risk badge
  const badge = document.getElementById('riskBadge');
  badge.style.color = riskColor;
  badge.style.borderColor = riskColor;
  badge.querySelector('.risk-dot').style.background = riskColor;
  document.getElementById('riskLevelText').textContent = data.risk_level;

  // Signal bars — number lit corresponds to risk level intensity
  const litCount = Math.max(1, Math.round((pct / 100) * 5));
  document.querySelectorAll('#signalBars span').forEach((bar, i) => {
    if (i < litCount) {
      bar.style.background = riskColor;
      bar.style.opacity = '1';
    } else {
      bar.style.background = getVar('--border');
      bar.style.opacity = '0.6';
    }
  });

  // Split
  document.getElementById('churnVal').textContent = data.churn_probability + '%';
  document.getElementById('retainVal').textContent = data.retain_probability + '%';

  // Drivers
  const list = document.getElementById('driversList');
  list.innerHTML = '';
  data.drivers.forEach(d => {
    const li = document.createElement('li');
    li.textContent = d;
    list.appendChild(li);
  });
}

function animateNumber(el, target) {
  let start = 0;
  const duration = 700;
  const startTime = performance.now();
  function tick(now) {
    const progress = Math.min(1, (now - startTime) / duration);
    const value = (progress * target).toFixed(1);
    el.textContent = value + '%';
    if (progress < 1) requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
}

function getVar(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}
