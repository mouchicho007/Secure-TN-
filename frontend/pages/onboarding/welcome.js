import { useRouter } from 'next/router';
import { useEffect, useState } from 'react';

export default function WelcomeOnboarding() {
    const router = useRouter();
    const [userName, setUserName] = useState('Utilisateur');

    useEffect(() => {
        const fetchUser = async () => {
            const token = localStorage.getItem('accessToken');
            if (token) {
                const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/users/me`, {
                    headers: { 'Authorization': `Bearer ${token}` }
                });
                if (response.ok) {
                    const userData = await response.json();
                    setUserName(userData.email.split('@')[0]); // Juste le début de l'email
                }
            }
        };
        fetchUser();
    }, []);

    return (
        <div className="flex items-center justify-center min-h-screen bg-gray-100">
            <div className="p-8 bg-white rounded shadow-md text-center max-w-md">
                <h1 className="text-3xl font-bold mb-4">Bienvenue chez SECURE-TN, {userName}!</h1>
                <p className="text-gray-700 mb-6">Configurons votre compte pour commencer à protéger votre infrastructure.</p>
                <button 
                    onClick={() => router.push('/onboarding/step1-connector')}
                    className="bg-indigo-500 text-white py-2 px-4 rounded hover:bg-indigo-600"
                >
                    Commencer la configuration (1 min)
                </button>
            </div>
        </div>
    );
}


