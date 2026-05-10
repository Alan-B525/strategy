import React from 'react';
import { ResponsiveContainer, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar, Legend } from 'recharts';
import { Box, Typography, Paper } from '@mui/material';
import type { SessionMetrics } from '../types';

interface StabilityRadarProps {
  metrics: SessionMetrics;
}

export const StabilityRadar: React.FC<StabilityRadarProps> = ({ metrics }) => {
  const data = Object.values(metrics.robots).map(r => ({
    subject: `Robot ${r.robot_id}`,
    stability: r.stability_score,
    distance: Math.min(100, r.distance_traveled * 10), // Normalizado para visualización
    jitter: 100 - Math.min(100, r.angular_jitter * 5),
    fullMark: 100,
  }));

  return (
    <Paper sx={{ p: 3, height: 400 }}>
      <Typography variant="h6" gutterBottom>PERFORMANCE TÉCNICA</Typography>
      <Typography variant="caption" color="text.secondary" display="block" sx={{ mb: 2 }}>
        Comparación de estabilidad y eficiencia entre robots
      </Typography>
      <ResponsiveContainer width="100%" height="100%">
        <RadarChart cx="50%" cy="50%" outerRadius="80%" data={data}>
          <PolarGrid />
          <PolarAngleAxis dataKey="subject" />
          <PolarRadiusAxis angle={30} domain={[0, 100]} />
          <Radar
            name="Estabilidad (PID)"
            dataKey="stability"
            stroke="#8884d8"
            fill="#8884d8"
            fillOpacity={0.6}
          />
          <Radar
            name="Control Angular"
            dataKey="jitter"
            stroke="#82ca9d"
            fill="#82ca9d"
            fillOpacity={0.6}
          />
          <Legend />
        </RadarChart>
      </ResponsiveContainer>
    </Paper>
  );
};
