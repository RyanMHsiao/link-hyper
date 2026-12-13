// This page is almost the same as the login page, except the system tries to create a new account
// rather than checking for an existing account to log in to
// If the username matches an existing account, the sign up will fail

import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import './LoginStyle.css'

export default function Signup() {
    const navigate = useNavigate();
    const [user, setUser] = useState('');
    const [pass, setPass] = useState('');
    const [typingPassword, setTypingPassword] = useState(false);

    const handleSignup = async (e) => {
        e.preventDefault();
		const response = await fetch('http://localhost:5000/api/signup', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            credentials: 'include',
            body: JSON.stringify({username:user, password:pass})
        });

		console.log(response);

        if(response.ok){
            navigate('/Homepage')
        } else {
            alert('Could not register account');
        }
    }

    const goLogin = () => {
        navigate('/')
    }

    return(
        <div className="login-page">
            <div className="card-wrapper">


                <form className="login-card" onSubmit={handleSignup}>
                    <div className="login-header">
                        <h1>Artifact</h1>
                        <h2>Sign up</h2>
                    </div>

                    <label htmlFor="username">Username</label>
                    <input
                        id="username"
                        type="text"
                        value={user}
                        onChange={(e) => setUser(e.target.value)}
                        placeholder="username"
                        autoComplete="off"
                    />

                    <label htmlFor="password">Password</label>
                    <input
                        id="password"
                        type="password"
                        value={pass}
                        onChange={(e) => setPass(e.target.value)}
                        onFocus={() => setTypingPassword(true)}
                        onBlur={() => setTypingPassword(false)}
                        placeholder="••••••••"
                        autoComplete="off"
                    />

                    <button type="submit">Create Account</button>

                    <p onClick={goLogin}>Already have an account? Click to log in!</p>
                </form>
            </div>
        </div>
    )
}
