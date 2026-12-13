// This implements the page for the list of arc canons available from the navbar
// The arc canons are displayed in order of most recent arc contained
// The user may also create arc canons by providing a name and pressing a button

import { Link } from 'react-router-dom';
import { useCallback, useEffect, useState } from 'react';
import Navbar from './Navbar';
import Pagination from '../util/Pagination';

function ArcCanonList({ refreshKey }) {
    const [canons, setCanons] = useState([]);
    const [offset, setOffset] = useState(0);
    const [isLast, setIsLast] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        const params = new URLSearchParams({ offset: String(offset) });
        fetch(`http://localhost:5000/searchArcCanonList?${params.toString()}`, {
            method: 'GET',
            credentials: 'include',
        })
            .then((res) => {
                if (!res.ok) throw new Error('Could not load arc canons.');
                return res.json();
            })
            .then((data) => {
                setError('');
                setCanons(data.results ?? []);
                setIsLast(Boolean(data.last));
            })
            .catch((err) => {
                setError(err.message);
            });
    }, [offset, refreshKey]);

    if (error) return <p role="alert">{error}</p>;

    return (
        <div>
            <table>
                <thead>
                    <tr>
                        <th>Arc Canon Name</th>
                        <th>Arcs</th>
                        <th>Most Recent Arc</th>
                        <th>Created At</th>
                    </tr>
                </thead>
                <tbody>
                    {canons.map((canon, index) => (
                        <tr key={canon.id ?? index}>
							<td><Link to={`/arccanon/${canon.id}`}>{canon.arccanonname}</Link></td>
                            <td>{canon.arcs}</td>
                            <td>{canon.lastArc}</td>
                            <td>{canon.createdAt}</td>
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

export default function ArcCanonAll() {
    const [canonName, setCanonName] = useState('');
    const [submitError, setSubmitError] = useState('');
    const [refreshKey, setRefreshKey] = useState(0);

    const handleCreate = useCallback(async (e) => {
        e.preventDefault();
        setSubmitError('');

        try {
            const res = await fetch(
                `http://localhost:5000/createArcCanon/${encodeURIComponent(canonName)}`,
                {
                    method: 'POST',
                    credentials: 'include',
                }
            );
            const data = await res.json().catch(() => ({}));
            if (!res.ok) {
                throw new Error(data.error || 'Could not create arc canon.');
            }
            setCanonName('');
            setRefreshKey((k) => k + 1);
        } catch (err) {
            setSubmitError(err.message);
        }
    }, [canonName]);

    return (
        <div className="instructor-dashboard">
            <Navbar />

            <div className="course-card">
                <h1 className="header">Arc Canons</h1>

                <form onSubmit={handleCreate}>
                    <input
                        type="text"
                        value={canonName}
                        onChange={(e) => setCanonName(e.target.value)}
                        placeholder="New arc canon name..."
                        maxLength={255}
                    />
                    <button type="submit">Create Arc Canon</button>
                </form>
                {submitError && <p role="alert">{submitError}</p>}

                <ArcCanonList refreshKey={refreshKey}/>
            </div>
        </div>
    );
}
