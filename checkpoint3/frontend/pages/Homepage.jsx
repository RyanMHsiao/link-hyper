import { useNavigate } from 'react-router-dom';
import './Homepage.css'
// import CourseTable from '../components/shared/CourseTable';
import {useEffect, useState} from "react";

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
                    <th>Clicks</th>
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
                    <th>Clicks</th>
                </tr>
            
            </thead>
            <tbody>
                {/* {top10} */}
            </tbody>
        </table>

    )
}

function LeaderboardFollow({time, type}){
    // const listOfArtifacts = returnArtifactsFollow(time, type)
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
                    <th>Clicks</th>
                </tr>
            
            </thead>
            <tbody>
                {/* {top10} */}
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
            <div className="Navbar">
                <ul>
                    <li>Home</li>
                    <li onClick={handleForum}>Forums</li>
                    <li onClick={handleProfile}>Profile</li>
                    <li onClick={handleSignOut}>Sign out</li>
                </ul>
            </div>

            <div className="course-card">
                <h1 className="header">Top Artifacts by your Followers This Week</h1>
                <LeaderboardFollow time="week" type="follower"/>
            </div>
            <div className="course-card">
                <h1 className="header">Top Artifacts by People who you Follow This Week</h1>
                <LeaderboardFollow time="week" type="following"/>
            </div>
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
    )
}