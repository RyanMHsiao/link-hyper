import { useNavigate } from 'react-router-dom';
import './Homepage.css'
// import CourseTable from '../components/shared/CourseTable';
import {useEffect, useState} from "react";


function ForumList(){
    // const forums = returnForums()
    // const allForums = forums.map( (forum, index) =>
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
                    <th>Forum Name</th>
                    <th>Users</th>
                    <th>Last Message</th>
                    <th>Date of Creation</th>
                </tr>
            
            </thead>
            <tbody>
                {/* {top10} */}
            </tbody>
        </table>

    )
}

export default function Forum() {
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
                    <li onClick={handleHome}>Home</li>
                    <li>Forums</li>
                    <li onClick={handleProfile}>Profile</li>
                    <li onClick={handleSignOut}>Sign out</li>
                </ul>
            </div>

            <div className="course-card">
                <h1 className="header">List of All Forums</h1>
                <ForumList />
            </div>

        
        </div>
    )
}