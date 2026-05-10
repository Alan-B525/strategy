import React, { useState, useEffect } from 'react';
import { Container, Box, Typography, Divider, Alert, Button } from '@mui/material';
import { SummaryCards } from './components/SummaryCards';
import { StabilityRadar } from './components/StabilityRadar';
import type { SessionMetrics } from './types';

const MOCK_METRICS: SessionMetrics = {
  level: 1,
  duration: 60,
  time_remaining: 45,
  score_yellow: 1,
  score_blue: 0,
  possession_yellow: 65,
  possession_blue: 35,
  status: 'running',
  robots: {
    0: { robot_id: 0, stability_score: 95, motor_stress: 10, distance_traveled: 5.2, angular_jitter: 1.2 },
    1: { robot_id: 1, stability_score: 82, motor_stress: 25, distance_traveled: 12.5, angular_jitter: 4.5 },
    2: { robot_id: 2, stability_score: 75, motor_stress: 30, distance_traveled: 15.0, angular_jitter: 8.1 },
  }
};

export const MetricsDashboard: React.FC = () => {
  const [metrics, setMetrics] = useState<SessionMetrics>(MOCK_METRICS);

  useEffect(() => {
    // Escuchar mensajes de la extensión de VS Code
    const handleMessage = (event: MessageEvent) => {
      const message = event.data;
      if (message.type === 'updateMetrics') {
        setMetrics(message.payload);
      }
    };

    window.addEventListener('message', handleMessage);
    return () => window.removeEventListener('message', handleMessage);
  }, []);

  return (
    <Container maxWidth="lg" sx={{ py: 4, bgcolor: '#f5f5f5', minHeight: '100vh' }}>
      <Box sx={{ mb: 4, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Box>
          <Typography variant="h4" fontWeight="bold">VSSS COMMANDER</Typography>
          <Typography variant="subtitle1" color="text.secondary">
            Desafío Nivel {metrics.level}: El Centinela
          </Typography>
        </Box>
        {metrics.status === 'finished' && (
          <Button variant="contained" color="success" size="large">
            VER REPORTE FINAL
          </Button>
        )}
      </Box>

      {metrics.status === 'finished' && (
        <Alert severity="info" sx={{ mb: 3 }}>
          El partido ha terminado. Analiza los datos abajo para mejorar tu estrategia.
        </Alert>
      )}

      <SummaryCards metrics={metrics} />

      <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr', md: '1fr 1fr' }, gap: 3 }}>
        <StabilityRadar metrics={metrics} />
        
        <Paper sx={{ p: 3, display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
          <Typography variant="h6" gutterBottom>INSIGHTS DE INGENIERÍA</Typography>
          <Divider sx={{ my: 1 }} />
          <Box sx={{ mt: 2 }}>
            <Alert icon={false} severity={metrics.robots[2].stability_score < 80 ? "warning" : "success"} sx={{ mb: 2 }}>
              <strong>Robot 2:</strong> {metrics.robots[2].stability_score < 80 
                ? "Detectada oscilación excesiva. Revisa la ganancia Kp en basic_movement.py" 
                : "Control de estabilidad óptimo."}
            </Alert>
            <Alert icon={false} severity={metrics.possession_yellow > 50 ? "success" : "info"} sx={{ mb: 2 }}>
              <strong>Táctica:</strong> {metrics.possession_yellow > 50
                ? "Buen dominio territorial. Estás manteniendo el juego en campo rival."
                : "El rival tiene la pelota. Considera ajustar tu lógica de interceptación."}
            </Alert>
          </Box>
        </Paper>
      </Box>
    </Container>
  );
};
