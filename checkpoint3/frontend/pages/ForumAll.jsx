import { useNavigate } from 'react-router-dom';
import './Homepage.css';
import { useEffect, useState } from "react";
import Navbar from './Navbar';

function ForumList({ forums }) {
    return (
        <table>
            <thead>
                <tr>
                    <th>Forum Name</th>
                    <th>Users</th>
                    <th>Last Message</th>
                    <th>Date of Creation</th>
                </tr>
            </thead>
            <tbody>
                {forums.map((forum, index) => (
                    <tr key={forum.id ?? index}>
                        <td>{forum.forumName}</td>
                        <td>{forum.users}</td>
                        <td>{forum.lastMessage}</td>
                        <td>{forum.createdAt}</td>
                    </tr>
                ))}
            </tbody>
        </table>
    );
}

export default function Forum() {
    const navigate = useNavigate();
    const [forums, setForums] = useState([]);
    const [error, setError] = useState('');

    const handleHome = async () => {
        navigate('/homepage');
    };

    const handleProfile = async () => {
        navigate('/user');
    };

    useEffect(() => {
        fetch('http://localhost:5000/listForums', {
            method: 'GET',
            credentials: 'include',
        })
            .then((res) => {
                if (!res.ok) throw new Error('Could not load forums.');
                return res.json();
            })
            .then((data) => {
                setForums(data);
            })
            .catch((err) => {
                setError(err.message);
            });
    }, []);

    if (error) return <p role="alert">{error}</p>;

    return (
        <div className="instructor-dashboard">
            <Navbar />

            <div className="course-card">
                <h1 className="header">List of All Forums</h1>
                <ForumList forums={forums} />
            </div>
        </div>
    );
}
