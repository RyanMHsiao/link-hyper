// This component is the Navbar that will be used in other pages
// In addition to the listed items, a sign out option is included

import { useNavigate } from 'react-router-dom';

const NAV_ITEMS = [
    { label: 'Home', path: '/homepage' },
    { label: 'Forums', path: '/forum' },
    { label: 'Profile', path: '/user' },
    { label: 'Search', path: '/search' },
	{ label: 'Vertex', path: '/vertexcanon' },
	{ label: 'Arc', path: '/arccanon' }
];

export default function Navbar() {
    const navigate = useNavigate();

    const handleLogout = async () => {
        try {
            await fetch('http://localhost:5000/logOut', {
                method: 'POST',
                credentials: 'include',
            });
        } catch (err) {
            console.error('Logout Request Failed: ', err);
        } finally {
            navigate('/');
        }
    };

    return (
        <nav className="Navbar">
            <ul>
                {NAV_ITEMS.map((item) => (
                    <li key={item.path} onClick={() => navigate(item.path)}>
                        {item.label}
                    </li>
                ))}
                <li onClick={handleLogout}>Sign out</li>
            </ul>
        </nav>
    );
}
