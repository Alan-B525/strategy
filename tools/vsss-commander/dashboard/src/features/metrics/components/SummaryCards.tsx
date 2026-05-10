import React from 'react';
import { Box, Typography, Paper, Grid, LinearProgress } from '@mui/material';
import type { SessionMetrics } from '../types';

interface SummaryCardsProps {
  metrics: SessionMetrics;
}

export const SummaryCards: React.FC<SummaryCardsProps> = ({ metrics }) => {
  return (
    <Box sx={{ flexGrow: 1, mb: 3 }}>
      <Grid container spacing={3}>
        {/* Marcador */}
        <Grid item xs={12} md={4}>
          <Paper sx={{ p: 2, textAlign: 'center', bgcolor: 'primary.dark', color: 'white' }}>
            <Typography variant="h6">MARCADOR</Typography>
            <Typography variant="h3">
              {metrics.score_yellow} - {metrics.score_blue}
            </Typography>
            <Typography variant="caption">
              AMARILLO (ALUMNO) vs AZUL (JEFE)
            </Typography>
          </Paper>
        </Grid>

        {/* Posesión */}
        <Grid item xs={12} md={4}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="h6" gutterBottom>POSESIÓN TÁCTICA</Typography>
            <Box sx={{ display: 'flex', alignItems: 'center' }}>
              <Box sx={{ width: '100%', mr: 1 }}>
                <LinearProgress 
                  variant="determinate" 
                  value={metrics.possession_yellow} 
                  sx={{ height: 10, borderRadius: 5 }}
                />
              </Box>
              <Box sx={{ minWidth: 35 }}>
                <Typography variant="body2" color="text.secondary">
                  {Math.round(metrics.possession_yellow)}%
                </Typography>
              </Box>
            </Box>
            <Typography variant="caption" display="block" sx={{ mt: 1 }}>
              Tiempo en campo rival (Ofensiva)
            </Typography>
          </Paper>
        </Grid>

        {/* Tiempo */}
        <Grid item xs={12} md={4}>
          <Paper sx={{ p: 2, textAlign: 'center' }}>
            <Typography variant="h6">TIEMPO RESTANTE</Typography>
            <Typography variant="h3" color={metrics.time_remaining < 10 ? 'error' : 'inherit'}>
              {Math.round(metrics.time_remaining)}s
            </Typography>
            <Typography variant="caption">
              STATUS: {metrics.status.toUpperCase()}
            </Typography>
          </Paper>
        </Grid>
      </Grid>
    </Box>
  );
};
