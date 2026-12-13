// Shows the human-readable data of an internal link
// This is one of few pages in this app that does not have paginated search results or an option to create
// The main purpose of this page is to give the usually unnecessary details of an internal link

import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import Navbar from './Navbar';

export default function InternalLinkDetail() {
    const { internallinkid } = useParams();
    const [linkInfo, setLinkInfo] = useState(null);
    const [error, setError] = useState('');

    useEffect(() => {
        fetch(
            `http://localhost:5000/getReadableInternalLink/${encodeURIComponent(internallinkid)}`,
            {
                method: 'GET',
                credentials: 'include',
            }
        )
            .then((res) => {
                if (!res.ok) throw new Error('Could not load internal link.');
                return res.json();
            })
            .then((data) => {
                setError('');
                setLinkInfo(data);
            })
            .catch((err) => {
                setError(err.message);
            });
    }, [internallinkid]);

    if (error) {
        return (
            <div className="instructor-dashboard">
                <Navbar />
                <p role="alert">{error}</p>
            </div>
        );
    }

    if (!linkInfo) {
        return (
            <div className="instructor-dashboard">
                <Navbar />
                <p>Loading...</p>
            </div>
        );
    }

    return (
        <div className="instructor-dashboard">
            <Navbar />

            <div className="course-card">
                <p>Arc: {linkInfo.arcname}</p>
                <p>From: <Link to={`/vertex/${linkInfo.fromvertexid}`}>{linkInfo.fromvertexname}</Link></p>
                <p>To: <Link to={`/vertex/${linkInfo.tovertexid}`}>{linkInfo.tovertexname}</Link></p>
            </div>
        </div>
    );
}
