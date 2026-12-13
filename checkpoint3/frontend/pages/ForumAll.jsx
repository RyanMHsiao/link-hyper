// Implements the list of forum threads available to the user
// Forum threads are sorted by the post time of the most recent message

import { Link } from 'react-router-dom';
import { useEffect, useState } from 'react';
import Navbar from './Navbar';
import Pagination from '../util/Pagination';

function ForumList() {
    const [forums, setForums] = useState([]);
    const [offset, setOffset] = useState(0);
    const [isLast, setIsLast] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        const params = new URLSearchParams({ offset: String(offset) });
        fetch(`http://localhost:5000/searchForumList?${params.toString()}`, {
            method: 'GET',
            credentials: 'include',
        })
            .then((res) => {
                if (!res.ok) throw new Error('Could not load forums.');
                return res.json();
            })
            .then((data) => {
                setError('');
                setForums(data.results ?? []);
                setIsLast(Boolean(data.last));
            })
            .catch((err) => {
                setError(err.message);
            });
    }, [offset]);

    if (error) return <p role="alert">{error}</p>;

    return (
        <div>
            <table>
                <thead>
                    <tr>
                        <th>Forum Name</th>
                        <th>Users</th>
                        <th>Last Message</th>
                        <th>Created At</th>
                    </tr>
                </thead>
                <tbody>
                    {forums.map((forum, index) => (
                        <tr key={forum.id ?? index}>
                            <td><Link to={`/forum/${forum.id}`}>{forum.forumName}</Link></td>
                            <td>{forum.users}</td>
                            <td>{forum.lastMessage}</td>
                            <td>{forum.createdAt}</td>
                        </tr>
                    ))}
                </tbody>
            </table>

            <Pagination
                offset={offset}
                isLast={isLast}
                pageSize={10}
                onOffsetChange={setOffset}
            />
        </div>
    );
}

export default function Forum() {
    return (
        <div className="instructor-dashboard">
            <Navbar />

            <div className="course-card">
                <h1 className="header">List of All Forums</h1>
                <ForumList />
            </div>
        </div>
    );
}
