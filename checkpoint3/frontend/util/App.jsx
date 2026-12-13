// This file contains the routing for all the pages of the frontend
// There is no further logic in here, so inspect pages individually for details

// import { useState } from 'react'
import { BrowserRouter, Routes, Route } from 'react-router-dom';
// import './App.css'
import Login from '../pages/LoginPage.jsx'
import Signup from '../pages/SignupPage.jsx'
import Homepage from '../pages/Homepage.jsx'
import Forum from '../pages/ForumAll.jsx'
import ForumIndividual from '../pages/ForumIndividual.jsx'
import UserPage from '../pages/UserPage.jsx'
import OtherUser from '../pages/OtherUser.jsx'
import Blocklist from '../pages/Blocklist.jsx'
import Following from '../pages/Following.jsx'
import Follower from '../pages/Follower.jsx'
import GeneralSearch from '../pages/GeneralSearch.jsx'
import VertexCanonAll from '../pages/VertexCanonAll.jsx'
import VertexCanonDetail from '../pages/VertexCanonDetail.jsx'
import VertexDetail from '../pages/VertexDetail.jsx'
import ArcCanonAll from '../pages/ArcCanonAll.jsx'
import ArcCanonDetail from '../pages/ArcCanonDetail.jsx'
import ArcDetail from '../pages/ArcDetail.jsx'
import InternalLinkDetail from '../pages/InternalLinkDetail.jsx'

export default function App() {
    // <Route path="/AdminDash" element={<Admin />}/>
    return (
        <BrowserRouter>
            <Routes>
                <Route path="/" element={<Login />} />
                <Route path="/signup" element={<Signup />} />
                <Route path="/homepage" element={<Homepage />} />
                <Route path="/forum" element={<Forum />} />
                <Route path="/forum/:forumid" element={<ForumIndividual />} />
                <Route path="/user" element={<UserPage />} />
                <Route path="/user/:userid" element={<OtherUser />} />
                <Route path="/blocked" element={<Blocklist />} />
                <Route path="/following" element={<Following />} />
                <Route path="/follower" element={<Follower />} />
                <Route path="/search" element={<GeneralSearch />} />
                <Route path="/vertexcanon" element={<VertexCanonAll />} />
                <Route path="/vertexcanon/:vertexcanonid" element={<VertexCanonDetail />} />
                <Route path="/vertex/:vertexid" element={<VertexDetail />} />
                <Route path="/arccanon" element={<ArcCanonAll />} />
				<Route path="/arccanon/:arccanonid" element={<ArcCanonDetail />} />
				<Route path="/arc/:arcid" element={<ArcDetail />} />
				<Route path="/internallink/:internallinkid" element={<InternalLinkDetail />} />

                {/* <Route path="/StudentDash" element={<Student />}/>
                <Route path="/InstructorDash" element={<Instructor />}/>
                <Route path="/InstructorDash/StudentList/:courseId" element={<StudentList />} /> */}
            </Routes>
        </BrowserRouter>
    )
}

