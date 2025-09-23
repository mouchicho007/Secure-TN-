import { useState, useEffect } from 'react';
import { useRouter } from 'next/router';

export default function ConnectorsPage() {
    const [connectorType, setConnectorType] = useState('aws');
    const [accessKey, setAccessKey] = useState('');
    const [secretKey, setSecretKey] = useState('');
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const router = useRouter();

    useEffect(() => {
        const token = localStorage.getItem('accessToken');
        if (!token) {
            router.push('/login');
        }
        setLoading(false);
    }, [router]);

    const handleAddConnector = async (e) => {
        e.preventDefault();
        const token = localStorage.getItem('accessToken');
        
        try {
            const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/product/connectors`, {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${token}`,
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    type: connectorType,
                    credentials: { access_key: accessKey, secret_key: secretKey } // Sera chiffré par le backend
                }),
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.detail || 'Erreur lors de l\'ajout du connecteur.');
            }

            alert('Connecteur ajouté avec succès ! La vérification est en cours.');
            setAccessKey('');
            setSecretKey('');
        } catch (err) {
            setError(err.message);
        }
    };

    if (loading) return <div className="flex justify-center items-center h-screen">Chargement...</div>;
    if (error) return <div className="text-red-500">Erreur: {error}</div>;

    return (
        <div className="p-6">
            <h1 className="text-2xl font-bold mb-4">Gérer les Connecteurs</h1>
            <form onSubmit={handleAddConnector} className="bg-white p-6 rounded shadow-md max-w-md">
                <div className="mb-4">
                    <label className="block text-gray-700 mb-2">Type de Connecteur</label>
                    <select value={connectorType} onChange={e => setConnectorType(e.target.value)} className="w-full p-2 border rounded">
                        <option value="aws">AWS CloudTrail</option>
                        <option value="m365">Microsoft 365</option>
                    </select>
                </div>
                <div className="mb-4">
                    <label className="block text-gray-700 mb-2">Access Key ID</label>
                    <input type="text" value={accessKey} onChange={e => setAccessKey(e.target.value)} className="w-full p-2 border rounded" />
                </div>
                <div className="mb-4">
                    <label className="block text-gray-700 mb-2">Secret Access Key</label>
                    <input type="password" value={secretKey} onChange={e => setSecretKey(e.target.value)} className="w-full p-2 border rounded" />
                </div>
                <button type="submit" className="w-full bg-indigo-500 text-white py-2 rounded hover:bg-indigo-600">
                    Ajouter et Vérifier
                </button>
            </form>
        </div>
    );
}


