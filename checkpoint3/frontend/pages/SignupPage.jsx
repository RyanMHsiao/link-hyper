import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import './LoginStyle.css'

export default function Signup() {
    const navigate = useNavigate();
    const [user, setUser] = useState('');
    const [email, setEmail] = useState('');
    const [pass, setPass] = useState('');
    const [typingPassword, setTypingPassword] = useState(false);

    const handleSignup = async (e) => {
        e.preventDefault();
        const response = await fetch('/api/signup', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            credentials: 'include',
            body: JSON.stringify({username:user, email:email, password:pass})
        });

        if(response.ok){
            navigate('/join')
        } else {
            alert('Credentials do not match, please try again');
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

                    <label htmlFor="username">Email</label>
                    <input
                        id="email"
                        type="text"
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                        placeholder="example@email.com"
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