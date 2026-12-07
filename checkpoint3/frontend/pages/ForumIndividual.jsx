import { useParams } from 'react-router-dom';
import { useEffect, useState } from 'react';

export default function ForumIndividual() {
    const { forumid } = useParams();
	// forum is JSON object with the data for the forumthread
	// and also all the included messages
    const [forum, setForum] = useState(null);

    useEffect(() => {
        fetch(`http://localhost:5000/inspectForum/${forumid}`, {
            method: 'GET',
            credentials: 'include',
        })
            .then((res) => res.json())
            .then((data) => setForum(data));
    }, [forumid]);

    return <div>Forum ID: {forumid}</div>;
}
