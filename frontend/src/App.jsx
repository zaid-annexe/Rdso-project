import { useState, useEffect, useRef } from 'react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell, LabelList } from 'recharts';
import './index.css';

function App() {
  const [formData, setFormData] = useState({
    train_no: '',
    source_station: '',
    destination_station: '',
    current_station: 'NDLS',
    weather: 'Clear',
    day_of_week: 'Monday',
    festival: 'nan',
    station_congestion: 'Low',
    journey_date: new Date().toISOString().split('T')[0],
  });

  const [trainQuery, setTrainQuery] = useState('');
  const [trainOptions, setTrainOptions] = useState([]);
  const [showDropdown, setShowDropdown] = useState(false);
  const dropdownRef = useRef(null);

  const allStations = [
    { code: 'AGC', name: 'Agra Cantt (AGC)' },
    { code: 'BCT', name: 'Mumbai Central (BCT)' },
    { code: 'BPL', name: 'Bhopal (BPL)' },
    { code: 'CNB', name: 'Kanpur Central (CNB)' },
    { code: 'HWH', name: 'Howrah (HWH)' },
    { code: 'KOTA', name: 'Kota (KOTA)' },
    { code: 'LKO', name: 'Lucknow (LKO)' },
    { code: 'MAS', name: 'Chennai Central (MAS)' },
    { code: 'NDLS', name: 'New Delhi (NDLS)' },
    { code: 'NGP', name: 'Nagpur (NGP)' },
    { code: 'PRYJ', name: 'Prayagraj (PRYJ)' },
    { code: 'SBC', name: 'KSR Bengaluru (SBC)' }
  ];

  const trainRoutes = {
    '11057': ['AGC', 'NDLS', 'KOTA', 'BPL'],
    '12001': ['BCT', 'KOTA', 'BPL'],
    '12138': ['BCT', 'BPL', 'NGP'],
    '12301': ['NDLS', 'CNB', 'PRYJ'],
    '12622': ['PRYJ', 'CNB', 'LKO'],
    '12627': ['NGP', 'BPL', 'AGC', 'LKO'],
    '12951': ['BCT', 'KOTA', 'AGC', 'CNB', 'LKO'],
    '22436': ['PRYJ', 'CNB', 'KOTA', 'BCT']
  };

  const trainRunningDays = {
    '11057': [0, 1, 2, 3, 4, 5, 6], // Daily
    '12001': [1, 2, 3, 4, 5, 6],    // Mon-Sat
    '12138': [1, 3, 5],             // Mon, Wed, Fri
    '12301': [1, 2, 3, 4, 5, 6, 0], // Daily
    '12622': [0, 2, 4, 5],          // Sun, Tue, Thu, Fri
    '12627': [1, 3, 5, 6],          // Mon, Wed, Fri, Sat
    '12951': [0, 1, 2, 3, 4, 5, 6], // Daily
    '22436': [0, 2, 3, 5, 6]        // Sun, Tue, Wed, Fri, Sat
  };

  const availableStations = formData.train_no && trainRoutes[formData.train_no] 
    ? allStations.filter(s => trainRoutes[formData.train_no].includes(s.code))
    : allStations;

  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [dashboardData, setDashboardData] = useState(null);

  const fetchDashboardData = async () => {
    try {
      const res = await fetch('http://localhost:8000/api/dashboard/');
      if (res.ok) {
        const data = await res.json();
        setDashboardData(data);
      }
    } catch (err) {
      console.error("Failed to fetch dashboard data:", err);
    }
  };

  useEffect(() => {
    fetchDashboardData();
  }, []);

  useEffect(() => {
    const handleClickOutside = (event) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target)) {
        setShowDropdown(false);
      }
    };
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  const handleTrainSearch = async (query) => {
    setTrainQuery(query);
    setFormData(prev => ({ ...prev, train_no: query }));
    
    if (query.length < 2) {
      setTrainOptions([]);
      return;
    }

    try {
      const response = await fetch(`http://localhost:8000/api/trains/?q=${query}`);
      if (response.ok) {
        const data = await response.json();
        setTrainOptions(data);
        setShowDropdown(true);
      }
    } catch (err) {
      console.error("Failed to fetch trains:", err);
    }
  };

  const handleSelectTrain = (train) => {
    setTrainQuery(`${train.train_no} - ${train.train_name}`);
    
    const validStations = trainRoutes[train.train_no] 
      ? allStations.filter(s => trainRoutes[train.train_no].includes(s.code))
      : allStations;
      
    setFormData(prev => ({ 
      ...prev, 
      train_no: train.train_no,
      current_station: validStations.length > 0 ? validStations[0].code : prev.current_station
    }));
    setShowDropdown(false);
  };

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    if (name === 'journey_date') {
      const dateObj = new Date(value);
      const dayIndex = dateObj.getDay();
      const trainNo = formData.train_no;
      
      if (trainNo && trainRunningDays[trainNo]) {
        if (!trainRunningDays[trainNo].includes(dayIndex)) {
          alert(`Train ${trainNo} does not run on this day of the week. Please select a valid date.`);
          return;
        }
      }

      const days = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
      setFormData(prev => ({
        ...prev,
        [name]: value,
        day_of_week: days[dayIndex] || prev.day_of_week
      }));
    } else {
      setFormData(prev => ({
        ...prev,
        [name]: value
      }));
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setResult(null);
    setError(null);

    try {
      // In development, this would point to the Django backend
      // We assume it's running on port 8000
      const response = await fetch('http://localhost:8000/api/predict/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(formData),
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.error || 'Failed to fetch prediction');
      }

      const data = await response.json();
      setResult(data);
      fetchDashboardData();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <h1>Railway Delay Predictor</h1>
      <p>Enter train details to forecast potential delays using our XGBoost model.</p>

      <div className="dashboard">
        <div className="glass-card">
          <h2>Prediction Parameters</h2>
          <form onSubmit={handleSubmit}>
            <div className="form-group autocomplete" ref={dropdownRef} style={{ position: 'relative' }}>
              <label htmlFor="train_no">Train Number or Name</label>
              <input
                type="text"
                id="train_no"
                value={trainQuery}
                onChange={(e) => handleTrainSearch(e.target.value)}
                onFocus={() => { if(trainOptions.length > 0) setShowDropdown(true); }}
                required
                placeholder="Search or enter train no. e.g. 12951"
                autoComplete="off"
              />
              {showDropdown && trainOptions.length > 0 && (
                <ul className="autocomplete-dropdown">
                  {trainOptions.map(train => (
                    <li key={train.train_no} onClick={() => handleSelectTrain(train)}>
                      <strong>{train.train_no}</strong> - {train.train_name}
                    </li>
                  ))}
                </ul>
              )}
            </div>

            <div className="form-group" style={{ marginTop: '1rem', marginBottom: '1.5rem' }}>
              <label htmlFor="journey_date">Journey Date (Up to 7 days ahead)</label>
              <input
                type="date"
                id="journey_date"
                name="journey_date"
                value={formData.journey_date}
                onChange={handleInputChange}
                min={new Date().toISOString().split('T')[0]}
                max={new Date(Date.now() + 7 * 24 * 60 * 60 * 1000).toISOString().split('T')[0]}
                required
                style={{ width: '100%', padding: '0.75rem', borderRadius: '8px', border: '1px solid rgba(255, 255, 255, 0.2)', backgroundColor: 'rgba(20, 20, 20, 0.6)', color: 'white', marginTop: '0.5rem', outline: 'none' }}
              />
            </div>


            <button type="submit" disabled={loading || !formData.train_no}>
              {loading ? 'Analyzing...' : 'Predict Delay'}
            </button>
          </form>
        </div>

        <div className="glass-card">
          <h2>Forecast Results</h2>
          
          {!result && !error && !loading && (
            <p>Submit the form to see AI-powered delay predictions.</p>
          )}

          {loading && (
            <p className="loading-text">Running XGBoost Inference...</p>
          )}

          {error && (
            <div className="result error">
              <h3>Prediction Failed</h3>
              <p>{error}</p>
            </div>
          )}

          {result && (
            <div className="result" style={{ width: '100%', padding: '1.5rem' }}>
              <h3>Route Delay Forecast</h3>
              
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '1rem', marginBottom: '1.5rem', backgroundColor: 'rgba(255,255,255,0.05)', padding: '1.5rem', borderRadius: '12px', borderLeft: '4px solid #3498db', boxShadow: '0 4px 6px rgba(0,0,0,0.1)' }}>
                <div style={{ textAlign: 'left', opacity: 0.9 }}>
                  <p style={{ margin: '0 0 0.5rem 0', fontWeight: 'bold', fontSize: '1.2em' }}>{result.train_name} ({result.train_no})</p>
                  <p style={{ margin: 0, fontSize: '0.9em', opacity: 0.8 }}>Route: {result.source_station} → {result.destination_station}</p>
                </div>
                {result.route_predictions && (
                  <div style={{ textAlign: 'right' }}>
                    <div style={{ fontSize: '0.85em', opacity: 0.8, textTransform: 'uppercase', letterSpacing: '1px', marginBottom: '0.2rem' }}>Total Projected Delay</div>
                    <div style={{ 
                      fontSize: '2em', 
                      fontWeight: '800', 
                      color: '#e74c3c',
                      textShadow: '0 2px 4px rgba(0,0,0,0.2)'
                    }}>
                      +{result.route_predictions.reduce((acc, curr) => acc + curr.predicted_delay_minutes, 0).toFixed(2)} min
                    </div>
                  </div>
                )}
              </div>

              {result.route_predictions && result.route_predictions.length > 0 && (
                <div style={{ marginTop: '1.5rem', width: '100%' }}>
                  <h4 style={{ marginBottom: '1rem', textAlign: 'left' }}>Station Timeline</h4>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                    {result.route_predictions.map((pred, idx) => {
                      const stationName = allStations.find(s => s.code === pred.station)?.name || pred.station;
                      return (
                        <div key={idx} style={{ 
                          display: 'flex', 
                          justifyContent: 'space-between', 
                          alignItems: 'center', 
                          padding: '1rem', 
                          backgroundColor: 'rgba(255,255,255,0.05)', 
                          borderRadius: '8px',
                          borderLeft: '4px solid #e74c3c'
                        }}>
                          <div style={{ textAlign: 'left' }}>
                            <strong>{stationName}</strong>
                            <div style={{ fontSize: '0.85em', opacity: 0.7, marginTop: '0.3rem' }}>
                              Weather: {pred.weather} ({pred.temperature}°C) | Congestion: {pred.congestion}
                            </div>
                          </div>
                          <div style={{ textAlign: 'right', whiteSpace: 'nowrap' }}>
                            <div style={{ fontSize: '1.2em', fontWeight: 'bold', color: '#e74c3c' }}>
                              +{pred.predicted_delay_minutes} min
                            </div>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>

      {dashboardData && (
        <div className="glass-card" style={{ marginTop: '2rem', padding: '2rem' }}>
          <h2 style={{ marginBottom: '2rem' }}>Global Analytics Dashboard</h2>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '2rem', justifyContent: 'space-between' }}>
            
            {/* Train-wise delays */}
            <div style={{ flex: '1 1 30%', minWidth: '300px', height: '280px' }}>
              <h4 style={{ textAlign: 'center', marginBottom: '1rem', color: '#f0f0f0' }}>Top 5 Delayed Trains</h4>
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={dashboardData.train_wise_delays} margin={{ top: 5, right: 20, left: -20, bottom: 20 }}>
                  <XAxis dataKey="train_no" tick={{fill: '#b0b0b0', fontSize: 12}} />
                  <YAxis tick={{fill: '#b0b0b0', fontSize: 12}} />
                  <Tooltip cursor={{fill: 'rgba(255,255,255,0.05)'}} contentStyle={{ backgroundColor: 'rgba(20,20,20,0.9)', border: '1px solid #444', borderRadius: '8px', color: '#fff' }} />
                  <Bar dataKey="avg_delay" name="Avg Delay (min)" radius={[4, 4, 0, 0]}>
                    {dashboardData.train_wise_delays && dashboardData.train_wise_delays.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={`hsl(${10 + (index * 40)}, 80%, 60%)`} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>

            {/* Location-wise delays */}
            <div style={{ flex: '1 1 30%', minWidth: '300px', height: '280px' }}>
              <h4 style={{ textAlign: 'center', marginBottom: '1rem', color: '#f0f0f0' }}>Delays by Zone</h4>
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={dashboardData.zone_delay_heatmap} margin={{ top: 5, right: 20, left: -20, bottom: 20 }}>
                  <XAxis dataKey="zone" tick={{fill: '#b0b0b0', fontSize: 12}} />
                  <YAxis tick={{fill: '#b0b0b0', fontSize: 12}} />
                  <Tooltip cursor={{fill: 'rgba(255,255,255,0.05)'}} contentStyle={{ backgroundColor: 'rgba(20,20,20,0.9)', border: '1px solid #444', borderRadius: '8px', color: '#fff' }} />
                  <Bar dataKey="avg_delay" name="Avg Delay (min)" radius={[4, 4, 0, 0]}>
                    {dashboardData.zone_delay_heatmap && dashboardData.zone_delay_heatmap.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={`hsl(${120 + (index * 30)}, 70%, 50%)`} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>

            {/* Route-wise delays */}
            <div style={{ flex: '1 1 30%', minWidth: '300px', height: '280px' }}>
              <h4 style={{ textAlign: 'center', marginBottom: '1rem', color: '#f0f0f0' }}>Top 5 Delayed Routes</h4>
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={dashboardData.most_delayed_routes} layout="vertical" margin={{ top: 5, right: 20, left: 30, bottom: 20 }}>
                  <XAxis type="number" hide />
                  <YAxis type="category" dataKey="route" tick={{fill: '#b0b0b0', fontSize: 10}} width={90} axisLine={false} tickLine={false} />
                  <Tooltip cursor={{fill: 'rgba(255,255,255,0.05)'}} contentStyle={{ backgroundColor: 'rgba(20,20,20,0.9)', border: '1px solid #444', borderRadius: '8px', color: '#fff' }} />
                  <Bar dataKey="avg_delay" name="Avg Delay (min)" radius={[0, 4, 4, 0]}>
                    {dashboardData.most_delayed_routes && dashboardData.most_delayed_routes.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={`hsl(${40 + (index * 30)}, 90%, 50%)`} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>

          </div>
        </div>
      )}
    </>
  );
}

export default App;
