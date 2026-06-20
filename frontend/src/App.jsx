import { useState, useEffect } from 'react';
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts';

function App() {
  const [url, setUrl] = useState('');
  const [history, setHistory] = useState([]);
  const [selectedUrl, setSelectedUrl] = useState(null); // Единая переменная для выбора

  const fetchHistory = async () => {
    try {
      const res = await fetch('http://127.0.0.1:8000/prices');
      const data = await res.json();
      setHistory(data);
    } catch (e) {
      console.error("Ошибка загрузки истории:", e);
    }
  };

  useEffect(() => { fetchHistory(); }, []);

  const handleParse = async () => {
    await fetch('http://127.0.0.1:8000/parse', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url }),
    });
    fetchHistory();
  };

  // Фильтруем данные для графика по выбранному URL
  const chartData = history
    .filter(item => item.url === selectedUrl)
    .sort((a, b) => new Date(a.date) - new Date(b.date));

  return (
    <div style={{ padding: '20px', fontFamily: 'Arial', backgroundColor: '#1a1a1a', color: '#fff', minHeight: '100vh' }}>
      <h1>PriceTracker AI</h1>
      <input 
        value={url} 
        onChange={e => setUrl(e.target.value)} 
        placeholder="Вставь ссылку..." 
        style={{ padding: '8px', width: '300px', marginRight: '10px' }} 
      />
      <button onClick={handleParse} style={{ padding: '8px' }}>Отследить</button>

      <div style={{ display: 'flex', marginTop: '30px', height: '400px' }}>
        <div style={{ width: '30%', borderRight: '1px solid #444' }}>
          <h3>История товаров</h3>
          {Array.from(new Set(history.map(h => h.url))).map(u => (
            <div 
              key={u} 
              onClick={() => setSelectedUrl(u)} 
              style={{ padding: '10px', cursor: 'pointer', borderBottom: '1px solid #333', backgroundColor: selectedUrl === u ? '#333' : 'transparent' }}
            >
              {history.find(h => h.url === u).title || "Загрузка..."}
            </div>
          ))}
        </div>
        
        <div style={{ width: '70%', padding: '20px' }}>
          {selectedUrl ? (
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#444" />
                <XAxis dataKey="date" tickFormatter={d => new Date(d).toLocaleDateString()} stroke="#fff" />
                <YAxis stroke="#fff" />
                <Tooltip contentStyle={{ backgroundColor: '#333', border: 'none' }} />
                <Line type="monotone" dataKey="price" stroke="#82ca9d" strokeWidth={3} dot={{ r: 6 }} />
              </LineChart>
            </ResponsiveContainer>
          ) : (
            <p>Выберите товар из списка слева, чтобы увидеть график</p>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;