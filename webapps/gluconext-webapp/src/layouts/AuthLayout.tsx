import { Outlet } from "react-router-dom"

export const AuthLayout = () => {
    return (
        <>
            <div className="bg-teal-950 min-h-screen">
                <div className="mx-auto w-112.5">
                        <Outlet/>
                </div>
            </div>
        </>
    )
}