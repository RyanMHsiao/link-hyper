// Implements the list of users who follow the logged-in user
// Those users can be followed back from this list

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
    const [refresh, triggerRefresh] = useState(0);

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
                if (!res.ok) throw new Error('Could not load following users.');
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
    }, [currentUser, offset, refresh]);

    const runAction = async ( type, username) => {
        const res = await fetch(`http://localhost:5000/${type}/${username}`, {
            method: 'POST',
            credentials: 'include',
        });
        if (!res.ok) {
            const data = await res.json.catch(() => ({}))
            alert(data.error || 'Action failed');
            return;
        }
        triggerRefresh((c) => c + 1)
    };

    if (error) return <p role="alert">{error}</p>;

    const handleFollow = (messageId) => runAction('follow', messageId);
    const handleUnfollow = (messageId) => runAction('unfollow', messageId);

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
                            <td>
                                {item.followback ? (<button onClick={() => handleUnfollow(item.follower)}>Unfollow</button>) : (<button onClick={() => handleFollow(item.follower)}>Follow</button>)}
                            </td>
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
