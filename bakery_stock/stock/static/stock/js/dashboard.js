async function refreshMetrics() {
  const response = await fetch('/api/metrics/');
  const data = await response.json();
  document.getElementById('revenue').innerText = `${data.revenue_today.toFixed(2)} €`;
  document.getElementById('tickets').innerText = data.tickets_today;
  document.getElementById('products').innerText = data.active_products;
  document.getElementById('conversions').innerText = data.campaigns.conversions;
}

setInterval(refreshMetrics, 15000);
refreshMetrics();
