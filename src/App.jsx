import React, { useState, useEffect } from 'react';
import { Line } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
} from 'chart.js';

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend, Filler);

function trendStr(prev, current) {
  if (prev === undefined || prev === null) return '';
  const diff = current - prev;
  if (Math.abs(diff) < 0.01) return '→ stable';
  return diff > 0 ? `↑ +${Math.abs(diff).toFixed(1)}` : `↓ −${Math.abs(diff).toFixed(1)}`;
}

export default function App() {
  const [latestData, setLatestData] = useState(null);
  const [history, setHistory] = useState([]);
  const [prevData, setPrevData] = useState(null);

  const fetchTrends = async () => {
    try {
      const res = await fetch('/api/trends');
      const json = await res.json();
      const rows = json.data;
      if (rows && rows.length > 0) {
        setLatestData(prev => {
          if (prev && prev.id !== rows[0].id) {
             setPrevData(prev);
          }
          return rows[0];
        });
        setHistory(rows.slice(0, 20).reverse());
      }
    } catch(e) {
      console.error(e);
    }
  };

  useEffect(() => {
    fetchTrends();
    const interval = setInterval(fetchTrends, 5000);
    return () => clearInterval(interval);
  }, []);



  if (!latestData) {
    return <div style={{color:'white', padding:'20px'}}>Loading dashboard... Ensure backend is running!</div>;
  }

  const d = latestData;
  const p = prevData || {};

  const mScore = Math.max(0, Math.min(100, d.soil_moisture > 70 ? 100 - (d.soil_moisture - 70) * 2 : d.soil_moisture < 50 ? d.soil_moisture * 2 : 100));
  const tScore = Math.max(0, 100 - Math.abs(d.temp - 24) * 4);
  const wScore = Math.max(0, 100 - (d.water_pumped / 50) * 100);
  const hScore = Math.max(0, 100 - Math.abs(d.humidity - 55) * 2);
  const effOverall = Math.round(mScore * 0.35 + tScore * 0.25 + wScore * 0.25 + hScore * 0.15);

  let effCls = 'low', effLabel = 'LOW EFFICIENCY', effColor = 'var(--danger)';
  if (effOverall >= 75) { effCls = ''; effLabel = 'EXCELLENT EFFICIENCY'; effColor = 'var(--accent)'; }
  else if (effOverall >= 50) { effCls = 'mid'; effLabel = 'MODERATE EFFICIENCY'; effColor = 'var(--warn)'; }

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    animation: { duration: 400 },
    plugins: { legend: { display: false } },
    scales: {
      x: { ticks: { color: '#3d5a73', font: { family: 'DM Mono', size: 9 } }, grid: { color: 'rgba(255,255,255,0.04)' } },
      y: { ticks: { color: '#3d5a73', font: { family: 'DM Mono', size: 9 } }, grid: { color: 'rgba(255,255,255,0.04)' } }
    }
  };

  const moistureData = {
    labels: history.map(r => new Date(r.timestamp + (r.timestamp.endsWith('Z')?'':'Z')).toLocaleTimeString('en-GB', {hour12:false})),
    datasets: [{
      data: history.map(r => r.soil_moisture),
      borderColor: '#00dc82',
      borderWidth: 2,
      backgroundColor: 'rgba(0,220,130,0.1)',
      fill: true,
      tension: 0.4,
      pointRadius: 0,
      pointHoverRadius: 5
    }]
  };

  const tempHumidData = {
    labels: history.map(r => new Date(r.timestamp + (r.timestamp.endsWith('Z')?'':'Z')).toLocaleTimeString('en-GB', {hour12:false})),
    datasets: [
      { label: 'Temperature', data: history.map(r => r.temp), borderColor: '#38bdf8', borderWidth: 2, fill: false, tension: 0.4, pointRadius: 0, pointHoverRadius: 5 },
      { label: 'Humidity', data: history.map(r => r.humidity), borderColor: '#a78bfa', borderWidth: 2, fill: false, tension: 0.4, pointRadius: 0, pointHoverRadius: 5 }
    ]
  };

  const pumpStatusText = d.pump_on ? 'PUMP ACTIVE' : 'PUMP IDLE';
  const pumpRingCls = d.pump_on ? 'pump-ring on' : 'pump-ring off';

  return (
    <div className="shell">
      <header>
        <div className="logo-group">
          <div className="logo-icon">💧</div>
          <div>
            <div className="logo-text">Aqua<span>Sync</span></div>
            <div className="logo-sub">Smart Irrigation System</div>
          </div>
        </div>
        <div className="header-right">
          <div className="live-badge">
            <div className="live-dot"></div>
            DB SYNC
          </div>
          <div className="timestamp">Last update: {new Date().toLocaleTimeString()}</div>
        </div>
      </header>

      <div id="alertBar" className={d.soil_moisture < 40 ? 'show' : ''}>
        <span style={{fontSize:'18px'}}>⚠️</span>
        <span>Soil moisture at {d.soil_moisture}% — below 40% threshold. Irrigation recommended immediately.</span>
      </div>

      <div className="stats-grid">
        <div className="stat-card" style={d.soil_moisture < 40 ? {'--card-accent':'var(--warn)'} : {}}>
          <span className="stat-icon">🌱</span>
          <div className="stat-label">Soil Moisture</div>
          <div className={`stat-value ${d.soil_moisture < 40 ? 'warn' : ''}`}>{d.soil_moisture}<span className="stat-unit">%</span></div>
          <div className="stat-trend">{trendStr(p.soil_moisture, d.soil_moisture)}</div>
        </div>
        <div className="stat-card blue-card">
          <span className="stat-icon">🌡️</span>
          <div className="stat-label">Temperature</div>
          <div className="stat-value">{d.temp}<span className="stat-unit">°C</span></div>
          <div className="stat-trend">{trendStr(p.temp, d.temp)}</div>
        </div>
        <div className="stat-card purple-card">
          <span className="stat-icon">💨</span>
          <div className="stat-label">Humidity</div>
          <div className="stat-value">{d.humidity}<span className="stat-unit">%</span></div>
          <div className="stat-trend">{trendStr(p.humidity, d.humidity)}</div>
        </div>
        <div className="stat-card warn-card">
          <span className="stat-icon">☀️</span>
          <div className="stat-label">Light Intensity</div>
          <div className="stat-value">{d.light}<span className="stat-unit">lux</span></div>
          <div className="stat-trend">{trendStr(p.light, d.light)}</div>
        </div>
        <div className="stat-card blue-card">
          <span className="stat-icon">🌊</span>
          <div className="stat-label">Predicted ML Vol.</div>
          <div className="stat-value">{d.irrigation_ml ? d.irrigation_ml.toFixed(1) : 0}<span className="stat-unit">ml</span></div>
          <div className="stat-trend">{trendStr(p.irrigation_ml, d.irrigation_ml)}</div>
        </div>
        <div className="stat-card">
          <span className="stat-icon">🪣</span>
          <div className="stat-label">Total Water Pumped</div>
          <div className="stat-value">{d.water_pumped}<span className="stat-unit">L</span></div>
          <div className="stat-trend">{trendStr(p.water_pumped, d.water_pumped)}</div>
        </div>
        <div className="stat-card purple-card">
          <span className="stat-icon">🌤️</span>
          <div className="stat-label">Weather Forecast</div>
          <div className="stat-value" style={{fontSize:'22px'}}>{d.weather_forecast}</div>
          <div className="stat-trend">from Open-Meteo</div>
        </div>
        <div className="stat-card" style={d.pump_on ? {'--card-accent':'var(--accent)'} : {'--card-accent':'var(--danger)'}}>
          <span className="stat-icon">⚡</span>
          <div className="stat-label">Pump Status</div>
          <div className="stat-value" style={{color: d.pump_on ? 'var(--accent)' : 'var(--danger)', fontSize:'22px'}}>{d.pump_on ? 'ON' : 'OFF'}</div>
          <div className="stat-trend">ESP32 Signal</div>
        </div>
      </div>

      <div className="mid-row">
        <div className="panel">
          <div className="panel-title">Pump Control Unit</div>
          <div className="pump-body">
            <div className={pumpRingCls}><span className="pump-icon">⚙️</span></div>
            <div><div className={`pump-status-text ${d.pump_on?'on':'off'}`}>{pumpStatusText}</div></div>
            <div className="pump-meta">Controlled strictly by ESP32 logic</div>
          </div>
        </div>

        <div className="panel">
          <div className="panel-title">Water Efficiency Score</div>
          <div className="efficiency-body">
            <div className="eff-score-row">
              <div className={`eff-score ${effCls}`.trim()}>{effOverall}</div>
              <div className="eff-max">/ 100</div>
            </div>
            <div className={`eff-grade ${effCls || 'high'}`}>{effLabel}</div>
            <div className="eff-bar-wrap"><div className="eff-bar" style={{width:`${effOverall}%`, background:effColor}}></div></div>
            <div className="eff-factors">
              <div className="eff-factor"><span className="eff-factor-label">Moisture Adequacy</span><span className="eff-factor-val">{mScore.toFixed(0)} / 100</span></div>
              <div className="eff-factor"><span className="eff-factor-label">Temperature Stress</span><span className="eff-factor-val">{tScore.toFixed(0)} / 100</span></div>
              <div className="eff-factor"><span className="eff-factor-label">Water Consumption</span><span className="eff-factor-val">{wScore.toFixed(0)} / 100</span></div>
              <div className="eff-factor"><span className="eff-factor-label">Humidity Balance</span><span className="eff-factor-val">{hScore.toFixed(0)} / 100</span></div>
            </div>
          </div>
        </div>
      </div>

      <div className="charts-row">
        <div className="chart-panel">
          <div className="chart-header">
            <div className="chart-title">Soil Moisture — History</div>
            <div className="chart-legend"><div className="legend-item"><div className="legend-dot" style={{background:'#00dc82'}}></div>Moisture %</div></div>
          </div>
          <div className="chart-canvas-wrap">
            <Line options={chartOptions} data={moistureData} />
          </div>
        </div>

        <div className="chart-panel">
          <div className="chart-header">
            <div className="chart-title">Temperature & Humidity</div>
            <div className="chart-legend">
              <div className="legend-item"><div className="legend-dot" style={{background:'#38bdf8'}}></div>Temp °C</div>
              <div className="legend-item"><div className="legend-dot" style={{background:'#a78bfa'}}></div>Humidity %</div>
            </div>
          </div>
          <div className="chart-canvas-wrap">
            <Line options={chartOptions} data={tempHumidData} />
          </div>
        </div>
      </div>

      <footer>
        <span>AquaSync v3.0.0 — <span className="accent">React DB Viewer</span></span>
        <span>{new Date().toISOString()}</span>
      </footer>
    </div>
  );
}
