// Implements the display of individual forums, most importantly the messages
// Users can like messages and send their own message

import { Link } from 'react-router-dom';
import { useParams } from 'react-router-dom';
import { useEffect, useState } from 'react';
import Navbar from './Navbar';
import Pagination from '../util/Pagination';

// Has two refreshes to avoid messing with existing code
// Not important for functionality
function MessageList({id, externalRefresh = 0}) {
    const [message, setMessage] = useState([]);
    const [offset, setOffset] = useState(0);
    const [isLast, setIsLast] = useState(true);
    const [error, setError] = useState('');
    const [refresh, triggerRefresh] = useState(0);

    useEffect(() => {
        const params = new URLSearchParams({ offset: String(offset) });
        fetch(`http://localhost:5000/getMessage/${id}?${params}`, {
            method: 'GET',
            credentials: 'include',
        })
            .then((res) => {
                if (!res.ok) throw new Error('Could not load messages.');
                return res.json();
            })
            .then((data) => {
                setError('');
                setMessage(data.results ?? []);
                setIsLast(Boolean(data.last));
            })
            .catch((err) => {
                setError(err.message);
            });
    }, [id, offset, refresh, externalRefresh]);


    const runAction = async (endpoint, messageId) => {
        const res = await fetch(`http://localhost:5000/${endpoint}/${messageId}`, {
            method: 'POST',
            credentials: 'include',
        });
        if (!res.ok) {
            const data = await res.json().catch(() => ({}));
            alert(data.error || 'Action failed');
            return;
        }
        triggerRefresh((c) => c + 1)
    };

    const handleLike = (messageId) => runAction('like', messageId);
    const handleUnLike = (messageId) => runAction('unlike', messageId);

    if (error) return <p role="alert">{error}</p>;

    return (
        <div>
            <table>
                <thead>
                    <tr>
                        <th>Poster</th>
                        <th>Message</th>
                        <th>Post Time</th>
                        <th>Like Count</th>
                        <th>Interact</th>
                    </tr>
                </thead>
                <tbody>
                    {message.map((message, index) => (
                        <tr key={message.id ?? index}>
                            <td><Link to={`/user/${message.poster}`}>{message.poster}</Link></td>
                            <td>{message.content}</td>
                            <td>{message.posttime}</td>
                            <td>{message.likeCount}</td>
                            <td>
                                {message.viewerLiked ? (<button onClick={() => handleUnLike(message.id)}>Unlike</button>) : (<button onClick={() => handleLike(message.id)}>Like</button>)}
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

export default function ForumIndividual() {
    const { forumid } = useParams();
        // forum is JSON object with the data for the forumthread
        // and also all the included messages
    const [forum, setForum] = useState(null);
    const [newMessage, setNewMessage] = useState('');
    const [sendError, setSendError] = useState('');
    const [messageRefresh, setMessageRefresh] = useState(0);

    useEffect(() => {
        fetch(`http://localhost:5000/inspectForum/${forumid}`, {
            method: 'GET',
            credentials: 'include',
        })
            .then((res) => res.json())
            .then((data) => setForum(data));
    }, [forumid]);

    const handleSendMessage = async (e) => {
        e.preventDefault();
        setSendError('');
        try {
            const res = await fetch(`http://localhost:5000/sendMessage/${forumid}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                credentials: 'include',
                body: JSON.stringify({ content: newMessage }),
            });
            const data = await res.json().catch(() => ({}));
            if (!res.ok) {
                setSendError(data.error || 'Could not send message.');
                return;
            }
            setNewMessage('');
            setMessageRefresh((c) => c + 1);
        } catch (err) {
            setSendError(err.message);
        }
    };


    return (
        <div className="instructor-dashboard">
            <Navbar />
            <div><h2>Welcome to Forum: {forumid}</h2></div>
            <div className="course-card">
                <form onSubmit={handleSendMessage}>
                    <input
                        type="text"
                        value={newMessage}
                        onChange={(e) => setNewMessage(e.target.value)}
                        placeholder="Write a message..."
                    />
                    <button type="submit">Send Message</button>
                </form>
                {sendError && <p role="alert">{sendError}</p>}
                <MessageList id={forumid} externalRefresh={messageRefresh}/>
            </div>
        </div>

    );
}
