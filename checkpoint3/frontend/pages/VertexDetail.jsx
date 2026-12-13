// Provides the detailed, human readable information for a particular vertex
// This means a list of internallinks which the vertex leads to, and another list where the vertex comes from
// This page also supports adding the vertex as a favorite, which in this iteration of the project is significant
// because it enables the creation of an internallink involving this vertex

import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import Navbar from './Navbar';
import Pagination from '../util/Pagination';

function ReadableLinkList({ title, filterKey, vertexid }) {
    const [links, setLinks] = useState([]);
    const [offset, setOffset] = useState(0);
    const [isLast, setIsLast] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        setOffset(0);
    }, [vertexid, filterKey]);

    useEffect(() => {
        const params = new URLSearchParams({
            offset: String(offset),
            [filterKey]: String(vertexid),
            [`strict${filterKey}`]: 'true',
        });

        fetch(`http://localhost:5000/searchReadableInternalLink?${params.toString()}`, {
            method: 'GET',
            credentials: 'include',
        })
            .then((res) => {
                if (!res.ok) throw new Error(`Could not load ${title.toLowerCase()}.`);
                return res.json();
            })
            .then((data) => {
                setError('');
                setLinks(data.results ?? []);
                setIsLast(Boolean(data.last));
            })
            .catch((err) => {
                setError(err.message);
            });
    }, [vertexid, filterKey, offset, title]);

    if (error) return <p role="alert">{error}</p>;

    return (
        <div>
            <h2>{title}</h2>
            <table>
                <thead>
                    <tr>
                        <th>Link ID</th>
                        <th>Arc</th>
                        <th>From Vertex</th>
                        <th>To Vertex</th>
                        <th>Creator</th>
                        <th>Created At</th>
                    </tr>
                </thead>
                <tbody>
                    {links.map((link, index) => (
                        <tr key={link.internallinkid ?? index}>
                            <td>{link.internallinkid}</td>
                            <td>{link.arcname}</td>
                            <td>
                                <Link to={`/vertex/${link.fromvertexid}`}>
                                    {link.fromvertexname}
                                </Link>
                            </td>
                            <td>
                                <Link to={`/vertex/${link.tovertexid}`}>
                                    {link.tovertexname}
                                </Link>
                            </td>
                            <td>
                                <Link to={`/user/${link.creator}`}>{link.creator}</Link>
                            </td>
                            <td>{link.createtime}</td>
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

export default function VertexDetail() {
    const { vertexid } = useParams();
    const [vertex, setVertex] = useState(null);
    const [error, setError] = useState('');
    const [favError, setFavError] = useState('');

    useEffect(() => {
        fetch(`http://localhost:5000/getVertex/${encodeURIComponent(vertexid)}`, {
            method: 'GET',
            credentials: 'include',
        })
            .then((res) => {
                if (!res.ok) throw new Error('Could not load vertex.');
                return res.json();
            })
            .then((data) => {
                setError('');
                setVertex(data);
            })
            .catch((err) => {
                setError(err.message);
            });
    }, [vertexid]);

    const handleToggleFavorite = useCallback(async () => {
        if (!vertex) return;
        setFavError('');

        const endpoint = vertex.isFavorited
            ? `/unfavoriteVertex/${encodeURIComponent(vertexid)}`
            : `/favoriteVertex/${encodeURIComponent(vertexid)}`;

        try {
            const res = await fetch(`http://localhost:5000${endpoint}`, {
                method: 'POST',
                credentials: 'include',
            });
            const data = await res.json().catch(() => ({}));
            if (!res.ok) {
                throw new Error(data.error || 'Could not update favorite status.');
            }
            setVertex((prev) => (prev ? { ...prev, isFavorited: !prev.isFavorited } : prev));
        } catch (err) {
            setFavError(err.message);
        }
    }, [vertex, vertexid]);

    if (error) {
        return (
            <div className="instructor-dashboard">
                <Navbar />
                <p role="alert">{error}</p>
            </div>
        );
    }

    if (!vertex) {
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
                <h1 className="header">{vertex.vertexname}</h1>
                <p>Content: {vertex.content}</p>
                <p>Cataloguer: <Link to={`/user/${vertex.cataloguer}`}>{vertex.cataloguer}</Link></p>
                <p>Catalogued At: {vertex.cataloguetime}</p>

                <button type="button" onClick={handleToggleFavorite}>
                    {vertex.isFavorited ? 'Unfavorite' : 'Favorite'}
                </button>
                {favError && <p role="alert">{favError}</p>}

                <ReadableLinkList
                    title="Outgoing Links (From Vertex)"
                    filterKey="fromvertexid"
                    vertexid={vertexid}
                />

                <ReadableLinkList
                    title="Incoming Links (To Vertex)"
                    filterKey="tovertexid"
                    vertexid={vertexid}
                />
            </div>
        </div>
    );
}
