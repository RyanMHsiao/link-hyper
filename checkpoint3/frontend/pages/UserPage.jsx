import { useNavigate } from 'react-router-dom';
import './Homepage.css'
// import CourseTable from '../components/shared/CourseTable';
import {useEffect, useState} from "react";


function Followers(){
    // const listFollowers = followers()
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
                    <th>Timestamp of following</th>
                </tr>
            
            </thead>
            <tbody>
                {/* {followers} */}
            </tbody>
        </table>

    )
}

function Following(){
    // const listFollowers = following()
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
                    <th>Timestamp of when they followed you</th>
                </tr>
            
            </thead>
            <tbody>
                {/* {followers} */}
            </tbody>
        </table>

    )
}

function Blocked(){
    // const listBlock = block()
    // const blocked = listBlock.map( (block) =>
    //      <tr key={block.id}>
    //         <td>{block.user}</td>
    //         <td>{block.time}</td>
    //     </tr>
    // )
    return (
        <table> 
            <thead>
                <tr>
                    <th>User</th>
                    <th>Timestamp of when you blocked them</th>
                </tr>
            
            </thead>
            <tbody>
                {/* {followers} */}
            </tbody>
        </table>

    )
}

function Favorited(){
    // const listBlock = block()
    // const blocked = listBlock.map( (block) =>
    //      <tr key={block.id}>
    //         <td>{block.user}</td>
    //         <td>{block.time}</td>
    //     </tr>
    // )
    return (
        <table> 
            <thead>
                <tr>
                    <th>Vertex</th>
                </tr>
            
            </thead>
            <tbody>
                {/* {followers} */}
            </tbody>
        </table>

    )
}

function Forum(){
    //Look at messages to get the forums which a user has joined
    return (
        <table> 
            <thead>
                <tr>
                    <th>Forum</th>
                    <th>Messages You Sent</th>
                    <th>Messages Total</th>
                    <th>Forum Creation Date</th>
                </tr>
            
            </thead>
            <tbody>
                {/* {followers} */}
            </tbody>
        </table>

    )
}
export default function UserPage() {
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

    const handleFollower = async() => {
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
            navigate('/follower');
        }

    }

    const handleFollowing = async() => {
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
            navigate('/following');
        }

    }

    const handleBlocked = async() => {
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
            navigate('/blocked');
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
                    <li onClick={handleHome}>Home</li>
                    <li onClick={handleForum}>Forums</li>
                    <li>Profile</li>
                    <li onClick={handleSignOut}>Sign out</li>
                </ul>
            </div>
            {/* Need to get profile code for this in a bit */}
            <h1>Profile of User</h1>

            <div className="course-card">
                <h1 className="header">List of Followers</h1>
                <Followers type="follow"/>
            </div>
            <button onClick={handleFollower}>Expand List of Followers</button>
            <div className="course-card">
                <h1 className="header">Following Users</h1>
                <Following type="following"/>
            </div>
            <button onClick={handleFollowing}>Expand List of Following Users</button>
            <div className="course-card">
                <h1 className="header">Blocked</h1>
                <Blocked />
            </div>
            <button onClick={handleBlocked}>Expand List of Blocked Users</button>
            <div className="course-card">
                <h1 className="header">Favorited Vertex</h1>
                <Favorited />
            </div>
            <div className="course-card">
                <h1 className="header">Joined Forums</h1>
                <Forum />
            </div>


        
        </div>
    )
}