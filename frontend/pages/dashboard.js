import React, { useState, useEffect } from 'react';
import Header from '../components/Header';
import Sidebar from '../components/Sidebar';
import StatCard from '../components/StatCard';
import { useRouter } from 'next/router';

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const router = useRouter();

  useEffect(() => {
    const fetchDashboardData = async () => {
      const token = localStorage.getItem('accessToken');
      if (!token) {
        router.push('/login');
        return;
      }

      try {
        // Fetch user info to check onboarding status and role
        const userResponse = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/users/me`, {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        });
        if (!userResponse.ok) {
          throw new Error('Failed to fetch user data');
        }
        const userData = await userResponse.json();
        if (!userData.has_completed_onboarding) {
          router.push('/onboarding/welcome');
          return;
        }

        // Fetch alerts
        const alertsResponse = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/product/alerts`, {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        });
        if (!alertsResponse.ok) {
          throw new Error('Failed to fetch alerts');
        }
        const alertsData = await alertsResponse.json();
        setAlerts(alertsData);

        // Fetch analytics summary
        const analyticsResponse = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/analytics/alerts/summary`, {
          headers: {
            'Authorization': `Bearer ${token}`
          }
        });
        if (!analyticsResponse.ok) {
          throw new Error('Failed to fetch analytics summary');
        }
        const analyticsData = await analyticsResponse.json();
        setStats({
          alerts: {
            critical: analyticsData.severity_summary.critical || 0,
            high: analyticsData.severity_summary.high || 0,
            medium: analyticsData.severity_summary.medium || 0,
            new: alertsData.filter(alert => alert.status === 'new').length
          },
          daily_trend: analyticsData.daily_trend
        });

      } catch (err) {
        setError(err.message);
        if (err.message.includes('401')) {
          router.push('/login');
        }
      } finally {
        setLoading(false);
      }
    };

    fetchDashboardData();
  }, []);

  const handleUpdateStatus = async (alertId, newStatus) => {
    const token = localStorage.getItem('accessToken');
    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/product/alerts/${alertId}/status`, {
        method: 'PATCH',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ status: newStatus }),
      });
      if (!response.ok) {
        throw new Error('Failed to update alert status');
      }
      // Refresh alerts after update
      const updatedAlerts = alerts.map(alert =>
        alert.id === alertId ? { ...alert, status: newStatus } : alert
      );
      setAlerts(updatedAlerts);
    } catch (err) {
      setError(err.message);
    }
  };

  if (loading) return <div className="flex justify-center items-center h-screen">Chargement...</div>;
  if (error) return <div className="flex justify-center items-center h-screen">Erreur: {error}</div>;
  if (!stats) return <div className="flex justify-center items-center h-screen">Aucune donnée disponible.</div>;

  return (
    <div className="flex h-screen bg-gray-100 font-sans">
      <Sidebar />

      <div className="flex-1 flex flex-col overflow-hidden">
        <Header user={{ name: "Moez Manai" }} /> {/* User name should come from user data */}

        <main className="flex-1 overflow-x-hidden overflow-y-auto bg-gray-200 p-6">
          <div className="container mx-auto">
            <h1 className="text-3xl font-semibold text-gray-800 mb-6">
              Tableau de Bord de Sécurité
            </h1>

            {/* Section des métriques clés */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-6">
              <StatCard title="Alertes Critiques" value={stats.alerts.critical} color="red" />
              <StatCard title="Alertes Élevées" value={stats.alerts.high} color="orange" />
              <StatCard title="Nouvelles Alertes" value={stats.alerts.new} color="indigo" />
              <StatCard title="Alertes Moyennes" value={stats.alerts.medium} />
            </div>

            {/* Section des alertes récentes */}
            <div className="bg-white shadow-md rounded-lg p-6">
              <h2 className="text-xl font-semibold text-gray-700 mb-4">Alertes Récentes</h2>
              <div className="divide-y divide-gray-200">
                {alerts.length > 0 ? (
                  alerts.map(alert => (
                    <div key={alert.id} className="py-4 flex items-center">
                      <div className={`w-4 h-4 rounded-full ${alert.severity === 'critical' ? 'bg-red-500' : alert.severity === 'high' ? 'bg-orange-500' : 'bg-yellow-500'} mr-4`}></div>
                      <div className="flex-1">
                        <p className="font-semibold text-gray-800">{alert.title}</p>
                        <p className="text-sm text-gray-500">{alert.description}</p>
                      </div>
                      <span className="text-sm text-gray-500 mr-4">{new Date(alert.timestamp).toLocaleString()}</span>
                      <div className="ml-auto flex gap-2">
                        {alert.status === 'new' && (
                          <button onClick={() => handleUpdateStatus(alert.id, 'acknowledged')}
                                  className="text-sm bg-blue-100 text-blue-800 px-2 py-1 rounded">
                            Acquitter
                          </button>
                        )}
                        {alert.status === 'acknowledged' && (
                          <button onClick={() => handleUpdateStatus(alert.id, 'resolved')}
                                  className="text-sm bg-green-100 text-green-800 px-2 py-1 rounded">
                            Marquer comme Résolue
                          </button>
                        )}
                        {alert.status === 'resolved' && (
                          <span className="text-sm text-gray-500">Résolue</span>
                        )}
                      </div>
                    </div>
                  ))
                ) : (
                  <p className="text-gray-500">Aucune alerte récente.</p>
                )}
              </div>
            </div>
          </div>
        </main>
      </div>
    </div>
  );
}


