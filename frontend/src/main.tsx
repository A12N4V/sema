import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import "./index.css";
import App from "./App.tsx";
import { applyTheme, readTheme } from "./lib/theme";
import { STATIC } from "./static/boot";
import { BootScreen } from "./static/BootScreen";

// set the theme attribute before first paint to avoid a flash
applyTheme(readTheme());

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    {STATIC ? <BootScreen><App /></BootScreen> : <App />}
  </StrictMode>,
);
