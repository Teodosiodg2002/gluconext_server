import { Navigate, Outlet } from "react-router-dom";
import { useAuth } from "@/provider/AuthProvider";
import NavMenu from "@/components/NavMenu";
import { Logo } from "@/components/Logo";
import { ToastContainer } from "react-toastify";


export  const AppLayout = () => {
    const { isAuthenticated, isLoading, getUser } = useAuth();
    const user = getUser();

    if (isLoading)
        return (
            <div className="flex h-screen items-center justify-center">
                <p className="text-lg text-gray-500">Cargando...</p>
            </div>
        );
    if (!isAuthenticated)
        return <Navigate to="/login" replace />

    return (
        <>
            <ToastContainer />
            <header className="bg-teal-950 py-5">
            <div className="max-w-screen-2xl mx-auto flex flex-col md:flex-row justify-between items-center">
                <div className="w-72">
                    <Logo/>
                </div>
                <NavMenu
                  name={user?.name ?? ''}
                  surname={user?.surname ?? ''}
                  email={user?.email ?? ''}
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