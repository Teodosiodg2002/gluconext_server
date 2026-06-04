import DateDataListCard from "@/components/DateDataListCard";
import { DateRangeFilterCard } from "@/components/DateRangeFilterCard";
import StudyPatientCard from "@/components/StudyPatientCard";
import useRecommendations from "@/hooks/useRecommendations";
import { useMemo, useState, type ChangeEvent } from "react";
import { useParams } from "react-router-dom";
import { toast } from "react-toastify";

function initialRangeISO(): { startDate: string; endDate: string } {
    const end = new Date();
    const start = new Date(end);
    start.setDate(start.getDate() - 1);
    return { startDate: start.toISOString(), endDate: end.toISOString() };
}

export const RecommendationsPage = () => {

    const study = useParams().study;
    const patient = useParams().patient;

    const [{ startDate, endDate }, setDateRange] = useState(initialRangeISO);

    const {data: recommendationsData, isLoading: isLoadingRecommendationsData, isError: isErrorRecommendationsData} 
        = useRecommendations(patient ?? '', study ?? '', startDate, endDate);

    const last10Recommendations = useMemo(() => {
        if (!recommendationsData?.length) return [];
        return [...recommendationsData]
            .sort((a, b) => b.created_at - a.created_at)
            .slice(0, 10);
    }, [recommendationsData]);
    
    function toDatetimeLocalValue(d: Date) {
        const y = d.getFullYear();
        const m = String(d.getMonth() + 1).padStart(2, "0");
        const day = String(d.getDate()).padStart(2, "0");
        const h = String(d.getHours()).padStart(2, "0");
        const min = String(d.getMinutes()).padStart(2, "0");
        return `${y}-${m}-${day}T${h}:${min}`;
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
            <DateRangeFilterCard
                idPrefix="recommendations"
                ariaLabel="Filtros por rango de fechas — recomendaciones"
                startValue={toDatetimeLocalValue(new Date(startDate))}
                endValue={toDatetimeLocalValue(new Date(endDate))}
                onStartChange={handleStartDateChange}
                onEndChange={handleEndDateChange}
            />
            <div className="flex flex-col items-center">
                <h2 className="text-xl font-bold mb-4">Recomendaciones</h2>
                <StudyPatientCard studyId={study} patientId={patient} />
                <div className="w-3/5">
                    <div className="bg-gray-100 p-4 rounded-lg shadow-lg px-16 text-center">
                        {(!patient || !study) && <div className="text-gray-500">Selecciona un paciente y un estudio para ver los datos</div>}
                        {isLoadingRecommendationsData && <div>Cargando...</div>}
                        {(isErrorRecommendationsData || !last10Recommendations) && <div>Error al cargar los datos</div>}
                        {last10Recommendations && (
                            <DateDataListCard dataItems={last10Recommendations.map((data) => ({ id: data.id, date: data.created_at, data: data.recommendation_text }))} />
                        )}
                    </div>
                </div>
            </div>
        </div>
    )
}

