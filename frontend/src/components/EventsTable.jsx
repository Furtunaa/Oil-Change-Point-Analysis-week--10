import React, { useEffect, useState } from 'react';
import api from '../api';

export default function EventsTable({ start, end, category, onSelectEvent, selectedEventDate }) {
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    api.get('/api/events', { params: { start, end, category } })
      .then(response => {
        setEvents(response.data.data);
        setLoading(false);
      })
      .catch(err => {
        console.error("Error loading events:", err);
        setLoading(false);
      });
  }, [start, end, category]);

  const getCategoryColor = (cat) => {
    switch (cat?.toLowerCase()) {
      case 'war / conflict':
      case 'war':
        return 'bg-rose-500/10 text-rose-400 border-rose-500/20';
      case 'opec decision':
      case 'opec':
        return 'bg-sky-500/10 text-sky-400 border-sky-500/20';
      case 'economic sanction':
      case 'sanction':
        return 'bg-amber-500/10 text-amber-400 border-amber-500/20';
      case 'crisis':
        return 'bg-purple-500/10 text-purple-400 border-purple-500/20';
      default:
        return 'bg-slate-500/10 text-slate-400 border-slate-500/20';
    }
  };

  if (loading) {
    return (
      <div className="bg-slate-900/60 border border-slate-800 rounded-2xl p-6 space-y-4 animate-pulse">
        <div className="h-6 w-48 bg-slate-800 rounded"></div>
        <div className="space-y-2">
          {[1, 2, 3].map(i => (
            <div key={i} className="h-16 bg-slate-800/50 rounded-xl"></div>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="bg-slate-900/60 border border-slate-800 rounded-2xl p-6 relative">
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 mb-6">
        <div>
          <h2 className="text-xl font-bold text-slate-100 bg-gradient-to-r from-slate-100 to-slate-400 bg-clip-text text-transparent">
            Geopolitical & Macroeconomic Events
          </h2>
          <p className="text-xs text-slate-400 mt-1">Select an event below to locate and highlight it on the price trend chart.</p>
        </div>
        <span className="text-xs font-semibold px-2.5 py-1 bg-slate-800 text-slate-300 rounded-full border border-slate-700">
          {events.length} Events Found
        </span>
      </div>

      {!events.length ? (
        <div className="text-center py-12 text-slate-500 border border-dashed border-slate-800 rounded-xl">
          No events match the selected criteria and date range.
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-slate-800 text-xs text-slate-400 uppercase tracking-wider font-semibold">
                <th className="pb-3 pl-2">Date</th>
                <th className="pb-3">Category</th>
                <th className="pb-3">Event</th>
                <th className="pb-3 hidden md:table-cell">Description</th>
                <th className="pb-3 text-right pr-2">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/50 text-sm">
              {events.map((evt, idx) => {
                const isSelected = selectedEventDate === evt.date;
                return (
                  <tr
                    key={idx}
                    className={`group transition-colors ${
                      isSelected 
                        ? 'bg-indigo-600/10 border-l-2 border-l-indigo-500' 
                        : 'hover:bg-slate-800/30'
                    }`}
                  >
                    <td className="py-4 pl-2 font-mono text-xs text-slate-300">
                      {new Date(evt.date).toLocaleDateString()}
                    </td>
                    <td className="py-4">
                      <span className={`inline-block text-xs px-2.5 py-0.5 rounded-full border ${getCategoryColor(evt.category)}`}>
                        {evt.category}
                      </span>
                    </td>
                    <td className="py-4 font-semibold text-slate-200">{evt.event}</td>
                    <td className="py-4 text-slate-400 max-w-xs truncate hidden md:table-cell" title={evt.description}>
                      {evt.description}
                    </td>
                    <td className="py-4 text-right pr-2">
                      <button
                        onClick={() => onSelectEvent(evt.date)}
                        className={`text-xs font-semibold px-3 py-1.5 rounded-lg border transition-all ${
                          isSelected
                            ? 'bg-indigo-600 border-indigo-500 text-white'
                            : 'border-slate-800 text-slate-300 hover:border-indigo-500 hover:text-indigo-400'
                        }`}
                      >
                        {isSelected ? 'Highlighted' : 'Locate'}
                      </button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
