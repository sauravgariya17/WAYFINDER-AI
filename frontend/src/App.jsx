import { useEffect, useState } from "react";
import { checkBackendHealth } from "./services/api";
import "./App.css";

function App() {
  const [backendStatus, setBackendStatus] = useState("Checking...");
  const [databaseStatus, setDatabaseStatus] = useState("Checking...");

  useEffect(() => {
    async function checkConnection() {
      try {
        const data = await checkBackendHealth();

        setBackendStatus(data.status);
        setDatabaseStatus(data.database);

      } catch (error) {
        setBackendStatus("Disconnected");
        setDatabaseStatus("Unknown");
      }
    }

    checkConnection();
  }, []);

  return (
    <div className="app">
      <h1>WAYFINDER AI</h1>

      <p>Your Intelligent Travel Companion</p>

      <div className="status-card">
        <h2>System Status</h2>

        <p>
          Backend: <strong>{backendStatus}</strong>
        </p>

        <p>
          Database: <strong>{databaseStatus}</strong>
        </p>
      </div>
    </div>
  );
}

export default App;