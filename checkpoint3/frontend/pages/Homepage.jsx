// This is the home page that the user sees upopn logging in
// Currently the main function of it is to show recent activity from followed users

import { useNavigate } from 'react-router-dom';
import './Homepage.css'
// import CourseTable from '../components/shared/CourseTable';
import {useEffect, useState} from "react";
import Navbar from './Navbar';

async function returnArtifactsTime(time){

}

function Forum(){
    // const forums = returnForums()
    // const top10 = forums.map( (forum, index) =>
    //      <tr key={artifact.id}>
    //         <td>{index + 1}</td>
    //         <td>{forum.name}</td>
    //         <td>{forum.click}</td>
    //     </tr>
    // )
    return (
        <table> 
            <thead>
                <tr>
                    <th>Position</th>
                    <th>Forum Name</th>
                    <th>Favorites</th>
                </tr>
            
            </thead>
            <tbody>
                {/* {top10} */}
            </tbody>
        </table>

    )
}

function Leaderboard({time}){
    // const listOfArtifacts = returnArtifactsTime(time)
    // const top10 = listOfArtifacts.map( (artifact, index) =>
    //      <tr key={artifact.id}>
    //         <td>{index + 1}</td>
    //         <td>{artifact.name}</td>
    //         <td>{artifact.click}</td>
    //     </tr>
    // )
    return (
        <table> 
            <thead>
                <tr>
                    <th>Position</th>
                    <th>Artifact Name</th>
                    <th>Favorites</th>
                </tr>
            
            </thead>
            <tbody>
                {/* {top10} */}
            </tbody>
        </table>

    )
}

function LeaderboardFollowers(){
    const [message, setMessage] = useState([]);
    const [error, setError] = useState('');
    useEffect(() => {
        fetch(`http://localhost:5000/getFollowerVertex`, {
            method: 'GET',
            credentials: 'include',
        })
            .then((res) => {
                if (!res.ok) throw new Error('Could not load follower Messages');
                return res.json();
            })
            .then((data) => {
                setError('');
                setMessage(data.results ?? []);
            })
            .catch((err) => {
                setError(err.message);
            });
    }, []);
    if (error) return <p role="alert">{error}</p>;
    return (
        <table> 
            <thead>
                <tr>
                    <th>Position</th>
                    <th>Artifact Name</th>
                    <th>Favorites</th>
                </tr>
            
            </thead>
            <tbody>
                {message.slice(0,10).map((vertex, index) =>(
                    <tr key={index}>
                        <td>{index + 1}</td>
                        <td>{vertex.vertexname}</td>
                        <td>{vertex.count}</td>
                    </tr>

                ))}
            </tbody>
        </table>

    )
}

function LeaderboardFollowing(){
    const [message, setMessage] = useState([]);
    const [error, setError] = useState('');
    useEffect(() => {
        fetch(`http://localhost:5000/getFollowingVertex`, {
            method: 'GET',
            credentials: 'include',
        })
            .then((res) => {
                if (!res.ok) throw new Error('Could not load following Messages');
                return res.json();
            })
            .then((data) => {
                setError('');
                setMessage(data.results ?? []);
            })
            .catch((err) => {
                setError(err.message);
            });
    }, []);
    if (error) return <p role="alert">{error}</p>;
    return (
        <table> 
            <thead>
                <tr>
                    <th>Position</th>
                    <th>Artifact Name</th>
                    <th>Favorites</th>
                </tr>
            
            </thead>
            <tbody>
                {message.slice(0,10).map((vertex, index) =>(
                    <tr key={index}>
                        <td>{index + 1}</td>
                        <td>{vertex.vertexname}</td>
                        <td>{vertex.count}</td>
                    </tr>

                ))}
            </tbody>
        </table>

    )
}

export default function Homepage() {
    const [courses, setCourses] = useState([]);
    const [error, setError] = useState('');
    const navigate = useNavigate();

    const handleSignOut = async () => {
        try {
            // await fetch('http://localhost:5000/logOut', {
            //     method: 'POST',
            //     credentials: 'include',
            // });
        }
        catch (err) {
            console.error('Logout Request Failed: ', err);
        }
        finally {
            navigate('/');
        }
    }

    const handleForum = async() => {
        try {
            // await fetch('http://localhost:5000/logOut', {
            //     method: 'POST',
            //     credentials: 'include',
            // });
        }
        catch (err) {
            console.error('Logout Request Failed: ', err);
        }
        finally {
            navigate('/forum');
        }

    }

    const handleProfile = async() => {

        try {

        }
        catch (err) {

        } finally {
            navigate('/user');
        }
    }

    // useEffect(() => {
    //     fetch('http://localhost:5000/listClassProfessor', {
    //       method: 'GET',
    //       credentials: 'include',
    //     })
    //       .then((res) => {
    //         if (!res.ok) throw new Error('Could not load your classes.');
    //         return res.json();
    //       })
    //       .then((data) => {
    //         setCourses(data);
    //       })
    //       .catch((err) => {
    //         setError(err.message);
    //       });
    //     }, []);

    // if (error) return <p role="alert">{error}</p>;



    return (


        <div className="instructor-dashboard">
            <Navbar />

            <div className="course-card">
                <h1 className="header">Top Artifacts by your Followers</h1>
                <LeaderboardFollowers/>
            </div>
            <div className="course-card">
                <h1 className="header">Top Artifacts by People who you Follow</h1>
                <LeaderboardFollowing/>
            </div>
		</div>
		/*
            <div className="course-card">
                <h1 className="header">Top Artifacts this Week</h1>
                <Leaderboard time="week"/>
            </div>
            <div className="course-card">
                <h1 className="header">Top Artifacts this Week</h1>
                <Leaderboard time="week"/>
            </div>
            <div className="course-card">
                <h1 className="header">Top Artifacts this Month</h1>
                <Leaderboard time="month"/>
            </div>
            <div className="course-card">
                <h1 className="header">Top Artifacts this Year</h1>
                <Leaderboard time="year"/>
            </div>
            <div className="course-card">
                <h1 className="header">Top Forums</h1>
                <Forum/>
            </div>

        
        </div>
		*/
    )
}
