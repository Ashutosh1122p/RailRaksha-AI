import { BrowserRouter, Routes, Route } from "react-router-dom";
import { I18nProvider } from "./i18n";
import Layout from "./components/Layout";
import Dashboard from "./pages/Dashboard";
import Placeholder from "./pages/Placeholder";
import DataImport from "./pages/DataImport";
import Stations from "./pages/Stations";
import Sections from "./pages/Sections";
import Trains from "./pages/Trains";
export default function App() {
  return (
    <I18nProvider>
      <BrowserRouter>
        <Routes>
          <Route element={<Layout />}>
            <Route path="/" element={<Dashboard />} />
            <Route path="/stations" element={<Stations />} />
            <Route path="/import" element={<DataImport />} />
            {["sections", "planner"].map((k) => (
              <Route key={k} path={"/" + k} element={<Placeholder k={k} />} />
            ))}
            <Route path="/sections" element={<Sections />} />
            {["planner"].map((k) => (
              <Route key={k} path={"/" + k} element={<Placeholder k={k} />} />
            ))}
          </Route>
          <Route path="/trains" element={<Trains />} />
        </Routes>
      </BrowserRouter>
    </I18nProvider>
  );
}
