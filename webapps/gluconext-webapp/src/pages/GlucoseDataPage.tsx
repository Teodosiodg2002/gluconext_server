import usePatientData from "@/hooks/usePatientData";
import type { DataPoint, GlucoseData, GlucoseRoundedData } from "@/types/Data";
import { useMemo, useState, type ChangeEvent } from "react";
import { useParams } from "react-router-dom";
import { LineChart } from "@mui/x-charts";
import { toast } from "react-toastify";

function isGlucoseSeriesPoint(p: DataPoint): p is GlucoseData | GlucoseRoundedData {
    return p.data_type === "glucose" || p.data_type === "glucose_rounded";
}

function glucosePointTime(p: GlucoseData | GlucoseRoundedData): number {
    return p.data_type === "glucose_rounded" ? p.measured_at_rounded : p.measured_at;
}

function initialRangeISO(): { startDate: string; endDate: string } {
    const end = new Date();
    const start = new Date(end);
    start.setDate(start.getDate() - 7);
    return { startDate: start.toISOString(), endDate: end.toISOString() };
}

export const GlucoseDataPage = () => {

    const study = useParams().study;
    const patient = useParams().patient;

    const [{ startDate, endDate }, setDateRange] = useState(initialRangeISO);

    const {data: dataPatientData, isLoading: isLoadingPatientData, isError: isErrorPatientData} 
        = usePatientData(patient ?? '', study ?? '', startDate, endDate, ["glucose"]);

    const lastPatientData = useMemo((): (GlucoseData | GlucoseRoundedData)[] => {
        if (!dataPatientData) return [];
        return dataPatientData.filter(isGlucoseSeriesPoint);
    }, [dataPatientData]);

    const last10PatientData = useMemo((): (GlucoseData | GlucoseRoundedData)[] => {
        if (!lastPatientData.length) return [];
        return [...lastPatientData]
            .sort((a, b) => glucosePointTime(b) - glucosePointTime(a))
            .slice(0, 10);
    }, [lastPatientData]);
    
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
                <div className="w-2/5">
                    <div className="bg-gray-100 p-4 rounded-lg shadow-lg px-16">
                        {(!patient || !study) && <div className="text-gray-500">Selecciona un paciente y un estudio para ver los datos</div>}
                        {isLoadingPatientData && <div>Cargando...</div>}
                        {isErrorPatientData && <div>Error al cargar los datos</div>}
                        {last10PatientData && last10PatientData.length > 0 && (
                            <div>{last10PatientData.map((data) => 
                                <div key={data.id}>
                                    <i className="bi bi-droplet-fill"/> {data.glucose_value} mg/dL - {formatDate(glucosePointTime(data))}
                                </div>
                            )}</div>
                        )}
                        {patient && study && dataPatientData && last10PatientData?.length === 0 && <div className="text-gray-500">No hay datos de glucosa en el período seleccionado</div>}
                    </div>
                </div>
            </div>
        
            <div className="flex flex-col items-center">
            <LineChart
                xAxis={[{tickLabelInterval: () => true, tickLabelStyle: { angle: -45 }, label: "Fecha", position: "bottom", data: [...lastPatientData].sort((a, b) => glucosePointTime(a) - glucosePointTime(b)).map((data) => glucosePointTime(data)), height: 100, valueFormatter: (value: number, context: any) => {
                    const date = new Date(value as number);
                    if (context?.location === 'tick') {
                      return date.toLocaleTimeString('es-ES', {
                        hour: '2-digit',
                        minute: '2-digit',
                      });
                    }
                    return date.toLocaleString('es-ES', {
                      day: '2-digit',
                      month: 'short',
                      year: 'numeric',
                      hour: '2-digit',
                      minute: '2-digit',
                      second: '2-digit',
                    });
                  },  }]}
                series={[
                    {
                    data: [...lastPatientData].sort((a, b) => glucosePointTime(a) - glucosePointTime(b)).map((data) => data.glucose_value),
                    },
                ]}
                
                
                height={400}
                width={800}
                colors={["teal"]}
                title="Glucosa"
                yAxis={[{ label: "mg/dL" }]}      
                         
            />

            </div>

        </div>
    )
}

