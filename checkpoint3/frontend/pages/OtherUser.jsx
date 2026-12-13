// This is the page for any user other than the currently logged in user
// If the logged in user clicks on this page for themself, they are redirected to the specialized self user page
// On this page the user may be followed, blocked, unfollowed, or unblocked

import { useParams, useNavigate } from 'react-router-dom';
import { useEffect, useState } from 'react';
import Navbar from './Navbar';

export default function OtherUser() {
    const { userid } = useParams();
	const navigate = useNavigate();
    const [profile, setProfile] = useState(null);
    const [error, setError] = useState('');

    const fetchUser = () => {
        fetch(`http://localhost:5000/getUser/${userid}`, {
            method: 'GET',
            credentials: 'include',
        })
            .then((res) => {
                if (!res.ok) throw new Error('Could not load user.');
                return res.json();
            })
			.then((data) => {
                if (data.isSelf) {
                    navigate('/user', { replace: true });
                    return;
                }
                setProfile(data);
            })
            .catch((err) => {
                setError(err.message);
            });
    };

    useEffect(() => {
        fetchUser();
    }, [userid]);

    const runAction = async (endpoint) => {
        const res = await fetch(`http://localhost:5000/${endpoint}/${userid}`, {
            method: 'POST',
            credentials: 'include',
        });
        const data = await res.json();
        if (!res.ok) {
            alert(data.error || 'Action failed');
            return;
        }
        fetchUser();
    };

    const handleFollow = () => runAction('follow');
    const handleUnfollow = () => runAction('unfollow');
    const handleBlock = () => runAction('block');
    const handleUnblock = () => runAction('unblock');

    if (error) return <p role="alert">{error}</p>;
    if (!profile) return <p>Loading...</p>;

    return (
        <div>
            <Navbar />
            <h1>{profile.username}</h1>
            <p>Joined: {profile.jointime}</p>
            <p>Status: {profile.isFollowing ? 'Following' : 'Not following'}</p>
            <p>Blocked: {profile.isBlocked ? 'Blocked' : 'Not blocked'}</p>

            <div>
                {profile.isFollowing && (
                    <button type="button" onClick={handleUnfollow}>Unfollow</button>
                )}
                {profile.isBlocked && (
                    <button type="button" onClick={handleUnblock}>Unblock</button>
                )}
                {!profile.isFollowing && !profile.isBlocked && (
                    <>
                        <button type="button" onClick={handleFollow}>Follow</button>
                        <button type="button" onClick={handleBlock}>Block</button>
                    </>
                )}
            </div>
        </div>
    );
}
