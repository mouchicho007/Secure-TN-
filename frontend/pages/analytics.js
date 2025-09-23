import { useState, useEffect } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { useRouter } from 'next/router';

export default function AnalyticsPage() {
    const [summary, setSummary] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const router = useRouter();

    useEffect(() => {
        const fetchData = async () => {
            const token = localStorage.getItem('accessToken');
            if (!token) {
                router.push('/login');
                return;
            }
            try {
                const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/analytics/alerts/summary`, {
                    headers: { 'Authorization': `Bearer ${token}` }
                });
                if (!response.ok) {
                    throw new Error('Failed to fetch analytics summary');
                }
                const data = await response.json();
                setSummary(data);
            } catch (err) {
                setError(err.message);
            } finally {
                setLoading(false);
            }
        };
        fetchData();
    }, [router]);

    if (loading) return <div className="flex justify-center items-center h-screen">Chargement des analyses...</div>;
    if (error) return <div className="text-red-500">Erreur: {error}</div>;
    if (!summary) return <div className="flex justify-center items-center h-screen">Aucune donnée analytique disponible.</div>;

    return (
        <div className="p-6">
            <h1 className="text-2xl font-bold mb-6">Analyse des Menaces (30 derniers jours)</h1>
            
            <h2 className="text-xl font-semibold mb-4">Tendance des Alertes</h2>
            <div style={{ width: '100%', height: 300 }}>
                <ResponsiveContainer>
                    <BarChart data={summary.daily_trend}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="date" />
                        <YAxis />
                        <Tooltip />
                        <Legend />
                        <Bar dataKey="count" fill="#8884d8" name="Nombre d'alertes" />
                    </BarChart>
                </ResponsiveContainer>
            </div>
            
            <h2 className="text-xl font-semibold mt-8 mb-4">Répartition par Sévérité</h2>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {Object.entries(summary.severity_summary).map(([severity, count]) => (
                    <div key={severity} className="bg-white p-4 rounded shadow-md">
                        <p className="text-lg font-medium capitalize">{severity}</p>
                        <p className="text-3xl font-bold">{count}</p>
                    </div>
                ))}
            </div>
        </div>
    );
}


