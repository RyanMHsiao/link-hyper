// import { useState } from 'react'
import { BrowserRouter, Routes, Route} from 'react-router-dom';
// import './App.css'
import Login from '../pages/LoginPage.jsx'
import Signup from '../pages/SignupPage.jsx'
// import Student from './pages/StudentDash.jsx'
// import Instructor from './pages/InstructorDash.jsx'
// import StudentList from './pages/StudentsInCourse.jsx'

export default function App(){
    // <Route path="/AdminDash" element={<Admin />}/>
    return(
        <BrowserRouter>
            <Routes>    
                <Route path="/" element={<Login />}/>
                <Route path="/signup" element={<Signup />}/>
                {/* <Route path="/StudentDash" element={<Student />}/>
                <Route path="/InstructorDash" element={<Instructor />}/>
                <Route path="/InstructorDash/StudentList/:courseId" element={<StudentList />} /> */}
            </Routes>
        </BrowserRouter>
    )
}