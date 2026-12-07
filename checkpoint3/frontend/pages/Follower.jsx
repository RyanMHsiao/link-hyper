import { Link } from 'react-router-dom';
import { useEffect, useState } from 'react';
import Navbar from './Navbar';
import Pagination from '../util/Pagination';

export default function Followers() {
    const [currentUser, setCurrentUser] = useState('');
    const [followers, setFollowers] = useState([]);
    const [offset, setOffset] = useState(0);
    const [isLast, setIsLast] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        fetch('http://localhost:5000/currentUser', {
            method: 'GET',
            credentials: 'include',
        })
            .then((res) => {
                if (!res.ok) throw new Error('Could not load current user.');
                return res.json();
            })
            .then((data) => {
                setCurrentUser(data.username);
            })
            .catch((err) => {
                setError(err.message);
            });
    }, []);

    useEffect(() => {
        if (!currentUser) return;

        const params = new URLSearchParams({
            offset: String(offset),
            followinguser: currentUser,
            strictfollowinguser: 'true',
        });

        fetch(`http://localhost:5000/searchFollows?${params.toString()}`, {
            method: 'GET',
            credentials: 'include',
        })
            .then((res) => {
                if (!res.ok) throw new Error('Could not load followers.');
                return res.json();
            })
            .then((data) => {
                setError('');
                setFollowers(data.results ?? []);
                setIsLast(Boolean(data.last));
            })
            .catch((err) => {
                setError(err.message);
            });
    }, [currentUser, offset]);

    if (error) return <p role="alert">{error}</p>;

    return (
        <div>
            <Navbar />
            <h1>Followers</h1>

            <table>
                <thead>
                    <tr>
                        <th>Follower</th>
                        <th>Followed At</th>
                    </tr>
                </thead>
                <tbody>
                    {followers.map((item, index) => (
                        <tr key={`${item.follower}-${item.followinguser}-${index}`}>
                            <td>
                                <Link to={`/user/${item.follower}`}>{item.follower}</Link>
                            </td>
                            <td>{item.followtime}</td>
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
