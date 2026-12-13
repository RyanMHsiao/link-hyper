// Shows the list of vertex canons sorted by most recent vertex creation
// The user may also create a new vertex canon from the page by providing a name

import { Link } from 'react-router-dom';
import { useCallback, useEffect, useState } from 'react';
import Navbar from './Navbar';
import Pagination from '../util/Pagination';

function VertexCanonList({ refreshKey }) {
    const [canons, setCanons] = useState([]);
    const [offset, setOffset] = useState(0);
    const [isLast, setIsLast] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        const params = new URLSearchParams({ offset: String(offset) });
        fetch(`http://localhost:5000/searchVertexCanonList?${params.toString()}`, {
            method: 'GET',
            credentials: 'include',
        })
            .then((res) => {
                if (!res.ok) throw new Error('Could not load vertex canons.');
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
                        <th>Vertex Canon Name</th>
                        <th>Vertexes</th>
                        <th>Most Recent Vertex</th>
                        <th>Created At</th>
                    </tr>
                </thead>
                <tbody>
                    {canons.map((canon, index) => (
                        <tr key={canon.id ?? index}>
							<td><Link to={`/vertexcanon/${canon.id}`}>{canon.vertexcanonname}</Link></td>
                            <td>{canon.vertexes}</td>
                            <td>{canon.lastVertex}</td>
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

export default function VertexCanonAll() {
    const [canonName, setCanonName] = useState('');
    const [submitError, setSubmitError] = useState('');
    const [refreshKey, setRefreshKey] = useState(0);

    const handleCreate = useCallback(async (e) => {
        e.preventDefault();
        setSubmitError('');

        try {
            const res = await fetch(
                `http://localhost:5000/createVertexCanon/${encodeURIComponent(canonName)}`,
                {
                    method: 'POST',
                    credentials: 'include',
                }
            );
            const data = await res.json().catch(() => ({}));
            if (!res.ok) {
                throw new Error(data.error || 'Could not create vertex canon.');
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
                <h1 className="header">Vertex Canons</h1>

                <form onSubmit={handleCreate}>
                    <input
                        type="text"
                        value={canonName}
                        onChange={(e) => setCanonName(e.target.value)}
                        placeholder="New vertex canon name..."
                        maxLength={255}
                    />
                    <button type="submit">Create Vertex Canon</button>
                </form>
                {submitError && <p role="alert">{submitError}</p>}

                <VertexCanonList refreshKey={refreshKey} />
            </div>
        </div>
    );
}
