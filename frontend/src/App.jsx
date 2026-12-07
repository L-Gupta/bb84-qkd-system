import React, { useState, useEffect } from 'react';
import { Shield } from 'lucide-react';
import api from './services/api';
import Controls from './components/Controls';
import Statistics from './components/Statistics';
import ErrorRate from './components/ErrorRate';
import Dashboard from './components/Dashboard';
import SecretKey from './components/SecretKey';
import ProtocolInfo from './components/ProtocolInfo';

const DEFAULT_CONFIGURATION = {
  key_length: 256,
  with_eavesdropper: false,
  eavesdropper_intercept_rate: 0.5,
  transmission_multiplier: 32,
  basis_z_probability: 0.5,
  channel_error_rate: 0,
  loss_rate: 0,
  parameter_failure: 1e-6,
  verification_failure: 1e-9,
  privacy_failure: 1e-9,
};

export default function App() {
  const [config, setConfig] = useState(DEFAULT_CONFIGURATION);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [backendReady, setBackendReady] = useState(false);

  // Check backend connectivity on mount
  useEffect(() => {
    const checkBackend = async () => {
      try {
        await api.healthCheck();
        setBackendReady(true);
      } catch {
        setBackendReady(false);
        setError('Backend not available. Ensure backend is running on port 8000');
      }
    };

    checkBackend();
  }, []);

  const runProtocol = async () => {
    setLoading(true);
    setError(null);
    setResult(null);
    
    try {
      const data = await api.executeProtocol(config);
      setResult(data);
    } catch (err) {
      const detail = err.response?.data?.detail;
      const errorMessage = Array.isArray(detail)
        ? detail.map(({ loc, msg }) => `${loc.at(-1)}: ${msg}`).join(' · ')
        : (typeof detail === 'string' && detail) || err.message || 'Failed to execute protocol';
      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-900 via-blue-900 to-indigo-900 p-8">
      <div className="max-w-6xl mx-auto">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="flex items-center justify-center gap-3 mb-4">
            <Shield className="w-12 h-12 text-cyan-400" />
            <h1 className="text-5xl font-bold text-white">BB84 QKD Protocol</h1>
          </div>
          <p className="text-xl text-blue-200">Quantum Key Distribution Simulator</p>
          <p className="text-sm text-blue-300 mt-2">Bennett &amp; Brassard (1984)</p>
        </div>

        {/* Controls */}
        <Controls
          config={config}
          setConfig={setConfig}
          loading={loading}
          onRunProtocol={runProtocol}
          error={error}
          backendReady={backendReady}
        />

        {/* Results */}
        {result && (
          <div className="space-y-6">
            <ErrorRate result={result} />
            <Statistics result={result} />
            <Dashboard result={result} />
            <SecretKey result={result} />
          </div>
        )}

        {/* Protocol Info */}
        <ProtocolInfo />
      </div>
    </div>
  );
}

