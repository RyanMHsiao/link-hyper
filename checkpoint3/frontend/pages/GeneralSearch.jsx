// Implements the user-facing search function
// Search results include messages, arcs, vertexes, forum threads, and more
// The search runs a wildcard match across all attributes except timestamp
// app.py contains the details of hwo the search is implemented

import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import Navbar from './Navbar';
import Pagination from '../util/Pagination';

// An adversarial user can make the keywords more flexible, but count is enforced in the backend
function parseKeywords(input) {
    const trimmed = input.trim();
    if (!trimmed) return ['', '', '', '', ''];
    const parts = trimmed.split(/\s+/);
    if (parts.length <= 5) {
        return [
            parts[0] ?? '',
            parts[1] ?? '',
            parts[2] ?? '',
            parts[3] ?? '',
            parts[4] ?? '',
        ];
    }
    return [
        parts[0],
        parts[1],
        parts[2],
        parts[3],
        parts.slice(4).join(' '), // Max of 5 keywords, so preserve the rest
    ];
}

export default function GeneralSearch() {
    const [queryText, setQueryText] = useState('');
    const [submittedText, setSubmittedText] = useState(null); // Hide results until first search
    const [results, setResults] = useState([]);
    const [offset, setOffset] = useState(0);
    const [isLast, setIsLast] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        if (submittedText === null) return;

        const keywords = parseKeywords(submittedText);
        const params = new URLSearchParams({
            offset: String(offset),
            kw0: keywords[0],
            kw1: keywords[1],
            kw2: keywords[2],
            kw3: keywords[3],
            kw4: keywords[4],
        });

        fetch(`http://localhost:5000/searchPublicTupleData?${params.toString()}`, {
            method: 'GET',
            credentials: 'include',
        })
            .then((res) => {
                if (!res.ok) throw new Error('Search failed.');
                return res.json();
            })
            .then((data) => {
                setError('');
                setResults(data.results ?? []);
                setIsLast(Boolean(data.last));
            })
            .catch((err) => {
                setError(err.message);
            });
    }, [submittedText, offset]);

    const handleSubmit = (e) => {
        e.preventDefault();
        setOffset(0);
        setSubmittedText(queryText);
    };

    return (
        <div>
            <Navbar />
            <h1>General Search</h1>

            <form onSubmit={handleSubmit}>
                <input
                    type="text"
                    value={queryText}
                    onChange={(e) => setQueryText(e.target.value)}
                    placeholder="Enter keywords..."
                />
                <button type="submit">Search</button>
            </form>

            {error && <p role="alert">{error}</p>}

            {submittedText !== null && (
                <>
                    <table>
                        <thead>
                            <tr>
                                <th>Item</th>
                            </tr>
                        </thead>
                        <tbody>
                            {results.map((item, index) => {
                                const key = `${item.rel}-${item.id1}-${item.id2}-${index}`;
                                switch (item.rel) {
                                    case 'forumthread':
                                        return (
                                            <tr key={key}>
												<td>Forum <Link to={`/forum/${item.id1}`}>{item.id2}</Link></td>
                                            </tr>
                                        );
                                    case 'message':
                                        return (
                                            <tr key={key}>
												<td>Message by <Link to={`/user/${item.id2}`}>{item.id2}</Link> in <Link to={`/forum/${item.id1}`}>{item.id1}</Link></td>
                                            </tr>
                                        );
                                    case 'vertexcanon':
                                        return (
                                            <tr key={key}>
												<td>Vertex canon <Link to={`/vertexcanon/${item.id1}`}>{item.id2}</Link></td>
                                            </tr>
                                        );
                                    case 'vertex':
                                        return (
                                            <tr key={key}>
												<td>Vertex <Link to={`/vertex/${item.id1}`}>{item.id2}</Link></td>
                                            </tr>
                                        );
                                    case 'arccanon':
                                        return (
                                            <tr key={key}>
												<td>Arc canon <Link to={`/arccanon/${item.id1}`}>{item.id2}</Link></td>
                                            </tr>
                                        );
                                    case 'arc':
                                        return (
                                            <tr key={key}>
												<td>Arc <Link to={`/arc/${item.id1}`}>{item.id2}</Link></td>
                                            </tr>
                                        );
                                    case 'internallink':
                                        return (
                                            <tr key={key}>
												<td><Link to={`/internallink/${item.id1}`}>Internal link</Link> created by <Link to={`/user/${item.id2}`}>{item.id2}</Link></td>
                                            </tr>
                                        );
                                    default:
                                        return (
                                            <tr key={key}>
                                                <td>{`${item.rel} | ${item.id1} | ${item.id2}`}</td>
                                            </tr>
                                        );
                                }
                            })}
                        </tbody>
                    </table>

                    <Pagination
                        offset={offset}
                        isLast={isLast}
                        pageSize={10}
                        onOffsetChange={setOffset}
                    />
                </>
            )}
        </div>
    );
}
