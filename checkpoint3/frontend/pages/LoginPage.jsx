// This login page is pretty standard for a simple flask application
// Notably, the psasword is unencrypted and thus insecure
// The reason for that is to make it easier to test user information

import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import './LoginStyle.css'

export default function Login() {
    const navigate = useNavigate();
    const [user, setUser] = useState('');
    const [pass, setPass] = useState('');

    const handleLogin = async (e) => {
        e.preventDefault();
        // if(!user || !pass){
        //     alert('Please fill out all fields.');
        //     return;
        // }
        // // temporary, will need to implement backend integration here
        // console.log('Login submitted:', { user, pass });

        //Calling the flask function to ensure that everything is working correctly
        const response = await fetch('http://localhost:5000/api/login', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            credentials: 'include',
            body: JSON.stringify({username:user, password:pass})
        });
        const data = await response.json();

        if(data.userType === 'user'){
            navigate('/Homepage')
        }else {

            alert('Credentials do not match, please try again');
        }

    }

    const goSignup = () => {
        navigate('/signup');
    }

    return(
        <div className="login-page">
            <form className="login-card" onSubmit={handleLogin}>
                <div className="login-header">
                    <h1>Artifacts</h1>
                    <h2>Sign in</h2>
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
                    placeholder="••••••••"
                    autoComplete="off"
                />

                <button type="submit">Sign in</button>

                <p onClick={goSignup}>Do not have an account? Sign up here!</p>
            </form>
        </div>
    )
}
