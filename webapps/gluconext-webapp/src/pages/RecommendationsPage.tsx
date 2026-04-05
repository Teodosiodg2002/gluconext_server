import useRecommendations from "@/hooks/useRecommendations";
import { useState, type ChangeEvent } from "react";
import { useParams } from "react-router-dom";
import { toast } from "react-toastify";

function initialRangeISO(): { startDate: string; endDate: string } {
    const end = new Date();
    const start = new Date(end);
    start.setDate(start.getDate() - 7);
    return { startDate: start.toISOString(), endDate: end.toISOString() };
}

export const RecommendationsPage = () => {

    const study = useParams().study;
    const patient = useParams().patient;

    const [{ startDate, endDate }, setDateRange] = useState(initialRangeISO);

    const {data: recommendationsData, isLoading: isLoadingRecommendationsData, isError: isErrorRecommendationsData} 
        = useRecommendations(patient ?? '', study ?? '', startDate, endDate);
    
    function toDatetimeLocalValue(d: Date) {
        const y = d.getFullYear();
        const m = String(d.getMonth() + 1).padStart(2, "0");
        const day = String(d.getDate()).padStart(2, "0");
        const h = String(d.getHours()).padStart(2, "0");
        const min = String(d.getMinutes()).padStart(2, "0");
        return `${y}-${m}-${day}T${h}:${min}`;
      }

    const formatDate = (timestamp: number) => {
        const date = typeof timestamp === 'number' ? new Date(timestamp) : new Date(timestamp);
        return date.toLocaleDateString('es-ES', { day: '2-digit', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit', second: '2-digit' });
    }

    const handleStartDateChange = (e: ChangeEvent<HTMLInputElement>) => {
        if ( e.target.value === '') {
            setDateRange((r) => ({ ...r, startDate: initialRangeISO().startDate }));
            return;
        }
        if (new Date(e.target.value) > new Date(endDate)) {
            toast.error("La fecha de inicio no puede ser mayor que la fecha de fin");
            return;
        }
        setDateRange((r) => ({ ...r, startDate: new Date(e.target.value).toISOString() }));
    }

    const handleEndDateChange = (e: ChangeEvent<HTMLInputElement>) => {
        if ( e.target.value === '') {
            setDateRange((r) => ({ ...r, endDate: initialRangeISO().endDate }));
            return;
        }
        if (new Date(e.target.value) < new Date(startDate)) {
            toast.error("La fecha de fin no puede ser menor que la fecha de inicio");
            return;
        }
        setDateRange((r) => ({ ...r, endDate: new Date(e.target.value).toISOString() }));
    }



    return (
        <div className="p-4">
            <div className="flex justify-end gap-4 mb-16"> 
                <input type="datetime-local" value={toDatetimeLocalValue(new Date(startDate))} onChange={handleStartDateChange} />
                <input type="datetime-local" value={toDatetimeLocalValue(new Date(endDate))} onChange={handleEndDateChange} />
            </div>
            <div className="flex flex-col items-center">
                <h2 className="text-xl font-bold mb-4">Últimos datos</h2>
                <div className="w-3/5">
                    <div className="bg-gray-100 p-4 rounded-lg shadow-lg px-16 text-center">
                        {(!patient || !study) && <div className="text-gray-500">Selecciona un paciente y un estudio para ver los datos</div>}
                        {isLoadingRecommendationsData && <div>Cargando...</div>}
                        {isErrorRecommendationsData && <div>Error al cargar los datos</div>}
                        {recommendationsData && recommendationsData.sort((a, b) => b.created_at - a.created_at).slice(0, 10).length > 0 && (
                            <div>{recommendationsData.map((data) => 
                                <div key={String(data.id)} className={`${data.recommendation_text.includes("alta") || data.recommendation_text.includes("baja") ? 'text-red-800' : 'text-green-800'}`}>
                                    <i className="bi bi-lightbulb"/> {data.recommendation_text} - {formatDate(data.created_at)}
                                </div>
                            )}</div>
                        )}
                        {patient && study && recommendationsData && recommendationsData?.length === 0 && <div className="text-gray-500">No hay datos de recomendaciones en el período seleccionado</div>}
                    </div>
                </div>
            </div>
        </div>
    )
}

