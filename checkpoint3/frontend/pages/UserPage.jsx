// This is the page for the logged in user to look at their own data
// Most notably this page has a list of users followed and following the logged in user

import { useNavigate } from 'react-router-dom';
import './Homepage.css'
import {useEffect, useState} from "react";
import Navbar from './Navbar.jsx';
import { Link } from 'react-router-dom';


function Followers({expandList, refresh, onChange}){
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
    }, [currentUser, offset, refresh]);

    const runAction = async (endpoint, messageId) => {
        const res = await fetch(`http://localhost:5000/${endpoint}/${messageId}`, {
            method: 'POST',
            credentials: 'include',
        });
        if (!res.ok) {
            const data = await res.json().catch(() => ({}))
            alert(data.error || 'Action failed');
            return;
        }
        onChange();
    };

    if (error) return <p role="alert">{error}</p>;

    const handleFollow = (messageId) => runAction('follow', messageId);
    const handleUnfollow = (messageId) => runAction('unfollow', messageId);

    return (
        <div>

            <table>
                <thead>
                    <tr>
                        <th>Follower</th>
                        <th>Followed At</th>
                    </tr>
                </thead>
                <tbody>
                    {followers.slice(0,5).map((item, index) => (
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
            {followers.length > 5 && (
                <button onClick={expandList}>Expand List of Followers</button>
            )}
        </div>
    )
}

function Following({expandList, refresh, onChange}) {
    const [currentUser, setCurrentUser] = useState('');
    const [following, setFollowing] = useState([]);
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
            follower: currentUser,
            strictfollower: 'true',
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
                setFollowing(data.results ?? []);
                setIsLast(Boolean(data.last));
            })
            .catch((err) => {
                setError(err.message);
            });
    }, [currentUser, offset, refresh]);

    const runAction = async ( messageId) => {
        const res = await fetch(`http://localhost:5000/unfollow/${messageId}`, {
            method: 'POST',
            credentials: 'include',
        });
        if (!res.ok) {
            const data = await res.json().catch(() => ({}))
            alert(data.error || 'Action failed');
            return;
        }
        onChange();
    };

    if (error) return <p role="alert">{error}</p>;

    return (
        <div>

            <table>
                <thead>
                    <tr>
                        <th>Following User</th>
                        <th>Followed At</th>
                    </tr>
                </thead>
                <tbody>
                    {following.slice(0,5).map((item, index) => (
                        <tr key={`${item.follower}-${item.followinguser}-${index}`}>
                            <td>
                                <Link to={`/user/${item.followinguser}`}>{item.followinguser}</Link>
                            </td>
                            <td>{item.followtime}</td>
                            <td><button onClick={() => runAction(item.followinguser)}>Unfollow</button></td>
                        </tr>
                    ))}
                </tbody>
            </table>
            {following.length > 5 && (
                <button onClick={expandList}>Expand List of Users Following</button>
            )}
        </div>
    )
}

function Blocked(){
    // const listBlock = block()
    // const blocked = listBlock.map( (block) =>
    //      <tr key={block.id}>
    //         <td>{block.user}</td>
    //         <td>{block.time}</td>
    //     </tr>
    // )
    return (
        <table> 
            <thead>
                <tr>
                    <th>User</th>
                    <th>Timestamp of when you blocked them</th>
                </tr>
            
            </thead>
            <tbody>
                {/* {followers} */}
            </tbody>
        </table>

    )
}

function Favorited(){
    // const listBlock = block()
    // const blocked = listBlock.map( (block) =>
    //      <tr key={block.id}>
    //         <td>{block.user}</td>
    //         <td>{block.time}</td>
    //     </tr>
    // )
    return (
        <table> 
            <thead>
                <tr>
                    <th>Vertex</th>
                </tr>
            
            </thead>
            <tbody>
                {/* {followers} */}
            </tbody>
        </table>

    )
}

function Forum(){
    //Look at messages to get the forums which a user has joined
    return (
        <table> 
            <thead>
                <tr>
                    <th>Forum</th>
                    <th>Messages You Sent</th>
                    <th>Messages Total</th>
                    <th>Forum Creation Date</th>
                </tr>
            
            </thead>
            <tbody>
                {/* {followers} */}
            </tbody>
        </table>

    )
}
export default function UserPage() {

	const navigate = useNavigate();
    const [refresh, setRefresh] = useState(0);
    const refreshList = () => setRefresh((c) => c + 1);

    const handleFollower = async() => {
        try {
            // await fetch('http://localhost:5000/logOut', {
            //     method: 'POST',
            //     credentials: 'include',
            // });
        }
        catch (err) {
            console.error('Logout Request Failed: ', err);
        }
        finally {
            navigate('/follower');
        }

    }

    const handleFollowing = async() => {
        try {
            // await fetch('http://localhost:5000/logOut', {
            //     method: 'POST',
            //     credentials: 'include',
            // });
        }
        catch (err) {
            console.error('Logout Request Failed: ', err);
        }
        finally {
            navigate('/following');
        }

    }

    const handleBlocked = async() => {
        try {
            // await fetch('http://localhost:5000/logOut', {
            //     method: 'POST',
            //     credentials: 'include',
            // });
        }
        catch (err) {
            console.error('Logout Request Failed: ', err);
        }
        finally {
            navigate('/blocked');
        }

    }


    return (


        <div className="instructor-dashboard">
            <Navbar />
            {/* Need to get profile code for this in a bit */}
            <h1>Profile of User</h1>

            <div className="course-card">
                <h1 className="header">List of Followers</h1>
                <Followers expandList={handleFollower} refresh={refresh} onChange={refreshList}/>
            </div>

            <div className="course-card">
                <h1 className="header">Following Users</h1>
                <Following expandList={handleFollowing} refresh={refresh} onChange={refreshList}/>
            </div>
		</div>
		/*
            <div className="course-card">
                <h1 className="header">Blocked</h1>
                <Blocked />
            </div>
            <button onClick={handleBlocked}>Expand List of Blocked Users</button>
            <div className="course-card">
                <h1 className="header">Favorited Vertex</h1>
                <Favorited />
            </div>
            <div className="course-card">
                <h1 className="header">Joined Forums</h1>
                <Forum />
            </div>


        
        </div>
		*/
    )
}
