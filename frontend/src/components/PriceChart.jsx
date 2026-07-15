import React, { useEffect, useState } from 'react';
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  ReferenceLine,
  ReferenceDot,
  CartesianGrid
} from 'recharts';
import api from '../api';

export default function PriceChart({ start, end, selectedEventDate }) {
  const [data, setData] = useState([]);
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [drilldownData, setDrilldownData] = useState(null);

  useEffect(() => {
    setLoading(true);
    // Fetch prices with selected dates
    const fetchPrices = api.get('/api/prices', { params: { start, end } });
    const fetchSummary = api.get('/api/changepoint/summary');

    Promise.all([fetchPrices, fetchSummary])
      .then(([pricesRes, summaryRes]) => {
        const formattedData = pricesRes.data.data.map(d => ({
          ...d,
          // Store epoch timestamp for Recharts numeric scale representation
          timestamp: new Date(d.Date).getTime(),
          DateStr: d.Date.split('T')[0]
        }));
        setData(formattedData);
        setSummary(summaryRes.data);
        setLoading(false);
      })
      .catch(err => {
        console.error("Error fetching chart data:", err);
        setLoading(false);
      });
  }, [start, end]);

  // Compute 60-day window metrics for drill-down modal around a selected point
  const handleChartClick = (state) => {
    if (!state || !state.activePayload || state.activePayload.length === 0) return;
    const clickedPoint = state.activePayload[0].payload;
    const clickedIdx = data.findIndex(d => d.timestamp === clickedPoint.timestamp);
    if (clickedIdx === -1) return;

    // Define 30 days before and after index range
    const startIdx = Math.max(0, clickedIdx - 30);
    const endIdx = Math.min(data.length - 1, clickedIdx + 30);
    const subset = data.slice(startIdx, endIdx + 1);

    // Calculate metrics
    const prices = subset.map(d => d.Price);
    const avgPrice = prices.reduce((a, b) => a + b, 0) / prices.length;
    const maxPrice = Math.max(...prices);
    const minPrice = Math.min(...prices);
    
    // Log returns volatility
    const returns = [];
    for (let i = 1; i < prices.length; i++) {
      returns.push(Math.log(prices[i] / prices[i - 1]));
    }
    const meanReturn = returns.reduce((a, b) => a + b, 0) / returns.length;
    const variance = returns.reduce((a, b) => a + Math.pow(b - meanReturn, 2), 0) / returns.length;
    const volatility = Math.sqrt(variance) * Math.sqrt(252) * 100; // Annualized percentage volatility

    // Get event for the exact day if any
    api.get('/api/events', { params: { start: clickedPoint.DateStr, end: clickedPoint.DateStr } })
      .then(res => {
        setDrilldownData({
          date: clickedPoint.DateStr,
          price: clickedPoint.Price,
          avgPrice,
          maxPrice,
          minPrice,
          volatility,
          events: res.data.data
        });
      });
  };

  const getEventDotX = () => {
    if (!selectedEventDate) return null;
    const targetTime = new Date(selectedEventDate).getTime();
    // Find closest date in dataset
    const closest = data.reduce((prev, curr) => {
      return Math.abs(curr.timestamp - targetTime) < Math.abs(prev.timestamp - targetTime) ? curr : prev;
    }, data[0] || {});
    return closest.timestamp;
  };

  const getEventDotY = () => {
    if (!selectedEventDate) return null;
    const targetTime = new Date(selectedEventDate).getTime();
    const closest = data.reduce((prev, curr) => {
      return Math.abs(curr.timestamp - targetTime) < Math.abs(prev.timestamp - targetTime) ? curr : prev;
    }, data[0] || {});
    return closest.Price;
  };

  if (loading) {
    return (
      <div className="bg-slate-900/60 border border-slate-800 rounded-2xl p-6 h-[450px] flex items-center justify-center animate-pulse">
        <span className="text-slate-400 text-sm">Loading price data & modeling layers...</span>
      </div>
    );
  }

  const switchPointDate = summary?.switchpoint?.map_date;
  const hdiLow = summary?.switchpoint?.hdi_low_date;
  const hdiHigh = summary?.switchpoint?.hdi_high_date;

  const highlightedX = getEventDotX();
  const highlightedY = getEventDotY();

  return (
    <div className="bg-slate-900/60 border border-slate-800 rounded-2xl p-6 relative">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 mb-6">
        <div>
          <h2 className="text-xl font-bold text-slate-100 bg-gradient-to-r from-slate-100 to-slate-400 bg-clip-text text-transparent">
            Brent Crude Price Analysis & Transitions
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Click anywhere on the chart line to drill down and inspect localized market indicators (60-day window).
          </p>
        </div>
        
        {/* Legend */}
        <div className="flex flex-wrap gap-4 text-xs">
          <div className="flex items-center gap-2">
            <span className="inline-block w-3 h-0.5 bg-indigo-500"></span>
            <span className="text-slate-300">Brent Crude Price</span>
          </div>
          {switchPointDate && (
            <div className="flex items-center gap-2">
              <span className="inline-block w-3 h-0.5 bg-rose-500 border-t border-dashed"></span>
              <span className="text-slate-300">MAP Change-Point</span>
            </div>
          )}
          {hdiLow && (
            <div className="flex items-center gap-2">
              <span className="inline-block w-3 h-2 bg-rose-500/10 border border-rose-500/20"></span>
              <span className="text-slate-300">94% Credible Interval</span>
            </div>
          )}
          {selectedEventDate && (
            <div className="flex items-center gap-2">
              <span className="inline-block w-2.5 h-2.5 rounded-full bg-amber-500 animate-ping"></span>
              <span className="text-slate-300 font-semibold">Active Geopolitical Event</span>
            </div>
          )}
        </div>
      </div>

      <div className="h-[400px] w-full">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart
            data={data}
            onClick={handleChartClick}
            margin={{ top: 10, right: 10, left: -20, bottom: 0 }}
          >
            <defs>
              <linearGradient id="colorPrice" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#6366f1" stopOpacity={0.2}/>
                <stop offset="95%" stopColor="#6366f1" stopOpacity={0.0}/>
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" opacity={0.5} />
            <XAxis
              dataKey="timestamp"
              type="number"
              domain={['dataMin', 'dataMax']}
              tickFormatter={(t) => new Date(t).toLocaleDateString(undefined, { year: '2-digit', month: 'short' })}
              stroke="#64748b"
              fontSize={11}
            />
            <YAxis
              domain={['auto', 'auto']}
              stroke="#64748b"
              fontSize={11}
              tickFormatter={(val) => `$${val}`}
            />
            <Tooltip
              contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '12px' }}
              labelFormatter={(t) => new Date(t).toLocaleDateString(undefined, { year: 'numeric', month: 'long', day: 'numeric' })}
              formatter={(val) => [`$${parseFloat(val).toFixed(2)}`, 'Brent Price']}
            />
            <Area
              type="monotone"
              dataKey="Price"
              stroke="#6366f1"
              strokeWidth={2}
              fillOpacity={1}
              fill="url(#colorPrice)"
            />

            {/* Change-point layers */}
            {switchPointDate && (
              <ReferenceLine
                x={new Date(switchPointDate).getTime()}
                stroke="#f43f5e"
                strokeWidth={1.5}
                strokeDasharray="4 4"
              />
            )}

            {hdiLow && hdiHigh && (
              <ReferenceLine
                x={new Date(hdiLow).getTime()}
                stroke="#f43f5e"
                strokeWidth={1}
                strokeOpacity={0.3}
              />
            )}
            {hdiLow && hdiHigh && (
              <ReferenceLine
                x={new Date(hdiHigh).getTime()}
                stroke="#f43f5e"
                strokeWidth={1}
                strokeOpacity={0.3}
              />
            )}

            {/* Highlighted Event Marker */}
            {highlightedX && (
              <ReferenceLine
                x={highlightedX}
                stroke="#f59e0b"
                strokeWidth={2}
                strokeDasharray="3 3"
              />
            )}
            {highlightedX && highlightedY && (
              <ReferenceDot
                x={highlightedX}
                y={highlightedY}
                r={6}
                fill="#f59e0b"
                stroke="#fff"
                strokeWidth={2}
                className="animate-pulse"
              />
            )}
          </AreaChart>
        </ResponsiveContainer>
      </div>

      {/* Drill-down modal */}
      {drilldownData && (
        <div className="fixed inset-0 bg-slate-950/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-slate-900 border border-slate-800 rounded-3xl p-6 max-w-lg w-full space-y-6 shadow-2xl relative">
            <button
              onClick={() => setDrilldownData(null)}
              className="absolute right-4 top-4 text-slate-400 hover:text-slate-200 text-sm font-semibold px-2 py-1 bg-slate-850 rounded-lg hover:bg-slate-800 transition-colors"
            >
              ✕ Close
            </button>

            <div>
              <h3 className="text-xl font-bold text-slate-100">Localized Market Drill-down</h3>
              <p className="text-xs text-indigo-400 font-mono mt-1">Central Date: {new Date(drilldownData.date).toLocaleDateString(undefined, { year: 'numeric', month: 'long', day: 'numeric' })}</p>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div className="bg-slate-950/60 p-4 rounded-2xl border border-slate-800/80">
                <span className="text-[10px] uppercase font-bold text-slate-500 block mb-1">Spot Price</span>
                <span className="text-xl font-bold text-slate-100">${drilldownData.price.toFixed(2)}</span>
              </div>
              <div className="bg-slate-950/60 p-4 rounded-2xl border border-slate-800/80">
                <span className="text-[10px] uppercase font-bold text-slate-500 block mb-1">Annualized Volatility</span>
                <span className="text-xl font-bold text-amber-400">{drilldownData.volatility.toFixed(1)}%</span>
              </div>
              <div className="bg-slate-950/60 p-4 rounded-2xl border border-slate-800/80">
                <span className="text-[10px] uppercase font-bold text-slate-500 block mb-1">60-Day Avg Price</span>
                <span className="text-xl font-bold text-slate-100">${drilldownData.avgPrice.toFixed(2)}</span>
              </div>
              <div className="bg-slate-950/60 p-4 rounded-2xl border border-slate-800/80">
                <span className="text-[10px] uppercase font-bold text-slate-500 block mb-1">60-Day Range</span>
                <span className="text-sm font-bold text-slate-100">${drilldownData.minPrice.toFixed(1)} - ${drilldownData.maxPrice.toFixed(1)}</span>
              </div>
            </div>

            <div>
              <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider block mb-3">Event Correlation (Exact Day)</span>
              {drilldownData.events.length === 0 ? (
                <p className="text-xs text-slate-500 italic bg-slate-950/40 p-4 rounded-xl text-center">No major geopolitical events logged on this date.</p>
              ) : (
                drilldownData.events.map((evt, idx) => (
                  <div key={idx} className="bg-slate-950/80 border border-slate-800 p-4 rounded-2xl space-y-1">
                    <div className="flex justify-between items-center">
                      <span className="text-xs font-semibold text-indigo-400">{evt.event}</span>
                      <span className="text-[10px] px-2 py-0.5 rounded-full border border-indigo-500/20 bg-indigo-500/10 text-indigo-300 uppercase font-bold">{evt.category}</span>
                    </div>
                    <p className="text-xs text-slate-400 leading-relaxed mt-2">{evt.description}</p>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
