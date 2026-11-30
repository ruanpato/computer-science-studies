// Mounts the calculator in the element of public/index.html whose id is "root".
import React from "react";
import ReactDOM from "react-dom/client";
import "./index.css";
import App from "./App";

const container = document.getElementById("root");
if (container === null) {
  throw new Error('public/index.html has no element with the id "root"');
}
ReactDOM.createRoot(container).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
