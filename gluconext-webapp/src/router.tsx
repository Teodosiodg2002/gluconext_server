import { BrowserRouter, Route, Routes } from "react-router-dom";
import { AuthLayout } from "./shared/infrastructure/layout/AuthLayout";
import { LoginPage } from "./auth/infrastructure/react/LoginPage";

export default function Router() {
    return (
        <BrowserRouter>
            <Routes>
                <Route element={<AuthLayout/>}>
                    <Route element={<LoginPage/>} index/>
                </Route>
            </Routes>
        
        </BrowserRouter>
    )
}