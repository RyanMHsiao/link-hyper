// Shows the list of vertexes within a vertex canon ordered by catalogue time
// THe User may also create a new vertex from this page by providing a name

import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import Navbar from './Navbar';
import Pagination from '../util/Pagination';

function VertexCanonVertexList({ vertexcanonid, refreshKey }) {
    const [vertexes, setVertexes] = useState([]);
    const [offset, setOffset] = useState(0);
    const [isLast, setIsLast] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        const params = new URLSearchParams({ offset: String(offset) });
        fetch(
            `http://localhost:5000/searchVertexCanonVertexes/${encodeURIComponent(vertexcanonid)}?${params.toString()}`,
            {
                method: 'GET',
                credentials: 'include',
            }
        )
            .then((res) => {
                if (!res.ok) throw new Error('Could not load vertexes.');
                return res.json();
            })
            .then((data) => {
                setError('');
                setVertexes(data.results ?? []);
                setIsLast(Boolean(data.last));
            })
            .catch((err) => {
                setError(err.message);
            });
    }, [vertexcanonid, offset, refreshKey]);

    if (error) return <p role="alert">{error}</p>;

    return (
        <div>
            <table>
                <thead>
                    <tr>
                        <th>Vertex Name</th>
                        <th>Content</th>
                        <th>Cataloguer</th>
                        <th>Catalogued At</th>
                    </tr>
                </thead>
                <tbody>
                    {vertexes.map((vertex, index) => (
                        <tr key={vertex.vertexid ?? index}>
                            <td>
                                <Link to={`/vertex/${vertex.vertexid}`}>
                                    {vertex.vertexname}
                                </Link>
                            </td>
                            <td>{vertex.content}</td>
                            <td>{vertex.cataloguer}</td>
                            <td>{vertex.cataloguetime}</td>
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

export default function VertexCanonDetail() {
    const { vertexcanonid } = useParams();
    const [vertexname, setVertexname] = useState('');
    const [content, setContent] = useState('');
    const [submitError, setSubmitError] = useState('');
    const [refreshKey, setRefreshKey] = useState(0);

    const handleCreate = useCallback(async (e) => {
        e.preventDefault();
        setSubmitError('');

        try {
            const res = await fetch(
                `http://localhost:5000/createVertex/${encodeURIComponent(vertexcanonid)}`,
                {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    credentials: 'include',
                    body: JSON.stringify({ vertexname, content }),
                }
            );
            const data = await res.json().catch(() => ({}));
            if (!res.ok) {
                throw new Error(data.error || 'Could not create vertex.');
            }
            setVertexname('');
            setContent('');
            setRefreshKey((k) => k + 1);
        } catch (err) {
            setSubmitError(err.message);
        }
    }, [vertexcanonid, vertexname, content]);

    return (
        <div className="instructor-dashboard">
            <Navbar />

            <div className="course-card">
                <h1 className="header">Vertex Canon #{vertexcanonid}</h1>

                <form onSubmit={handleCreate}>
                    <input
                        type="text"
                        value={vertexname}
                        onChange={(e) => setVertexname(e.target.value)}
                        placeholder="New vertex name..."
                        maxLength={40}
                    />
                    <input
                        type="text"
                        value={content}
                        onChange={(e) => setContent(e.target.value)}
                        placeholder="Content..."
                        maxLength={255}
                    />
                    <button type="submit">Create Vertex</button>
                </form>
                {submitError && <p role="alert">{submitError}</p>}

                <VertexCanonVertexList
                    vertexcanonid={vertexcanonid}
                    refreshKey={refreshKey}
                />
            </div>
        </div>
    );
}
