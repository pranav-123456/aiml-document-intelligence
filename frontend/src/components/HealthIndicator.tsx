import { useState, useEffect } from 'react';
import './HealthIndicator.css';

interface HealthStatus {
  status: 'healthy' | 'unhealthy' | 'unknown';
  application?: {
    name: string;
    version: string;
  };
  python?: {
    version: string;
  };
}

function HealthIndicator() {
  const [health, setHealth] = useState<HealthStatus>({ status: 'unknown' });
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const checkHealth = async () => {
      try {
        const response = await fetch('/api/health');
        if (response.ok) {
          const data = await response.json();
          setHealth(data);
        } else {
          setHealth({ status: 'unhealthy' });
        }
      } catch (error) {
        setHealth({ status: 'unhealthy' });
      } finally {
        setIsLoading(false);
      }
    };

    checkHealth();
    const interval = setInterval(checkHealth, 30000); // Check every 30 seconds

    return () => clearInterval(interval);
  }, []);

  if (isLoading) {
    return (
      <div className="health-indicator loading">
        <span className="health-dot">⏳</span>
        <span>Connecting...</span>
      </div>
    );
  }

  const statusConfig = {
    healthy: { emoji: '✅', text: 'Connected', className: 'healthy' },
    unhealthy: { emoji: '❌', text: 'Disconnected', className: 'unhealthy' },
    unknown: { emoji: '❓', text: 'Unknown', className: 'unknown' },
  };

  const config = statusConfig[health.status];

  return (
    <div className={`health-indicator ${config.className}`} title={
      health.application 
        ? `${health.application.name} v${health.application.version}\nPython ${health.python?.version}`
        : 'Backend connection status'
    }>
      <span className="health-dot">{config.emoji}</span>
      <span className="health-text">{config.text}</span>
    </div>
  );
}

export default HealthIndicator;
