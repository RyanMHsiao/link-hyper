// This page is currently unused and contains some outdated code

import { useNavigate } from 'react-router-dom';
import './Homepage.css'
import {useEffect, useState} from "react";

function ListOfUsers({type}){
    // const listFollowers = followers(type)
    // const followers = listFollowers.map( (follower) =>
    //      <tr key={follower.id}>
    //         <td>{follower.user}</td>
    //         <td>{follower.time}</td>
    //     </tr>
    // )
    return (
        <table> 
            <thead>
                <tr>
                    <th>User</th>
                    <th>Time you blocked them</th>
                    
                </tr>
            
            </thead>
            <tbody>
                {/* {followers} */}
            </tbody>
        </table>

    )
}

export default function Blocklist(){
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
    const handleHome = async() => {

        try {

        }
        catch (err){

        }
        finally {
            navigate('/homepage');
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

        }
        finally {
            navigate('/user')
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

    if (error) return <p role="alert">{error}</p>;



    return (
        <div className="instructor-dashboard">
            <div className="Navbar">

                <ul>
                    <li onClick={handleHome}>Home</li>
                    <li onClick={handleForum}>Forums</li>
                    <li onClick={handleProfile}>Profile</li>
                    <li onClick={handleSignOut}>Sign out</li>
                </ul>
            </div>
            <div className="course-card">
                <h1 className="header">List of People who you blocked</h1>
                <ListOfUsers type="block"/>
            </div>
        </div>
    )
}
