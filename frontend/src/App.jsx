import { BrowserRouter, Routes, Route, Navigate, useLocation } from "react-router-dom";
import { AuthProvider, useAuth } from "./auth";
import Login from "./pages/Login";
import { I18nProvider } from "./i18n";
import Layout from "./components/Layout";
import Dashboard from "./pages/Dashboard";
import DataImport from "./pages/DataImport";
import Stations from "./pages/Stations";
import Sections from "./pages/Sections";
import Trains from "./pages/Trains";
import Conflicts from "./pages/Conflicts";
import Planner from "./pages/Planner"
import Optimizer from "./pages/Optimizer"
import Approvals from "./pages/Approvals"
import History from "./pages/History"

function RequireAuth({ children }) {
  const { user } = useAuth();
  const { pathname } = useLocation();
  if (user === undefined) return null;
  return user ? children : <Navigate to="/login" replace state={{ from: pathname }} />;
}

export default function App() {
  return (
    <I18nProvider>
      <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route element={<RequireAuth><Layout /></RequireAuth>}>
            <Route path="/" element={<Dashboard />} />
            <Route path="/stations" element={<Stations />} />
            <Route path="/sections" element={<Sections />} />
            <Route path="/trains" element={<Trains />} />
            <Route path="/conflicts" element={<Conflicts />} />
            <Route path="/import" element={<DataImport />} />
            <Route path="/planner" element={<Planner />} />
            <Route path="/optimizer" element={<Optimizer />} />
            <Route path="/approvals" element={<Approvals />} />
            <Route path="/history" element={<History />} />
          </Route>
        </Routes>
      </BrowserRouter>
      </AuthProvider>
    </I18nProvider>
  );
}