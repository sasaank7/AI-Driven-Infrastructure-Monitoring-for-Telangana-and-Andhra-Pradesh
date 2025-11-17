/**
 * Main Dashboard Component
 * AI Infrastructure Monitoring System
 * Displays map with potholes and illegal constructions
 */

import React, { useState, useEffect } from 'react';
import {
  Box,
  Grid,
  Paper,
  Typography,
  Card,
  CardContent,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Button,
  Chip,
  IconButton,
  Drawer
} from '@mui/material';
import {
  Warning,
  CheckCircle,
  HourglassEmpty,
  Construction,
  DirectionsCar,
  Refresh,
  FilterList
} from '@mui/icons-material';
import { MapContainer, TileLayer, Marker, Popup, Circle } from 'react-leaflet';
import { BarChart, Bar, LineChart, Line, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import 'leaflet/dist/leaflet.css';
import { api } from '../services/api';

interface PotholeData {
  id: number;
  latitude: number;
  longitude: number;
  severity: 'minor' | 'moderate' | 'severe';
  status: 'pending' | 'in_progress' | 'completed';
  detected_at: string;
  zone: string;
  ward: string;
}

interface ConstructionData {
  id: number;
  latitude: number;
  longitude: number;
  violation_type: string;
  status: string;
  zone: string;
}

interface DashboardStats {
  total_potholes: number;
  pending: number;
  in_progress: number;
  resolved: number;
  severity_breakdown: {
    minor: number;
    moderate: number;
    severe: number;
  };
  avg_resolution_time_hours: number;
  resolution_rate: number;
}

const Dashboard: React.FC = () => {
  const [potholes, setPotholes] = useState<PotholeData[]>([]);
  const [constructions, setConstructions] = useState<ConstructionData[]>([]);
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [selectedZone, setSelectedZone] = useState<string>('all');
  const [selectedFilter, setSelectedFilter] = useState<string>('all');
  const [mapCenter] = useState<[number, number]>([17.385044, 78.486671]); // Hyderabad
  const [filterDrawerOpen, setFilterDrawerOpen] = useState(false);

  // GHMC Zones
  const zones = [
    'All Zones',
    'Charminar',
    'Khairatabad',
    'Kukatpally',
    'L.B. Nagar',
    'Secunderabad',
    'Serilingampally'
  ];

  useEffect(() => {
    fetchDashboardData();
  }, [selectedZone, selectedFilter]);

  const fetchDashboardData = async () => {
    try {
      // Fetch potholes
      const potholeResponse = await api.get('/api/v1/potholes/list', {
        params: {
          zone: selectedZone === 'all' ? null : selectedZone,
          status: selectedFilter === 'all' ? null : selectedFilter
        }
      });
      setPotholes(potholeResponse.data.data || []);

      // Fetch statistics
      const statsResponse = await api.get('/api/v1/potholes/analytics/summary', {
        params: {
          zone: selectedZone === 'all' ? null : selectedZone
        }
      });
      setStats(statsResponse.data);

      // Fetch constructions
      const constructionResponse = await api.get('/api/v1/constructions/list', {
        params: {
          zone: selectedZone === 'all' ? null : selectedZone
        }
      });
      setConstructions(constructionResponse.data.data || []);

    } catch (error) {
      console.error('Error fetching dashboard data:', error);
    }
  };

  const getSeverityColor = (severity: string) => {
    const colors = {
      minor: '#4caf50',
      moderate: '#ff9800',
      severe: '#f44336'
    };
    return colors[severity as keyof typeof colors] || '#gray';
  };

  const getStatusIcon = (status: string) => {
    const icons = {
      pending: <HourglassEmpty />,
      in_progress: <Construction />,
      completed: <CheckCircle />
    };
    return icons[status as keyof typeof icons] || <Warning />;
  };

  const pieChartData = stats ? [
    { name: 'Minor', value: stats.severity_breakdown.minor, color: '#4caf50' },
    { name: 'Moderate', value: stats.severity_breakdown.moderate, color: '#ff9800' },
    { name: 'Severe', value: stats.severity_breakdown.severe, color: '#f44336' }
  ] : [];

  const statusChartData = stats ? [
    { name: 'Pending', value: stats.pending },
    { name: 'In Progress', value: stats.in_progress },
    { name: 'Resolved', value: stats.resolved }
  ] : [];

  return (
    <Box sx={{ flexGrow: 1, p: 3 }}>
      {/* Header */}
      <Box sx={{ mb: 3, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Typography variant="h4" component="h1" gutterBottom>
          Infrastructure Monitoring Dashboard
        </Typography>
        <Box>
          <IconButton onClick={() => setFilterDrawerOpen(true)} color="primary">
            <FilterList />
          </IconButton>
          <IconButton onClick={fetchDashboardData} color="primary">
            <Refresh />
          </IconButton>
        </Box>
      </Box>

      {/* Stats Cards */}
      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Total Issues
                  </Typography>
                  <Typography variant="h4">
                    {stats?.total_potholes || 0}
                  </Typography>
                </Box>
                <Warning sx={{ fontSize: 48, color: '#1976d2' }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Pending
                  </Typography>
                  <Typography variant="h4" sx={{ color: '#ff9800' }}>
                    {stats?.pending || 0}
                  </Typography>
                </Box>
                <HourglassEmpty sx={{ fontSize: 48, color: '#ff9800' }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Resolved
                  </Typography>
                  <Typography variant="h4" sx={{ color: '#4caf50' }}>
                    {stats?.resolved || 0}
                  </Typography>
                </Box>
                <CheckCircle sx={{ fontSize: 48, color: '#4caf50' }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Resolution Rate
                  </Typography>
                  <Typography variant="h4">
                    {stats?.resolution_rate.toFixed(1) || 0}%
                  </Typography>
                </Box>
                <DirectionsCar sx={{ fontSize: 48, color: '#9c27b0' }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Map and Charts */}
      <Grid container spacing={3}>
        {/* Map */}
        <Grid item xs={12} md={8}>
          <Paper sx={{ p: 2, height: 600 }}>
            <Typography variant="h6" gutterBottom>
              Geographic Distribution
            </Typography>
            <MapContainer
              center={mapCenter}
              zoom={12}
              style={{ height: '520px', width: '100%' }}
            >
              <TileLayer
                attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
                url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
              />

              {/* Pothole Markers */}
              {potholes.map((pothole) => (
                <Circle
                  key={`pothole-${pothole.id}`}
                  center={[pothole.latitude, pothole.longitude]}
                  radius={50}
                  fillColor={getSeverityColor(pothole.severity)}
                  color={getSeverityColor(pothole.severity)}
                  fillOpacity={0.6}
                >
                  <Popup>
                    <Box>
                      <Typography variant="subtitle2">Pothole #{pothole.id}</Typography>
                      <Chip
                        label={pothole.severity.toUpperCase()}
                        size="small"
                        sx={{
                          bgcolor: getSeverityColor(pothole.severity),
                          color: 'white',
                          my: 1
                        }}
                      />
                      <Typography variant="body2">Zone: {pothole.zone}</Typography>
                      <Typography variant="body2">Ward: {pothole.ward}</Typography>
                      <Typography variant="body2">Status: {pothole.status}</Typography>
                      <Button size="small" sx={{ mt: 1 }}>
                        View Details
                      </Button>
                    </Box>
                  </Popup>
                </Circle>
              ))}

              {/* Construction Violation Markers */}
              {constructions.map((construction) => (
                <Circle
                  key={`construction-${construction.id}`}
                  center={[construction.latitude, construction.longitude]}
                  radius={80}
                  fillColor="#9c27b0"
                  color="#9c27b0"
                  fillOpacity={0.5}
                >
                  <Popup>
                    <Box>
                      <Typography variant="subtitle2">
                        Construction Violation #{construction.id}
                      </Typography>
                      <Typography variant="body2">
                        Type: {construction.violation_type}
                      </Typography>
                      <Typography variant="body2">
                        Zone: {construction.zone}
                      </Typography>
                      <Button size="small" sx={{ mt: 1 }}>
                        View Details
                      </Button>
                    </Box>
                  </Popup>
                </Circle>
              ))}
            </MapContainer>
          </Paper>
        </Grid>

        {/* Charts */}
        <Grid item xs={12} md={4}>
          <Paper sx={{ p: 2, mb: 2, height: 280 }}>
            <Typography variant="h6" gutterBottom>
              Severity Breakdown
            </Typography>
            <ResponsiveContainer width="100%" height={220}>
              <PieChart>
                <Pie
                  data={pieChartData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, value }) => `${name}: ${value}`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {pieChartData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </Paper>

          <Paper sx={{ p: 2, height: 300 }}>
            <Typography variant="h6" gutterBottom>
              Status Distribution
            </Typography>
            <ResponsiveContainer width="100%" height={240}>
              <BarChart data={statusChartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="value" fill="#1976d2" />
              </BarChart>
            </ResponsiveContainer>
          </Paper>
        </Grid>
      </Grid>

      {/* Filter Drawer */}
      <Drawer
        anchor="right"
        open={filterDrawerOpen}
        onClose={() => setFilterDrawerOpen(false)}
      >
        <Box sx={{ width: 300, p: 3 }}>
          <Typography variant="h6" gutterBottom>
            Filters
          </Typography>

          <FormControl fullWidth sx={{ mt: 2 }}>
            <InputLabel>Zone</InputLabel>
            <Select
              value={selectedZone}
              label="Zone"
              onChange={(e) => setSelectedZone(e.target.value)}
            >
              <MenuItem value="all">All Zones</MenuItem>
              {zones.slice(1).map((zone) => (
                <MenuItem key={zone} value={zone}>{zone}</MenuItem>
              ))}
            </Select>
          </FormControl>

          <FormControl fullWidth sx={{ mt: 2 }}>
            <InputLabel>Status</InputLabel>
            <Select
              value={selectedFilter}
              label="Status"
              onChange={(e) => setSelectedFilter(e.target.value)}
            >
              <MenuItem value="all">All Status</MenuItem>
              <MenuItem value="pending">Pending</MenuItem>
              <MenuItem value="in_progress">In Progress</MenuItem>
              <MenuItem value="completed">Completed</MenuItem>
            </Select>
          </FormControl>

          <Button
            variant="contained"
            fullWidth
            sx={{ mt: 3 }}
            onClick={() => {
              fetchDashboardData();
              setFilterDrawerOpen(false);
            }}
          >
            Apply Filters
          </Button>
        </Box>
      </Drawer>
    </Box>
  );
};

export default Dashboard;
