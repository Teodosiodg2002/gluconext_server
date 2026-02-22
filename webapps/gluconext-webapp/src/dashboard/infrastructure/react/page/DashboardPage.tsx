
export const DashboardPage = () => {
    return (
        <div className="p-4">
            <h1 className="text-2xl font-bold mb-4">Dashboard</h1>
            <p>Bienvenido al dashboard de GlucoNext. Aquí podrás ver un resumen de la actividad y datos de glucosa de tus pacientes</p>
            
            <div className="mt-6 mx-auto w-full max-w-2xl bg-gray-100 p-2 rounded-lg shadow-lg">
                <h2 className="text-xl font-semibold mb-2 text-center">Resumen de Actividad</h2>
                <hr className="mb-4 text-gray-700"/>
                <div className="bg-gray-100 py-2 px-6 rounded-lg">
                    <p>- 16:01 - 120mg/Dl - Juan</p>
                    <p>- 15:45 - 150mg/Dl - María</p>
                    <p>- 15:30 - 90mg/Dl - Carlos</p> 
                    <p>- 15:00 - 110mg/Dl - Ana</p>
                    <p className="text-red-600">- 14:45 - 2200mg/Dl - Luis</p>
                </div>
            </div>
            
            <div className="mt-6 grid grid-cols-2 gap-4">
                <div className="bg-teal-700 hover:bg-teal-900 px-6 rounded-lg py-10 text-center cursor-pointer">
                    <h2 className="text-lg font-semibold text-white">Resumen de Glucosa</h2>
                    <p className="text-white">Últimos datos de glucosa registrados.</p>
                </div>
                <div className="bg-teal-700 hover:bg-teal-900 px-6 rounded-lg py-10 text-center cursor-pointer">
                    <h2 className="text-lg font-semibold text-white">Analíticas Recientes</h2>
                    <p className="text-white">Analíticas recientes.</p>
                </div>
                <div className="bg-teal-700 hover:bg-teal-900 px-6 rounded-lg py-10 text-center cursor-pointer">
                    <h2 className="text-lg font-semibold text-white">Recomendaciones Recientes</h2>
                    <p className="text-white">Recomendaciones basadas en los últimos datos.</p>
                </div>
                <div className="bg-teal-700 hover:bg-teal-900 px-6 rounded-lg py-10 text-center cursor-pointer">
                    <h2 className="text-lg font-semibold text-white">Gestionar Pacientes</h2>
                    <p className="text-white">Gestiona tus pacientes registrados en GlucoNext.</p>
                </div>
            </div>
        </div>
    )
}
