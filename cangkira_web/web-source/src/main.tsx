import { createRoot } from "react-dom/client";
import App from "./App";
import { Provider } from "./theme";
import "./style.css";
createRoot(document.getElementById("root")!).render(<Provider><App /></Provider>);
