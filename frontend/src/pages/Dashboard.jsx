import React, { useState } from 'react';
import Layout from '../components/Layout';
import Filters from '../components/Filters';
import ChangePointSummary from '../components/ChangePointSummary';
import PriceChart from '../components/PriceChart';
import EventsTable from '../components/EventsTable';

export default function Dashboard() {
  const [filters, setFilters] = useState({
    start: '2000-01-01',
    end: '2022-12-31',
    category: ''
  });

  const [selectedEventDate, setSelectedEventDate] = useState(null);

  const handleFilterChange = (newFilters) => {
    setFilters(newFilters);
    setSelectedEventDate(null); // Reset highlighted dot when filters change
  };

  const handleSelectEvent = (dateStr) => {
    setSelectedEventDate(dateStr);
    // Smoothly scroll user up to the chart if they are far down
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  return (
    <Layout>
      {/* Title section */}
      <div className="space-y-2">
        <h1 className="text-3xl font-extrabold text-slate-100 bg-gradient-to-r from-slate-100 via-indigo-200 to-indigo-400 bg-clip-text text-transparent tracking-tight">
          Interactive Analysis Hub
        </h1>
        <p className="text-sm text-slate-400 max-w-2xl">
          Explore price trends, locate structural changes computed using Bayesian model parameters, and analyze event overlaps.
        </p>
      </div>

      {/* Grid of stats and filters */}
      <div className="space-y-6">
        {/* Filters */}
        <Filters onFilterChange={handleFilterChange} />

        {/* Change-point Stat Summary */}
        <ChangePointSummary />

        {/* Main Chart */}
        <PriceChart 
          start={filters.start} 
          end={filters.end} 
          selectedEventDate={selectedEventDate} 
        />

        {/* Events list */}
        <EventsTable 
          start={filters.start} 
          end={filters.end} 
          category={filters.category} 
          onSelectEvent={handleSelectEvent}
          selectedEventDate={selectedEventDate}
        />
      </div>
    </Layout>
  );
}
