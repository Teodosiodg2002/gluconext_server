import { Navigate, Outlet } from "react-router-dom";
import { useAuth } from "../../../auth/infrastructure/react/AuthProvider";
import NavMenu from "../components/NavMenu";
import { Logo } from "../components/Logo";


export  const AppLayout = () => {
    const { isAuthenticated } = useAuth();
    
    if (!isAuthenticated)
        return <Navigate to = "/login"></Navigate>

    return (
        <>
            <header className="bg-teal-950 py-5">
            <div className="max-w-screen-2xl mx-auto flex flex-col md:flex-row justify-between items-center">
                <div className="w-72">
                    <Logo/>
                </div>
                <NavMenu
                  name={"Sergio"}
                  surname={"Hervás"}
                  email={"sergio.hervas@example.com"}
                />
            </div>
            </header>
            <main className="max-w-screen-2xl mx-auto mt-10 p-4">
                <Outlet/>
            </main>

            <footer className="py-5 mt-10 bg-slate-900">
            <p className="text-center text-white">Todos los derechos reservados. GlucoNext {new Date().getFullYear()}.</p>
            </footer>
        </>
    )

}