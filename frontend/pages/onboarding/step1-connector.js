import { useState } from 'react';
import { useRouter } from 'next/router';

export default function Step1ConnectorOnboarding() {
    const [connectorType, setConnectorType] = useState('aws');
    const [accessKey, setAccessKey] = useState('');
    const [secretKey, setSecretKey] = useState('');
    const [error, setError] = useState(null);
    const [isAdding, setIsAdding] = useState(false);
    const router = useRouter();

    const handleAddConnector = async (e) => {
        e.preventDefault();
        setIsAdding(true);
        setError(null);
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
            router.push('/onboarding/finish');
        } catch (err) {
            setError(err.message);
        } finally {
            setIsAdding(false);
        }
    };

    return (
        <div className="flex items-center justify-center min-h-screen bg-gray-100">
            <div className="p-8 bg-white rounded shadow-md text-center max-w-md">
                <h1 className="text-2xl font-bold mb-4">Étape 1: Connectez votre première source</h1>
                <p className="text-gray-700 mb-6">Pour commencer à détecter les menaces, connectez un service cloud.</p>
                {error && <p className="text-red-500 text-sm mb-4">{error}</p>}
                <form onSubmit={handleAddConnector} className="text-left">
                    <div className="mb-4">
                        <label className="block text-gray-700 mb-2">Type de Connecteur</label>
                        <select value={connectorType} onChange={e => setConnectorType(e.target.value)} className="w-full p-2 border rounded">
                            <option value="aws">AWS CloudTrail</option>
                            <option value="m365">Microsoft 365</option>
                        </select>
                    </div>
                    <div className="mb-4">
                        <label className="block text-gray-700 mb-2">Access Key ID</label>
                        <input type="text" value={accessKey} onChange={e => setAccessKey(e.target.value)} className="w-full p-2 border rounded" required />
                    </div>
                    <div className="mb-4">
                        <label className="block text-gray-700 mb-2">Secret Access Key</label>
                        <input type="password" value={secretKey} onChange={e => setSecretKey(e.target.value)} className="w-full p-2 border rounded" required />
                    </div>
                    <button type="submit" disabled={isAdding} className="w-full bg-indigo-500 text-white py-2 rounded hover:bg-indigo-600 disabled:bg-gray-400">
                        {isAdding ? 'Ajout en cours...' : 'Ajouter et Continuer'}
                    </button>
                </form>
            </div>
        </div>
    );
}


