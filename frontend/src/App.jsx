import { useEffect, useState } from "react";
import { checkBackendHealth } from "./services/api";
import "./App.css";

function App() {
  const [backendStatus, setBackendStatus] = useState("checking");
  const [error, setError] = useState("");

  useEffect(() => {
    async function fetchBackendStatus() {
      try {
        const data = await checkBackendHealth();
        setBackendStatus(data.status);
      } catch (err) {
        setBackendStatus("unavailable");
        setError(err.message);
      }
    }

    fetchBackendStatus();
  }, []);

  return (
    <div className="app">
      <h1>AI Code Explainer</h1>

      <p>Frontend and backend connectivity test</p>

      <div className="status-card">
        <h2>Backend Status</h2>

        {backendStatus === "checking" && (
          <p>Checking backend connection...</p>
        )}

        {backendStatus === "healthy" && (
          <p className="success">
            Backend connected successfully!
          </p>
        )}

        {backendStatus === "unavailable" && (
          <p className="error">
            Backend connection failed: {error}
          </p>
        )}
      </div>
    </div>
  );
}

export default App;