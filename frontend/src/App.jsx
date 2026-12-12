import { BrowserRouter, Routes, Route } from "react-router-dom";
import { I18nProvider } from "./i18n";
import Layout from "./components/Layout";
import Dashboard from "./pages/Dashboard";
import Placeholder from "./pages/Placeholder";
import DataImport from "./pages/DataImport";
import Stations from "./pages/Stations";
import Sections from "./pages/Sections";
import Trains from "./pages/Trains";
import Conflicts from "./pages/Conflicts";
import Planner from "./pages/Planner"
import Optimizer from "./pages/Optimizer"
import Approvals from "./pages/Approvals"
import History from "./pages/History"

export default function App() {
  return (
    <I18nProvider>
      <BrowserRouter>
        <Routes>
          <Route element={<Layout />}>
            <Route path="/" element={<Dashboard />} />
            <Route path="/stations" element={<Stations />} />
            <Route path="/sections" element={<Sections />} />
            <Route path="/trains" element={<Trains />} />
            <Route path="/conflicts" element={<Conflicts />} />
            <Route path="/import" element={<DataImport />} />
            <Route path="/planner" element={<Placeholder k="planner" />} />
            <Route path="/planner" element={<Planner />} />
          </Route>
          <Route path="/optimizer" element={<Optimizer />} />
          <Route path="/approvals" element={<Approvals />} />
          <Route path="/history" element={<History />} />
        </Routes>
      </BrowserRouter>
    </I18nProvider>
  );
}