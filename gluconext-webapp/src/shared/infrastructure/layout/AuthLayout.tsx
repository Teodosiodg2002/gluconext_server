import { Outlet } from "react-router-dom"

export const AuthLayout = () => {
    return (
        <>
            <div className="bg-teal-900 min-h-screen">
                <div className="py-8 lg:py-12 mx-auto w-112.5">
                    Logo
                    <div className="mt-10">
                        <Outlet/>
                    </div>
                </div>
            </div>
        </>
    )
}