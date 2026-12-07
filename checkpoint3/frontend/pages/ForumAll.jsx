import { useNavigate } from 'react-router-dom';
import './Homepage.css'
import {useEffect, useState} from "react";
import Navbar from './Navbar.jsx';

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

    return (
        <div className="instructor-dashboard">
            <Navbar />
            <div className="course-card">
                <h1 className="header">List of All Forums</h1>
                <ForumList />
            </div>
        </div>
    )
}
