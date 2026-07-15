import React, { useEffect, useState } from 'react';
import api from '../api';

export default function ChangePointSummary() {
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    api.get('/api/changepoint/summary')
      .then(response => {
        setSummary(response.data);
        setLoading(false);
      })
      .catch(err => {
        console.error("Error fetching changepoint summary:", err);
        setError(err);
        setLoading(false);
      });
  }, []);

  if (loading) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 animate-pulse">
        {[1, 2, 3].map(i => (
          <div key={i} className="h-32 bg-slate-900 border border-slate-800 rounded-2xl"></div>
        ))}
      </div>
    );
  }

  if (error || !summary) {
    return (
      <div className="bg-rose-950/20 border border-rose-900/50 rounded-2xl p-6 text-center text-rose-400">
        Could not load Bayesian change-point model summary. Ensure `idata_change_point.nc` is present and the backend is running.
      </div>
    );
  }

  const { switchpoint, regimes } = summary;
  const isUpwardShift = regimes.pct_change > 0;

  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
      {/* MAP Change Point */}
      <div className="bg-slate-900/60 border border-slate-800 rounded-2xl p-6 relative overflow-hidden group hover:border-slate-700 transition-colors">
        <div className="absolute right-0 bottom-0 translate-x-4 translate-y-4 opacity-5 group-hover:opacity-10 transition-opacity">
          <svg className="w-32 h-32 text-indigo-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.5" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
        </div>
        <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider block mb-2">Estimated Structural Shift</span>
        <div className="font-bold text-2xl text-slate-100 bg-gradient-to-r from-indigo-400 to-indigo-200 bg-clip-text text-transparent">
          {new Date(switchpoint.map_date).toLocaleDateString(undefined, { year: 'numeric', month: 'long', day: 'numeric' })}
        </div>
        <div className="text-xs text-slate-400 mt-3 flex items-center gap-1.5">
          <span className="inline-block w-1.5 h-1.5 rounded-full bg-indigo-500"></span>
          94% Credible Interval: {new Date(switchpoint.hdi_low_date).toLocaleDateString()} &mdash; {new Date(switchpoint.hdi_high_date).toLocaleDateString()}
        </div>
      </div>

      {/* Regimes Means */}
      <div className="bg-slate-900/60 border border-slate-800 rounded-2xl p-6 relative overflow-hidden group hover:border-slate-700 transition-colors">
        <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider block mb-2">Average Price Comparison</span>
        <div className="flex items-center gap-4 mt-1">
          <div>
            <div className="text-slate-400 text-xs uppercase tracking-wider">Before</div>
            <div className="font-bold text-xl text-slate-200">${regimes.mu_1_mean.toFixed(2)}</div>
          </div>
          <div className="text-slate-600 font-light text-2xl">&rarr;</div>
          <div>
            <div className="text-indigo-400 text-xs uppercase tracking-wider">After</div>
            <div className="font-bold text-xl text-indigo-300">${regimes.mu_2_mean.toFixed(2)}</div>
          </div>
        </div>
        <div className="text-xs text-slate-400 mt-3 flex items-center gap-1.5">
          <span className="inline-block w-1.5 h-1.5 rounded-full bg-emerald-500"></span>
          Reflected change in global market levels
        </div>
      </div>

      {/* Percentage Shift */}
      <div className="bg-slate-900/60 border border-slate-800 rounded-2xl p-6 relative overflow-hidden group hover:border-slate-700 transition-colors">
        <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider block mb-2">Market Level Shift</span>
        <div className={`font-black text-3xl flex items-center gap-2 ${isUpwardShift ? 'text-emerald-400' : 'text-rose-400'}`}>
          <span>{isUpwardShift ? '+' : ''}{regimes.pct_change.toFixed(1)}%</span>
          <span className="text-base font-normal">({isUpwardShift ? 'Increase' : 'Decrease'})</span>
        </div>
        <div className="text-xs text-slate-400 mt-3 flex items-center gap-1.5">
          <span className={`inline-block w-1.5 h-1.5 rounded-full ${isUpwardShift ? 'bg-emerald-500' : 'bg-rose-500'}`}></span>
          Shift in mean oil prices around transition
        </div>
      </div>
    </div>
  );
}
