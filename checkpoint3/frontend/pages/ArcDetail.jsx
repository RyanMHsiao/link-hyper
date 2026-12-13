// Displays the description of an arc and the internal links that involve the arc
// Also supports the creation of internal links inolving the current arc and any two vertexes that are favorited

import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import Navbar from './Navbar';
import Pagination from '../util/Pagination';

function ArcInternalLinkList({ arcid, refreshKey }) {
    const [links, setLinks] = useState([]);
    const [offset, setOffset] = useState(0);
    const [isLast, setIsLast] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        const params = new URLSearchParams({ offset: String(offset) });
        fetch(
            `http://localhost:5000/searchArcInternalLinks/${encodeURIComponent(arcid)}?${params.toString()}`,
            {
                method: 'GET',
                credentials: 'include',
            }
        )
            .then((res) => {
                if (!res.ok) throw new Error('Could not load internal links.');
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
    }, [arcid, offset, refreshKey]);

    if (error) return <p role="alert">{error}</p>;

    return (
        <div>
            <h2>Internal Links for This Arc</h2>
            <table>
                <thead>
                    <tr>
                        <th>Link</th>
                        <th>From Vertex</th>
                        <th>To Vertex</th>
                        <th>Creator</th>
                        <th>Created At</th>
                    </tr>
                </thead>
                <tbody>
                    {links.map((link, index) => (
                        <tr key={link.internallinkid ?? index}>
                            <td>
                                <Link to={`/internallink/${link.internallinkid}`}>
                                    Link #{link.internallinkid}
                                </Link>
                            </td>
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
                            <td>{link.creator}</td>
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

function FavoriteVertexPicker({ title, buttonLabel, selectedId, onSelect }) {
    const [favs, setFavs] = useState([]);
    const [offset, setOffset] = useState(0);
    const [isLast, setIsLast] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        const params = new URLSearchParams({ offset: String(offset) });
        fetch(`http://localhost:5000/searchReadableFavorites?${params.toString()}`, {
            method: 'GET',
            credentials: 'include',
        })
            .then((res) => {
                if (!res.ok) throw new Error('Could not load favorited vertexes.');
                return res.json();
            })
            .then((data) => {
                setError('');
                setFavs(data.results ?? []);
                setIsLast(Boolean(data.last));
            })
            .catch((err) => {
                setError(err.message);
            });
    }, [offset]);

    if (error) return <p role="alert">{error}</p>;

    return (
        <div>
            <h3>{title}</h3>
            <table>
                <thead>
                    <tr>
                        <th>Vertex</th>
                        <th>Favorited At</th>
                        <th>Select</th>
                    </tr>
                </thead>
                <tbody>
                    {favs.map((fav, index) => (
                        <tr key={`${fav.vertexid}-${index}`}>
                            <td>
                                <Link to={`/vertex/${fav.vertexid}`}>{fav.vertexname}</Link>
                            </td>
                            <td>{fav.favoritetime}</td>
                            <td>
                                <button
                                    type="button"
                                    onClick={() => onSelect(fav)}
                                    disabled={String(selectedId) === String(fav.vertexid)}
                                >
                                    {buttonLabel}
                                </button>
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

export default function ArcDetail() {
    const { arcid } = useParams();
    const [arc, setArc] = useState(null);
    const [fromVertex, setFromVertex] = useState(null);
    const [toVertex, setToVertex] = useState(null);
    const [error, setError] = useState('');
    const [createError, setCreateError] = useState('');
    const [refreshKey, setRefreshKey] = useState(0);

    useEffect(() => {
        fetch(`http://localhost:5000/getArc/${encodeURIComponent(arcid)}`, {
            method: 'GET',
            credentials: 'include',
        })
            .then((res) => {
                if (!res.ok) throw new Error('Could not load arc.');
                return res.json();
            })
            .then((data) => {
                setError('');
                setArc(data);
            })
            .catch((err) => {
                setError(err.message);
            });
    }, [arcid]);

    const handleCreateLink = useCallback(async () => {
        if (!fromVertex || !toVertex) return;
        setCreateError('');

        try {
            const res = await fetch(
                `http://localhost:5000/createInternalLink/${encodeURIComponent(arcid)}/${encodeURIComponent(fromVertex.vertexid)}/${encodeURIComponent(toVertex.vertexid)}`,
                {
                    method: 'POST',
                    credentials: 'include',
                }
            );
            const data = await res.json().catch(() => ({}));
            if (!res.ok) {
                throw new Error(data.error || 'Could not create internal link.');
            }
            setRefreshKey((k) => k + 1);
        } catch (err) {
            setCreateError(err.message);
        }
    }, [arcid, fromVertex, toVertex]);

    if (error) {
        return (
            <div className="instructor-dashboard">
                <Navbar />
                <p role="alert">{error}</p>
            </div>
        );
    }

    if (!arc) {
        return (
            <div className="instructor-dashboard">
                <Navbar />
                <p>Loading...</p>
            </div>
        );
    }

    const canCreate = Boolean(fromVertex && toVertex);

    return (
        <div className="instructor-dashboard">
            <Navbar />

            <div className="course-card">
                <h1 className="header">{arc.arcname}</h1>
                <p>Description: {arc.arcdescription}</p>
                <p>Creator: <Link to={`/user/${arc.creator}`}>{arc.creator}</Link></p>
                <p>Created At: {arc.createtime}</p>

                <ArcInternalLinkList arcid={arcid} refreshKey={refreshKey} />

                <h2>Create Internal Link from Favorited Vertexes</h2>
                <p>From Vertex: {fromVertex ? fromVertex.vertexname : 'None selected'}</p>
                <p>To Vertex: {toVertex ? toVertex.vertexname : 'None selected'}</p>
                <button
                    type="button"
                    disabled={!canCreate}
                    onClick={handleCreateLink}
                >
                    Create Internal Link
                </button>
                {createError && <p role="alert">{createError}</p>}

                <FavoriteVertexPicker
                    title="Choose From Vertex (Favorites)"
                    buttonLabel="Set as From"
                    selectedId={fromVertex?.vertexid}
                    onSelect={setFromVertex}
                />

                <FavoriteVertexPicker
                    title="Choose To Vertex (Favorites)"
                    buttonLabel="Set as To"
                    selectedId={toVertex?.vertexid}
                    onSelect={setToVertex}
                />
            </div>
        </div>
    );
}
