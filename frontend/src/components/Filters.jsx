import React, { useState } from 'react';

export default function Filters({ onFilterChange }) {
  const [start, setStart] = useState('2000-01-01'); // Nice starting window
  const [end, setEnd] = useState('2022-12-31');
  const [category, setCategory] = useState('');

  const handleApply = (e) => {
    e.preventDefault();
    onFilterChange({ start, end, category });
  };

  const handleReset = () => {
    setStart('1987-05-20'); // Initial date of Brent dataset
    setEnd('2022-12-31');
    setCategory('');
    onFilterChange({ start: '1987-05-20', end: '2022-12-31', category: '' });
  };

  return (
    <form onSubmit={handleApply} className="bg-slate-900/60 border border-slate-800/80 rounded-2xl p-6 backdrop-blur-sm">
      <div className="flex flex-col lg:flex-row items-end gap-4">
        {/* Date Inputs */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 flex-1 w-full">
          <div>
            <label className="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">Start Date</label>
            <input
              type="date"
              value={start}
              onChange={(e) => setStart(e.target.value)}
              className="w-full bg-slate-950 border border-slate-800 hover:border-slate-700 focus:border-indigo-500 rounded-xl px-4 py-3 text-sm text-slate-100 outline-none transition-colors"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">End Date</label>
            <input
              type="date"
              value={end}
              onChange={(e) => setEnd(e.target.value)}
              className="w-full bg-slate-950 border border-slate-800 hover:border-slate-700 focus:border-indigo-500 rounded-xl px-4 py-3 text-sm text-slate-100 outline-none transition-colors"
            />
          </div>
        </div>

        {/* Category Input */}
        <div className="w-full lg:w-1/3">
          <label className="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">Event Category</label>
          <select
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            className="w-full bg-slate-950 border border-slate-800 hover:border-slate-700 focus:border-indigo-500 rounded-xl px-4 py-3 text-sm text-slate-100 outline-none transition-colors"
          >
            <option value="">All Categories</option>
            <option value="War / Conflict">War / Conflict</option>
            <option value="OPEC Decision">OPEC Decision</option>
            <option value="Economic Sanction">Economic Sanction</option>
            <option value="Crisis">Crisis</option>
            <option value="Policy / Accord">Policy / Accord</option>
          </select>
        </div>

        {/* Buttons */}
        <div className="flex gap-2 w-full lg:w-auto">
          <button
            type="submit"
            className="flex-1 lg:flex-initial bg-indigo-600 hover:bg-indigo-500 active:bg-indigo-700 text-white font-semibold text-sm rounded-xl px-6 py-3 transition-colors shadow-lg shadow-indigo-600/10"
          >
            Apply Filters
          </button>
          <button
            type="button"
            onClick={handleReset}
            className="bg-slate-800 hover:bg-slate-700 active:bg-slate-900 text-slate-300 font-semibold text-sm rounded-xl px-4 py-3 transition-colors"
          >
            Reset
          </button>
        </div>
      </div>
    </form>
  );
}
