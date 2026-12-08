import { Link } from 'react-router-dom';
import { useEffect, useState } from 'react';
import Navbar from './Navbar';
import Pagination from '../util/Pagination';

function ArcCanonList() {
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
    }, [offset]);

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
    return (
        <div className="instructor-dashboard">
            <Navbar />

            <div className="course-card">
                <h1 className="header">List of All Arc Canons</h1>
                <ArcCanonList />
            </div>
        </div>
    );
}
