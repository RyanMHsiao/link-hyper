// This file implements the page for the list of arcs in an arc canon
// The arcs are sorted by creation date
// The user may create a new arc in the arc canon by entering a name and pressing a button

import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import Navbar from './Navbar';
import Pagination from '../util/Pagination';

function ArcCanonArcList({ arccanonid, refreshKey }) {
    const [arcs, setArcs] = useState([]);
    const [offset, setOffset] = useState(0);
    const [isLast, setIsLast] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        const params = new URLSearchParams({ offset: String(offset) });
        fetch(
            `http://localhost:5000/searchArcCanonArcs/${encodeURIComponent(arccanonid)}?${params.toString()}`,
            {
                method: 'GET',
                credentials: 'include',
            }
        )
            .then((res) => {
                if (!res.ok) throw new Error('Could not load arcs.');
                return res.json();
            })
            .then((data) => {
                setError('');
                setArcs(data.results ?? []);
                setIsLast(Boolean(data.last));
            })
            .catch((err) => {
                setError(err.message);
            });
    }, [arccanonid, offset, refreshKey]);

    if (error) return <p role="alert">{error}</p>;

    return (
        <div>
            <table>
                <thead>
                    <tr>
                        <th>Arc Name</th>
                        <th>Description</th>
                        <th>Creator</th>
                        <th>Created At</th>
                    </tr>
                </thead>
                <tbody>
                    {arcs.map((arc, index) => (
                        <tr key={arc.arcid ?? index}>
                            <td>
                                <Link to={`/arc/${arc.arcid}`}>{arc.arcname}</Link>
                            </td>
                            <td>{arc.arcdescription}</td>
                            <td>{arc.creator}</td>
                            <td>{arc.createtime}</td>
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

export default function ArcCanonDetail() {
    const { arccanonid } = useParams();
    const [arcname, setArcname] = useState('');
    const [arcdescription, setArcdescription] = useState('');
    const [submitError, setSubmitError] = useState('');
    const [refreshKey, setRefreshKey] = useState(0);

    const handleCreate = useCallback(async (e) => {
        e.preventDefault();
        setSubmitError('');

        try {
            const res = await fetch(
                `http://localhost:5000/createArc/${encodeURIComponent(arccanonid)}`,
                {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    credentials: 'include',
                    body: JSON.stringify({ arcname, arcdescription }),
                }
            );
            const data = await res.json().catch(() => ({}));
            if (!res.ok) {
                throw new Error(data.error || 'Could not create arc.');
            }
            setArcname('');
            setArcdescription('');
            setRefreshKey((k) => k + 1);
        } catch (err) {
            setSubmitError(err.message);
        }
    }, [arccanonid, arcname, arcdescription]);

    return (
        <div className="instructor-dashboard">
            <Navbar />

            <div className="course-card">
                <h1 className="header">Arc Canon #{arccanonid}</h1>

                <form onSubmit={handleCreate}>
                    <input
                        type="text"
                        value={arcname}
                        onChange={(e) => setArcname(e.target.value)}
                        placeholder="New arc name..."
                        maxLength={40}
                    />
                    <input
                        type="text"
                        value={arcdescription}
                        onChange={(e) => setArcdescription(e.target.value)}
                        placeholder="Arc description..."
                        maxLength={255}
                    />
                    <button type="submit">Create Arc</button>
                </form>
                {submitError && <p role="alert">{submitError}</p>}

                <ArcCanonArcList arccanonid={arccanonid} refreshKey={refreshKey} />
            </div>
        </div>
    );
}
