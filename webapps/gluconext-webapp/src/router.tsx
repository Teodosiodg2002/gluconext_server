import { BrowserRouter, Route, Routes } from "react-router-dom";
import { AuthLayout } from "@/layouts/AuthLayout";
import { LoginPage } from "@/auth/infrastructure/react/page/LoginPage";
import { AppLayout } from "@/layouts/AppLayout";
import { DashboardPage } from "./pages/DashboardPage";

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
            </Routes>
        
        </BrowserRouter>
    )
}