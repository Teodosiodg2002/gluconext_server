import { BrowserRouter, Route, Routes } from "react-router-dom";
import { AuthLayout } from "@/layouts/AuthLayout";
import { LoginPage } from "@/pages/LoginPage";
import { AppLayout } from "@/layouts/AppLayout";
import { DashboardPage } from "./pages/DashboardPage";
import { GlucoseDataPage } from "./pages/GlucoseDataPage";
import { StepDataPage } from "./pages/StepDataPage";
import { AnalyticsPage } from "./pages/AnalyticsPage";
import { RecommendationsPage } from "./pages/RecommendationsPage";


export default function Router() {
    return (
        <BrowserRouter>
            <Routes>
                <Route element={<AppLayout/>}>
                    <Route element={<DashboardPage/>} index/>
                </Route>

                <Route element={<AuthLayout/>}>
                    <Route path="/login" element={<LoginPage/>} />
                </Route>

                <Route element={<AppLayout/>}>
                    <Route path="/glucose-data/:study/:patient" element={<GlucoseDataPage/>} />
                </Route>

                <Route element={<AppLayout/>}>
                    <Route path="/step-data/:study/:patient" element={<StepDataPage/>} />
                </Route>

                <Route element={<AppLayout/>}>
                    <Route path="/analytics/:study/:patient" element={<AnalyticsPage/>} />
                </Route>

                <Route element={<AppLayout/>}>
                    <Route path="/recommendations/:study/:patient" element={<RecommendationsPage/>} />
                </Route>
            </Routes>
        
        </BrowserRouter>
    )
}